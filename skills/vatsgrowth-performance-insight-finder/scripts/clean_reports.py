"""Clean and combine marketplace and ad-platform reports.

Vatsgrowth Performance Insight Finder by Vaibhav Vats - CC BY 4.0

Usage:
    python clean_reports.py OUT_DIR FILE [FILE ...] [--tz Asia/Kolkata]
    python clean_reports.py OUT_DIR FILE --as amazon_orders     # force a type for one file

For every file (every sheet of a workbook) it:
  1. finds the header row (skipping title and date-range lines),
  2. recognises the report from its headers (scripts/report_types.py),
  3. maps columns to standard fields, cleans numbers (Rs, commas, %, dashes)
     and dates (UTC -> IST, DD-MM-YYYY, ISO), drops empty and total rows,
  4. checks the data and logs every issue it finds.

Writes to OUT_DIR:
  ads.csv, sales.csv, traffic.csv, inventory.csv  - one combined table each
  manifest.json  - per file: type, sheet, header row, rows, date range,
                   column map (source -> standard), issues, notes
Unrecognised files are listed in manifest.json with their headers so the
column map can be added (references/adding-a-report.md).
"""
import argparse
import json
import os
import re
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from report_types import ALL_ALIASES, REPORTS, norm  # noqa: E402

EXCEL_LIMITS = {65535, 65536, 1048575, 1048576}
NUMERIC = {"impressions", "clicks", "spend", "sales", "orders", "units", "units_direct", "units_indirect", "sales_direct",
           "sales_indirect", "atc", "atc_indirect", "position", "cpm", "new_users", "results", "reach", "qty", "revenue",
           "tax", "discount", "platform_roas", "mrp", "selling_price", "sessions", "page_views", "buy_box_pct", "order_items",
           "unit_session_pct", "start_bal", "in_transit", "receipts", "shipments", "returns", "vendor_returns", "transfers",
           "found", "lost", "damaged", "disposed", "other", "end_bal", "unknown"}


def to_num(s):
    if s.dtype.kind in "if":
        return s.astype(float)
    t = s.astype(str).str.replace("₹", "", regex=False).str.replace("Rs.", "", regex=False).str.replace("Rs", "", regex=False)
    t = t.str.replace(",", "", regex=False).str.replace("%", "", regex=False).str.strip()
    t = t.replace({"": None, "-": None, "—": None, "–": None, "nan": None, "None": None, "NaN": None, "N/A": None})
    return pd.to_numeric(t, errors="coerce")


def read_raw(path):
    """Yield (sheet, DataFrame with no header, pre-lines text) for a file."""
    ext = os.path.splitext(path)[1].lower()
    if ext in (".csv", ".txt", ".tsv"):
        with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
            lines = f.read().splitlines()
        sep = "\t" if ext == ".tsv" or (lines and lines[0].count("\t") > lines[0].count(",")) else ","
        rows = [next(__import__("csv").reader([ln], delimiter=sep)) if ln.strip() else [] for ln in lines]
        width = max((len(r) for r in rows), default=0)
        df = pd.DataFrame([r + [None] * (width - len(r)) for r in rows])
        yield "csv", df
    else:
        engine = "xlrd" if ext == ".xls" else None
        xl = pd.ExcelFile(path, engine=engine)
        for sh in xl.sheet_names:
            yield sh, xl.parse(sh, header=None, dtype=object)


def find_header(df, scan=25, extra=frozenset()):
    known = ALL_ALIASES | set(extra)
    best, best_row = 0, None
    for i in range(min(scan, len(df))):
        cells = [norm(c) for c in df.iloc[i].tolist() if c is not None and str(c).strip() and str(c) != "nan"]
        hits = sum(1 for c in cells if c in known)
        if hits > best:
            best, best_row = hits, i
    return best_row if best >= 3 else None


def match_type(headers, force=None):
    hn = [norm(h) for h in headers]
    cands = [r for r in REPORTS if (force is None or r["id"] == force)]
    for r in cands:
        if all(any(norm(a) in hn for a in g) for g in r["signature"]):
            return r
    return cands[0] if force else None


def column_map(headers, rtype):
    hn = {norm(h): h for h in headers}
    cmap = {}
    for field, aliases in rtype["fields"].items():
        for a in aliases:
            if norm(a) in hn and hn[norm(a)] not in cmap.values():
                cmap[field] = hn[norm(a)]
                break
    return cmap


