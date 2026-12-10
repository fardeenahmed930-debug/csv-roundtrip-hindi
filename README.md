# CSV Roundtrip Hindi

Compare a UTF-8 source CSV and a spreadsheet export to find changed Hindi text, lost leading zeros, date rewrites, and other cell differences. The CLI matches rows by an exact string ID, so reordering rows and columns does not create false differences.

## Run the demo

Requires Python 3.10 or later and uses only the standard library.

```bash
python csv_roundtrip.py original.csv exported.csv
```

The command exits with status 1 and reports three changed cells on `order-1`:

| Column | Before | After |
| --- | --- | --- |
| hindi | नमस्ते | ?????? |
| postal_code | 00123 | 123 |
| delivery_date | 2026-12-10 | 10/12/2026 |

Output is JSON. Hindi strings are escaped in the raw JSON for compatibility with legacy consoles. JSON viewers decode those escapes to the original text.

## Compare your files

```bash
python csv_roundtrip.py source.csv export.csv --id-column order_id > report.json
```

Use comma-delimited UTF-8 files with a header and a unique nonblank ID per row. UTF-8 BOMs, quoted commas, and multiline cells are supported. The report includes added and removed rows and columns as well as cell changes. Exit codes are 0 for an identical comparison, 1 for differences, and 2 for invalid input or I/O errors.

IDs are compared as text because dropping a leading zero may change which record an ID refers to. Changed IDs therefore appear as one removed ID and one added ID. The CLI compares cell values exactly and leaves both inputs untouched. Reviewers decide whether a changed value is acceptable or needs correction. Both files are indexed in memory.

## Tests

```bash
python -m unittest -v
```
