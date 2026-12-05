"""Vatsgrowth Creative Director — exports, before/after boards and the run report.
Vatsgrowth Skills by Vaibhav Vats · CC BY 4.0

python build_outputs.py run.json [--out outputs]
Makes: <ad>_<WxH>.jpg exports, Before_After_<n>.png boards, Run_Report.docx and .pdf
"""
import json, os, sys, glob, subprocess, argparse
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

MAROON = (122, 31, 43); GOLD = (224, 165, 38); RED = (190, 40, 40); GREEN = (30, 130, 70); GREY = (90, 90, 90)
CREDIT = "Built with Vatsgrowth Skills · by Vaibhav Vats · linkedin.com/in/vatsvaibhav · Licence: CC BY 4.0"

def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    hits = glob.glob(f"/usr/share/fonts/**/{name}", recursive=True)
    return ImageFont.truetype(hits[0], size) if hits else ImageFont.load_default()

def wrap(d, text, f, w):
    out, line = [], ""
    for word in str(text).split():
        t = (line + " " + word).strip()
        if d.textlength(t, font=f) <= w: line = t
        else: out.append(line); line = word
    out.append(line); return out

def export(src, size, out_dir):
    im = Image.open(src).convert("RGB")
    W, H = size
    s = max(W / im.width, H / im.height)              # cover, then centre-crop
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((l, t, l + W, t + H))
    name = os.path.splitext(os.path.basename(src))[0] + f"_{W}x{H}.jpg"
    path = os.path.join(out_dir, name); im.save(path, quality=92); return path