def parse_dates(s, how, tz):
    if how == "iso_utc":
        d = pd.to_datetime(s, utc=True, errors="coerce").dt.tz_convert(tz)
        return d.dt.tz_localize(None).dt.normalize()
    if how == "dmy":
        return pd.to_datetime(s.astype(str).str.strip(), dayfirst=True, errors="coerce", format="mixed").dt.normalize()
    txt = s.dropna().astype(str).str.strip()
    numeric_dmy = txt.str.match(r"^\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4}").mean() > 0.5 if len(txt) else False
    if numeric_dmy:
        # 03-04-2026: Indian exports write day first. Month first only if a 'day' above 12 sits second.
        second = txt.str.extract(r"^\d{1,2}[-/.](\d{1,2})")[0].astype(float)
        dayfirst = not (second > 12).any()
        d = pd.to_datetime(s.astype(str).str.strip(), errors="coerce", dayfirst=dayfirst, format="mixed")
    else:
        d = pd.to_datetime(s, errors="coerce", format="mixed")
        if d.isna().mean() > 0.5:
            d = pd.to_datetime(s, errors="coerce", dayfirst=True, format="mixed")
    if getattr(d.dt, "tz", None) is not None:
        d = d.dt.tz_convert(tz).dt.tz_localize(None)
    return d.dt.normalize()


def range_header(pre_rows):
    txt = " ".join(" ".join(str(c) for c in r if c is not None and str(c) != "nan") for r in pre_rows)
    m = re.findall(r"(\d{4}-\d{2}-\d{2})", txt)
    return (m[0], m[-1]) if m else (None, None)


def rtype_from_map(m):
    """A report type built from a mapping Claude wrote for an unknown file (or one saved with teach.py)."""
    fields = {f: [h] if isinstance(h, str) else list(h) for f, h in m["fields"].items()}
    sig = [[h] for h in list(dict.fromkeys(x for v in fields.values() for x in v))[:4]]
    return {"id": m.get("id") or "custom_" + norm(m.get("label", m.get("platform", "report"))).replace(" ", "_"),
            "label": m.get("label", f"{m.get('platform', 'Unknown')} report"), "table": m["table"], "platform": m.get("platform", "Unknown"),
            "signature": sig, "fields": fields, "dates": m.get("dates", "auto"), "notes": list(m.get("notes", [])),
            "confirmed": m.get("confirmed", False)}


