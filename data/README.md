# Fictional component data

`components.csv` contains 20 fictional component records for this independent portfolio demo. The system names, component assignments, owners and document references are illustrative. They do not describe an actual engine or company dataset.

## CSV format

CSV means comma-separated values. The first line contains the column names. Each following line contains one record, with values in the same order as the column names.

- Encoding: UTF-8.
- Separator: comma (`,`).
- First line: column headers.
- Required columns: all six columns below, in the documented order.
- Intended dates: real calendar dates in `YYYY-MM-DD` format.
- Missing values: empty fields between commas.
- Text containing a comma must be enclosed in double quotes, for example `"Sensor, inlet"`.

## Data dictionary

| Column | Meaning | Example | Intended rule |
| --- | --- | --- | --- |
| `component_id` | Identifier for one component | `CMP-001` | Required and unique; format `CMP-` followed by three digits |
| `name` | Component name | `Exhaust temperature sensor` | Required |
| `system` | Illustrative system category | `Exhaust` | Required |
| `owner` | Fictional person responsible for the record | `Demo Engineer A` | Required |
| `document_url` | Placeholder technical document URL | `https://docs.example.com/DOC-001` | Required; HTTP or HTTPS URL with a hostname |
| `last_reviewed` | Date when the record was last reviewed | `2026-11-02` | Required; valid calendar date in `YYYY-MM-DD` format |

Document URLs use the reserved example domain `example.com` and are placeholders. Validation checks whether a URL is present and has an HTTP or HTTPS scheme, a hostname and no whitespace. It makes no network requests.

## Deliberate data issues

The CSV file is structurally readable. Four deliberate data-quality scenarios demonstrate the validator. Keep this original dataset to reproduce the demo findings.

CSV line numbers below count the header as line 1. In this dataset each record occupies one physical line. The validator numbers CSV records, so quoted multiline values would change the correspondence with physical line numbers.

| Scenario | CSV line(s) | Identifier | Expected finding |
| --- | --- | --- | --- |
| Missing owner | 8 | `CMP-007` | `owner` is empty |
| Invalid date | 15 | `CMP-014` | `2026-02-30` is not a real calendar date |
| Duplicate identifier | 5 and 16 | `CMP-004` | Two records share the same identifier |
| Missing document URL | 19 | `CMP-018` | `document_url` is empty |

There are 20 data records and 19 distinct component identifiers. The validator reports four findings: one per scenario. The duplicate finding is attached to row 16 and references the original in row 5. Finding counts differ from the number of records involved.

The validator trims surrounding whitespace for checks without changing the source values. Empty and whitespace-only values are missing. Duplicate identifiers are compared after trimming and remain case-sensitive. Unexpected headers stop loading with a clear message; extra values within a record produce a finding.

## Current milestone

The Python program in `../main.py` reads and displays all 20 records, then calls `../validation.py` to report the four intentional findings in the terminal. The source data is preserved.

Run the generator from the project root using `.\.venv\Scripts\python.exe generate_docs.py` to create the component overview, 20 detail pages in `../docs/components/` and the quality report in `../docs/quality/index.md`. Both records sharing `CMP-004` get separate pages and are marked for review. Other data issues are shown on the relevant detail pages.

The quality report calculates totals and per-system counts from the dataset. Its four findings affect five records, including both occurrences of the duplicate ID. This leaves 15 of 20 records passing the metadata checks (75.0%). Multiple findings on a single record do not cause that record to be counted more than once.

After editing the CSV file, rerun the generator to refresh the pages. Saving the CSV alone does not update the component documentation.