def board(st, base, out_path):
    befores = st["before"] if isinstance(st["before"], list) else [st["before"]]
    cols = [dict(b, colour=RED, head="What was wrong") for b in befores] + \
           [dict(v, colour=GREEN, head="What we changed — and why") for v in st["versions"]]
    CW, IMH, pad = 520, 650, 30
    W = pad + len(cols) * (CW + pad)
    c = Image.new("RGB", (W, 2000), "white"); d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 110], fill=MAROON)
    d.text((pad, 22), st.get("title", "Before → After"), font=font(40, True), fill="white")
    d.text((pad, 72), st.get("subtitle", ""), font=font(22), fill=(245, 225, 190))
    x, ymax = pad, 0
    for col in cols:
        y = 140
        d.rectangle([x, y, x + CW, y + 44], fill=col["colour"])
        d.text((x + 14, y + 9), col.get("label", ""), font=font(22, True), fill="white"); y += 56
        im = Image.open(os.path.join(base, col["file"])).convert("RGB")
        s = min(CW / im.width, IMH / im.height); im = im.resize((int(im.width * s), int(im.height * s)))
        c.paste(im, (x + (CW - im.width) // 2, y)); y += IMH + 20
        d.text((x, y), col["head"], font=font(22, True), fill=col["colour"]); y += 34
        for n in col.get("notes", []):
            d.text((x, y), "•", font=font(19, True), fill=GOLD)
            for ln in wrap(d, n, font(19), CW - 26):
                d.text((x + 22, y), ln, font=font(19), fill=(40, 40, 40)); y += 26
            y += 8
        ymax = max(ymax, y); x += CW + pad
    d.text((pad, ymax + 20), CREDIT, font=font(17), fill=GREY)
    c.crop((0, 0, W, ymax + 60)).save(out_path)

def h(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for r in p.runs: r.font.color.rgb = RGBColor(*MAROON)

def bullets(doc, items):
    for i in items or []: doc.add_paragraph(str(i), style="List Bullet")

def report(run, base, out_dir, boards, exports):
    doc = Document()
    for s in doc.sections: s.left_margin = s.right_margin = Mm(18); s.top_margin = s.bottom_margin = Mm(16)
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
    t = doc.add_paragraph(); r = t.add_run(f"{run.get('brand','')} — Creative Run Report"); r.bold = True; r.font.size = Pt(22); r.font.color.rgb = RGBColor(*MAROON)
    doc.add_paragraph(f"Vatsgrowth Creative Director · {run.get('date','')} · Mode: {run.get('mode','')} · Image tool: {run.get('tool','')} · Format: {run.get('format',{}).get('label','')} · Language: {run.get('language','')}")
    h(doc, "1. Brief"); doc.add_paragraph(run.get("brief", ""))
    h(doc, "2. Sources and reference images"); bullets(doc, run.get("sources"))
    bullets(doc, [f"{r_['id']}: {r_.get('note','')} ({r_['file']})" for r_ in run.get("references", [])])
    bs = run.get("brand_sheet")
    if bs and os.path.exists(os.path.join(base, bs)):
        h(doc, "3. Brand sheet")
        for line in open(os.path.join(base, bs), encoding="utf-8").read().splitlines():
            if line.strip() and not line.startswith("---"): doc.add_paragraph(line.lstrip("#").strip())
    h(doc, "4. Live ad scan"); bullets(doc, run.get("scan"))
    h(doc, "5. Ideas discussed")
    for i in run.get("ideas", []):
        doc.add_paragraph(("✔ " if i.get("picked") else "– ") + i.get("text", "") + (f" — {i['why']}" if i.get("why") else ""))
    h(doc, "6. The ads")
    for si, s in enumerate(run.get("sets", [])):
        h(doc, s.get("title", f"Set {si+1}"), 2)
        if si < len(boards): doc.add_picture(boards[si], width=Mm(174))
        for v in s.get("versions", []):
            h(doc, v.get("label", ""), 3)
            doc.add_picture(os.path.join(base, v["file"]), width=Mm(60))
            if v.get("notes"): doc.add_paragraph("What changed and why:"); bullets(doc, v["notes"])
            if v.get("check"): doc.add_paragraph("Check (pack, logo, every word):"); bullets(doc, v["check"])
            cp = v.get("copy")
            if cp:
                doc.add_paragraph("Ad copy:")
                bullets(doc, [f"Primary text: {cp.get('primary','')}", f"Headline: {cp.get('headline','')}",
                              f"Description: {cp.get('description','')}", f"CTA: {cp.get('cta','')}"] +
                             [f"Variation: {x}" for x in cp.get("variations", [])])
            if v.get("prompt"):
                p = doc.add_paragraph(); rr = p.add_run("Prompt sent: " + v["prompt"]); rr.font.size = Pt(8.5); rr.italic = True
    h(doc, "7. Comparison with the live ads"); bullets(doc, run.get("comparison"))
    h(doc, "8. Pre-launch checklist"); bullets(doc, run.get("checklist"))
    h(doc, "9. Issues met"); bullets(doc, run.get("issues"))
    h(doc, "10. Next steps"); bullets(doc, run.get("next_steps"))
    h(doc, "Files"); bullets(doc, [os.path.basename(x) for x in exports + boards] +
                          [f"Full-quality originals: download from the {run.get('tool','')} chat “{run.get('tool_chat','')}”."])
    p = doc.add_paragraph(CREDIT); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.runs[0].font.size = Pt(8.5)
    path = os.path.join(out_dir, "Run_Report.docx"); doc.save(path)
    try:
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", out_dir, path], check=True, capture_output=True, timeout=180)
    except Exception as e:
        print("PDF not made:", e)
    return path

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("run"); ap.add_argument("--out", default=None)
    a = ap.parse_args()
    base = os.path.dirname(os.path.abspath(a.run)); run = json.load(open(a.run, encoding="utf-8"))
    out = a.out or os.path.join(base, "outputs"); os.makedirs(out, exist_ok=True)
    size = run.get("format", {}).get("size")
    exports = []
    for s in run.get("sets", []):
        for v in s["versions"]:
            if size: exports.append(export(os.path.join(base, v["file"]), size, out))
    boards = []
    for i, s in enumerate(run.get("sets", []), 1):
        p = os.path.join(out, f"Before_After_{i}.png"); board(s, base, p); boards.append(p)
    rep = report(run, base, out, boards, exports)
    for f in exports + boards + [rep, rep.replace(".docx", ".pdf")]:
        if os.path.exists(f): print(f)

if __name__ == "__main__":
    main()