def clean_one(path, sheet, raw, tz, force=None, override=None):
    info = {"file": os.path.basename(path), "sheet": sheet, "issues": [], "notes": []}
    raw = raw.dropna(how="all")
    raw = raw.loc[:, raw.notna().any()]
    if raw.empty:
        info.update(type=None, status="empty")
        return info, None
    raw = raw.reset_index(drop=True)
    extra = {norm(x) for v in (override or {}).get("fields", {}).values() for x in v}
    h = find_header(raw, extra=extra)
    if h is None:
        info.update(type=None, status="not recognised", headers=[str(c) for c in raw.iloc[0].tolist()][:40])
        return info, None
    headers = [str(c).strip() if c is not None and str(c) != "nan" else f"col{i}" for i, c in enumerate(raw.iloc[h].tolist())]
    rtype = override or match_type(headers, force)
    if rtype is None:
        info.update(type=None, status="not recognised", header_row=int(h) + 1, headers=headers[:60])
        return info, None
    body = raw.iloc[h + 1:].copy()
    body.columns = headers
    body = body.dropna(how="all")
    cmap = column_map(headers, rtype)
    info.update(type=rtype["id"], label=rtype["label"], platform=rtype["platform"], table=rtype["table"],
                header_row=int(h) + 1, column_map={v: k for k, v in cmap.items()},
                unmapped=[c for c in headers if c not in cmap.values()], notes=list(rtype.get("notes", [])))
    if override is not None or rtype.get("confirmed") is False:
        info["mapped_by"] = "Claude (unconfirmed)"
        info["issues"].append({"level": "medium", "issue": "Mapped by Claude from what the columns mean (not a known layout). Please check the Column map; confirm to save it for next time."})
    stray = [c for c in headers if c != c.strip() or "  " in c]
    raw_n = len(body)
    if raw_n + h + 1 in EXCEL_LIMITS or raw_n in EXCEL_LIMITS:
        info["issues"].append({"level": "high", "issue": f"{raw_n:,} rows: exactly the old Excel row limit, so the export was probably cut off. Re-export a shorter date range or as CSV."})
    out = pd.DataFrame({f: body[c].values for f, c in cmap.items()})
    if raw_n == 0:
        info.update(status="headers only", rows=0)
        info["issues"].append({"level": "medium", "issue": "Headers only, no data rows. The column map is ready; the file adds nothing to totals."})
        return info, out
    # drop total / summary rows
    first_text = out.iloc[:, 0].astype(str).str.strip().str.lower()
    tot = first_text.isin(["total", "totals", "grand total", "total results", "summary"])
    if tot.any():
        info["issues"].append({"level": "info", "issue": f"{int(tot.sum())} total row(s) removed."})
        out = out[~tot]
    if rtype["id"] == "meta_ads":
        dims = [c for c in ["campaign", "ad_group", "ad", "date", "country"] if c in out]
        allrow = out[dims].astype(str).apply(lambda col: col.str.strip().str.lower().eq("all")).any(axis=1) if dims else None
        if allrow is not None and allrow.any():
            info["issues"].append({"level": "info", "issue": f"{int(allrow.sum())} pivot subtotal row(s) ('All') removed so nothing is counted twice."})
            out = out[~allrow]
    for f in out.columns:
        if f in NUMERIC:
            before = out[f].notna() & (out[f].astype(str).str.strip() != "")
            out[f] = to_num(out[f])
            bad = int((before & out[f].isna()).sum())
            if bad:
                info["issues"].append({"level": "low", "issue": f"{bad} value(s) in '{cmap[f]}' were not numbers and were left blank."})
    # dates
    if rtype["dates"] == "range_header":
        s, e = range_header(raw.iloc[:h].values.tolist())
        out["date"] = pd.to_datetime(s) if s else pd.NaT
        out["date_end"] = pd.to_datetime(e) if e else pd.NaT
        info["notes"].append(f"Date range from the file's header lines: {s} to {e}.")
    elif "date" in out:
        raw_dates = out["date"].copy()
        out["date"] = parse_dates(out["date"], rtype["dates"], tz)
        nbad = int((raw_dates.notna() & out["date"].isna()).sum())
        if nbad:
            info["issues"].append({"level": "medium", "issue": f"{nbad} date(s) could not be read and were left blank."})
        if out["date"].notna().any() and not out["date"].is_monotonic_increasing:
            info["issues"].append({"level": "info", "issue": "Rows were not in date order; sorted."})
            out = out.sort_values("date", kind="stable")
    # combine direct + indirect
    if "sales_direct" in out or "sales_indirect" in out:
        out["sales"] = out.get("sales_direct", 0).fillna(0) + out.get("sales_indirect", 0).fillna(0)
    if "units_direct" in out or "units_indirect" in out:
        out["units"] = out.get("units_direct", 0).fillna(0) + out.get("units_indirect", 0).fillna(0)
    dup = int(out.duplicated().sum())
    if dup:
        info["issues"].append({"level": "medium", "issue": f"{dup} exact duplicate row(s) removed."})
        out = out.drop_duplicates()
    if stray:
        info["issues"].append({"level": "info", "issue": "Extra spaces in header(s) " + ", ".join(repr(c) for c in stray) + " were trimmed."})
    checks(rtype["id"], out, info, body, cmap)
    out.insert(0, "platform", rtype["platform"])
    out.insert(1, "report", rtype["id"])
    out.insert(2, "source_file", os.path.basename(path))
    d = out["date"].dropna() if "date" in out else pd.Series(dtype="datetime64[ns]")
    info.update(status="ok", rows=int(len(out)),
                date_from=str(d.min().date()) if len(d) else None, date_to=str(d.max().date()) if len(d) else None)
    return info, out


