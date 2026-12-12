#!/usr/bin/env python3
"""
Vatsgrowth Instant Reel Maker - fonts
Vatsgrowth Skills by Vaibhav Vats - Licence: CC BY 4.0

Gets free Google Fonts (SIL OFL) from npm (@fontsource packages) when they aren't installed. npm works where direct
font downloads are blocked. Files are saved as <Family>-<weight>[-<subset>].woff, which Pillow reads directly.

    python fonts.py get anton bebas-neue caveat --weights 400 --out fonts/
    python fonts.py get noto-sans-devanagari tiro-devanagari-hindi --weights 400,700 --subset devanagari --out fonts/

Use the file name in reel.json, e.g. "font": "BebasNeue-400.woff". Hindi (Devanagari) text needs the devanagari subset;
Pillow shapes conjuncts and matras correctly when it is built with raqm (check: PIL.features.check('raqm')).
"""
import argparse
import glob
import os
import shutil
import subprocess
import tarfile
import tempfile


def camel(name):
    return "".join(p.capitalize() for p in name.split("-"))


def get(families, weights, subset, out):
    os.makedirs(out, exist_ok=True)
    saved = []
    with tempfile.TemporaryDirectory() as tmp:
        for fam in families:
            r = subprocess.run(["npm", "pack", f"@fontsource/{fam}", "--silent"], cwd=tmp, capture_output=True, text=True)
            tgz = glob.glob(os.path.join(tmp, f"fontsource-{fam}-*.tgz"))
            if r.returncode or not tgz:
                print(f"  could not get {fam}: {r.stderr.strip()[:120]}")
                continue
            with tarfile.open(tgz[0]) as t:
                for w in weights:
                    for style in ("normal",):
                        name = f"package/files/{fam}-{subset}-{w}-{style}.woff"
                        try:
                            m = t.getmember(name)
                        except KeyError:
                            print(f"  {fam} has no weight {w} in subset {subset}")
                            continue
                        dst = os.path.join(out, f"{camel(fam)}-{w}" + ("" if subset == "latin" else f"-{subset}") + ".woff")
                        with t.extractfile(m) as src, open(dst, "wb") as fh:
                            shutil.copyfileobj(src, fh)
                        saved.append(dst)
            os.remove(tgz[0])
    for s_ in saved:
        print(s_)
    return saved


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("get")
    g.add_argument("families", nargs="+", help="fontsource names, e.g. bebas-neue, playfair-display, caveat")
    g.add_argument("--weights", default="400,700")
    g.add_argument("--subset", default="latin", help="latin, latin-ext or devanagari")
    g.add_argument("--out", default="fonts")
    a = ap.parse_args()
    get(a.families, [w.strip() for w in a.weights.split(",")], a.subset, a.out)
