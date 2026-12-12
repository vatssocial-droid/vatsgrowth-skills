# When a file is not recognised

Vatsgrowth Marketplace Report Cleaner by Vaibhav Vats · CC BY 4.0

1. Read the headers the cleaner printed in manifest.json.
2. **A known report with renamed columns:** add the new names to the right `fields` and `signature` lists in `scripts/report_types.py` (compare after `norm()`: lower case, symbols become spaces). Run again.
3. **One file, odd headers:** run that file alone with `--as <report id>` (ids are in `report_types.py`).
4. **A new report:** add an entry to `REPORTS` with `id`, `label`, `table` (ads / sales / traffic / inventory), `platform`, `signature` (2–4 header groups that only this report has), `fields`, `dates` (`auto`, `dmy`, `iso_utc`, `range_header`) and `notes`. Put more specific reports before general ones: the first full match wins.
5. Never map a column you are unsure of: leave it unmapped (it is listed as "(not used)" in the Column map).