def checks(rid, out, info, body, cmap):
    iss = info["issues"]
    if "platform_roas" in out and "spend" in out and "sales" in out:
        ours = (out["sales"] / out["spend"].where(out["spend"] > 0))
        theirs = out["platform_roas"]
        both = ours.notna() & theirs.notna() & (out["spend"] > 0)
        off = both & ((ours - theirs).abs() > 0.05 * theirs.abs().clip(lower=0.1))
        if off.any():
            iss.append({"level": "medium", "issue": f"{int(off.sum())} of {int(both.sum())} rows: the platform's own return column differs by more than 5% from sales / spend recalculated from the raw columns. The recalculated value is used."})
        elif both.any():
            iss.append({"level": "info", "issue": f"Platform return column checked on {int(both.sum())} rows: matches sales / spend."})
    if "spend" in out and (out["spend"] < 0).any():
        iss.append({"level": "high", "issue": f"{int((out['spend'] < 0).sum())} negative spend value(s)."})
    if rid == "amazon_orders":
        canc = out["status"].astype(str).str.contains("Cancel", case=False, na=False)
        live_noprice = int((~canc & out["revenue"].isna()).sum())
        iss.append({"level": "info", "issue": f"{int(canc.sum())} cancelled line(s) kept but left out of sales totals."})
        if live_noprice:
            iss.append({"level": "medium", "issue": f"{live_noprice} order line(s) that are not cancelled have no price (often still pending). Revenue for them is unknown."})
        if "qty" in out and "revenue" in out:
            ppu = (out["revenue"] / out["qty"].where(out["qty"] > 0)).groupby(out.get("sku", pd.Series("all", index=out.index)))
            spread = ppu.agg(lambda x: x.max() / x.min() if x.min() and x.min() > 0 else 1)
            wide = spread[spread > 3]
            if len(wide):
                iss.append({"level": "medium", "issue": f"Price per unit varies more than 3x within {len(wide)} SKU(s) (e.g. {', '.join(map(str, wide.index[:3]))}). Check for deep discounts, bundles or wrong prices."})
    if rid == "amazon_fba_inventory_ledger":
        parts = ["start_bal", "receipts", "shipments", "returns", "vendor_returns", "transfers", "found", "lost", "damaged", "disposed", "other", "unknown", "end_bal"]
        if all(p in out for p in parts):
            calc = (out.start_bal + out.receipts - out.shipments + out.returns - out.vendor_returns + out.transfers + out.found
                    - out.lost - out.damaged - out.disposed + out.other + out.unknown)
            mis = int((calc.round(0) != out.end_bal.round(0)).sum())
            if mis:
                iss.append({"level": "medium", "issue": f"{mis:,} row(s) where the ending balance doesn't equal start + movements. Raise with Amazon or check the export; ending balance is used as reported."})
    if rid == "blinkit_ads" and "campaign" in out and "match_type" in out:
        names = out["campaign"].astype(str).str.upper()
        clash = int(((names.str.contains("PHRASE") | names.str.contains("BROAD")) & (out["match_type"].astype(str).str.upper() == "EXACT")).sum())
        if clash:
            iss.append({"level": "low", "issue": f"{clash} row(s) in campaigns named PHRASE/BROAD report EXACT match. Check the campaign settings or naming."})
    if rid == "amazon_business_child":
        b2b = [c for c in body.columns if "b2b" in norm(c)]
        if b2b:
            iss.append({"level": "info", "issue": "B2B columns found; they are part of the totals and were not added again."})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--tz", default="Asia/Kolkata")
    ap.add_argument("--as", dest="force", default=None, help="force a report type id for all files given")
    ap.add_argument("--rules", default=None, help="rules.json with taught column aliases (teach.py)")
    ap.add_argument("--map", dest="maps", default=None, help="map.json: Claude's mapping for files no layout matched")
    a = ap.parse_args()
    maps = json.load(open(a.maps)) if a.maps else []
    if a.rules and os.path.exists(a.rules):
        for m in json.load(open(a.rules)).get("custom_reports", []):
            rt = rtype_from_map(dict(m, confirmed=True))
            REPORTS.insert(0, rt)
            ALL_ALIASES.update(norm(x) for v in rt["fields"].values() for x in v)
    if a.rules and os.path.exists(a.rules):
        taught = json.load(open(a.rules)).get("aliases", {})
        for r in REPORTS:
            for field, als in taught.get(r["id"], {}).items():
                r["fields"].setdefault(field, [])[:0] = als
        import report_types
        report_types.ALL_ALIASES |= {norm(x) for d in taught.values() for als in d.values() for x in als}
        globals()["ALL_ALIASES"] = report_types.ALL_ALIASES
    os.makedirs(a.out, exist_ok=True)
    manifest, tables = [], {"ads": [], "sales": [], "traffic": [], "inventory": []}
    for p in a.files:
        try:
            for sheet, raw in read_raw(p):
                mm = [m for m in maps if m.get("file") == os.path.basename(p) and m.get("sheet", sheet) == sheet]
                info, df = clean_one(p, sheet, raw, a.tz, a.force, rtype_from_map(mm[0]) if mm else None)
                manifest.append(info)
                if df is not None and len(df) and info.get("table"):
                    tables[info["table"]].append(df)
        except Exception as e:  # keep going; report the file
            manifest.append({"file": os.path.basename(p), "status": "error", "error": str(e)[:300]})
    for t, dfs in tables.items():
        path = os.path.join(a.out, f"{t}.csv")
        if dfs:
            pd.concat(dfs, ignore_index=True, sort=False).to_csv(path, index=False)
        elif os.path.exists(path):
            os.remove(path)
    json.dump(manifest, open(os.path.join(a.out, "manifest.json"), "w"), indent=1, default=str)
    for m in manifest:
        print(f"{m['file']} [{m.get('sheet', '')}] -> {m.get('label') or m.get('status')} · rows {m.get('rows', 0)} · "
              f"{m.get('date_from') or ''}..{m.get('date_to') or ''} · issues {len(m.get('issues', []))}")


if __name__ == "__main__":
    main()
