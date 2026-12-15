# Engineering Data Portal

A personal portfolio demo for organizing engineering component data, automating data checks with Python and publishing documentation with Zensical.

## Milestones 1 to 6: component documentation and data quality reporting

The current version contains a documentation homepage, 20 fictional component records, a Python validator and a generator that creates a component overview, individual documentation pages and a data quality report. GitHub automation and public deployment are the remaining milestones.

Setup status: the local Zensical build and browser preview have been confirmed.

## Run on Windows

Open PowerShell in this project directory. Install Python 3.14 if Python is not already available.

Create an isolated Python environment:

```powershell
python -m venv .venv
```

Install the project's dependency:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Start the local preview:

```powershell
.\.venv\Scripts\zensical.exe serve
```

Open <http://127.0.0.1:8000/>. Keep the terminal running while using the preview. Stop it with **Ctrl+C**.

These commands use the virtual environment directly, so activating it or changing PowerShell's execution policy is unnecessary. If `python` is unavailable but the Windows Python launcher is installed, use `py -3.14 -m venv .venv` for the first command.

## Read and display the component data

Open a second terminal in the project directory if the Zensical preview is already running. Run:

```powershell
.\.venv\Scripts\python.exe main.py
```

The output begins with:

```text
Engineering Data Portal
Loaded 20 component records.
CSV row 1 contains the column names; data starts at row 2.

CSV row 2 | ID: CMP-001 - Exhaust temperature sensor
   System: Exhaust
   Owner: Demo Engineer A
   Document: https://docs.example.com/DOC-001
   Last reviewed: 2026-11-02
```

The program displays all 20 records and then prints the validation findings. Both sections use the same CSV row numbers, with the column names counted as row 1. The bundled demo produces this summary:

```text
Data validation
Found 4 validation issues.
CSV row 8 | ID: CMP-007 | Field: owner | Required value is missing.
CSV row 15 | ID: CMP-014 | Field: last_reviewed | Expected a real calendar date in YYYY-MM-DD format.
CSV row 16 | ID: CMP-004 | Field: component_id | Duplicate ID; first used in CSV row 5.
CSV row 19 | ID: CMP-018 | Field: document_url | Required value is missing.
```

Duplicate identifiers and empty fields are preserved, and dates remain strings in the loaded data. Validation checks their contents without modifying the CSV file or generating website pages.

The loader and validator use only Python's standard library. No additional package installation is needed for them. The program finds the CSV file relative to the script's location, so the data path also works when launched from another directory.

## Generate the component documentation

Run the generator from the project directory:

```powershell
.\.venv\Scripts\python.exe generate_docs.py
```

For the demo dataset it creates `docs/components/index.md`, 20 individual Markdown pages and the data quality report at `docs/quality/index.md`. Start the website preview:

```powershell
.\.venv\Scripts\zensical.exe serve
```

Open <http://localhost:8000/components/> and select a component ID. Each page shows all six data fields, the source CSV row and any record-level findings. The overview includes every record; both occurrences of a repeated ID are marked **Needs review**. Select **Data Quality** in the sidebar for the combined report.

Unique valid identifiers use filenames such as `cmp-001.md`. The two demo records sharing `CMP-004` use `cmp-004-row-5.md` and `cmp-004-row-16.md`. Invalid or missing IDs use a safe row-based filename. No record can overwrite another record's page.

After changing `data/components.csv`, run `generate_docs.py` again. Zensical watches the resulting Markdown files; it does not run our generator when the CSV changes. Generated pages include an ownership comment. The generator refreshes its own files and removes its obsolete Markdown pages. Handwritten files are preserved, and an existing handwritten page with a conflicting filename causes a clear error.

The generation command returns `0` when the pages are created, even when demo data has validation findings. The records remain visible for review. The separate `main.py` validation command still returns `1` for findings, preserving its use as a data-quality check. Input or generation failures return `2`.

## Data quality report

Open <http://localhost:8000/quality/> after running the generator. The report contains totals, all validation findings linked to the relevant component pages, a list of records needing review and a breakdown by system.

The bundled demo has 20 records, 19 distinct nonempty IDs and 4 validation findings. Five records need review, because both records with `CMP-004` are affected. The other 15 records pass the metadata checks, giving a 75.0% pass rate. Each record is counted once even when it has several findings. All counts are calculated from the input data.

The report uses the same CSV row numbers and review rules as the component pages. For an empty dataset the percentage is shown as `N/A`, and the report clearly states that no records are available. These are metadata consistency checks; document availability and engineering correctness are outside their scope.

## Validation rules

- Require the six documented columns in the expected order.
- Find missing or whitespace-only values in all required fields.
- Check component identifiers against `CMP-` followed by three digits.
- Detect repeated identifiers and reference the first row that used the ID.
- Require real calendar dates in `YYYY-MM-DD` format.
- Check document URL syntax for an HTTP or HTTPS scheme, a hostname and no whitespace. No network request is made.
- Report extra values in a CSV record.

Findings are dictionaries containing `row`, `component_id`, `field` and `message`. The same findings are used in the terminal output, component details and website report. CSV row numbers count records, including the header as row 1; a quoted multiline value may span more than one physical text line.

The process returns exit code `0` for no findings, `1` for data-quality findings and `2` for an input failure such as a missing file, unreadable CSV or unexpected header. The bundled demo intentionally returns `1`. This exit code will let later automation detect data-quality failures.

## Run the validation tests

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

The tests cover the four demo findings, valid leap dates, impossible and incorrectly formatted dates, missing required values, duplicate IDs, malformed IDs and URLs, BOM/quoted-comma CSV input and unexpected headers. Generation tests check that all 20 pages are linked, duplicates remain separate, invalid IDs cannot become unsafe paths, text is escaped and rebuilds preserve handwritten notes while removing obsolete generated pages. Report tests check totals and links, system counts, multiple findings on one record, three-record duplicate groups, clean and empty datasets and protection of handwritten reports. Tests use temporary data and preserve the demo CSV.

## Edit the homepage

Edit `docs/index.md` and save. Zensical rebuilds the preview automatically. The `zensical.toml` file controls the site name, navigation and appearance.

## Build the static site

```powershell
.\.venv\Scripts\python.exe generate_docs.py
.\.venv\Scripts\zensical.exe build --clean
```

The generated website is written to `site/`. That directory and `.venv/` are excluded from Git because they can be recreated.

## Project files

| File | Purpose |
| --- | --- |
| `docs/index.md` | Homepage written in Markdown |
| `zensical.toml` | Website configuration |
| `requirements.txt` | Dependency needed to run Zensical |
| `.gitignore` | Files to exclude from version control |
| `main.py` | Loads and displays the CSV records, then prints validation findings |
| `validation.py` | Required columns and reusable data-quality checks |
| `test_validation.py` | Automated tests for the loader and validation rules |
| `generate_docs.py` | Generates the component overview, detail pages and quality report |
| `test_generate_docs.py` | Tests page generation, duplicate handling and safe regeneration |
| `test_quality_report.py` | Tests report totals, links, duplicate groups and empty data |
| `docs/components/` | Generated component overview and detail pages |
| `docs/quality/index.md` | Generated data quality report |
| `data/components.csv` | 20 fictional component records, including deliberate data issues |
| `data/README.md` | Column definitions and expected data-quality findings |

## Demo data

The dataset contains fictional records only, with placeholder document URLs under `example.com`. It includes a missing owner, an invalid date, a duplicate identifier and a missing document URL to demonstrate validation. See [the data guide](data/README.md) for exact rows and rules. This independent project is not affiliated with any company and does not provide engineering calculations.

## References

- [Zensical installation](https://zensical.org/docs/get-started/)
- [Create a Zensical site](https://zensical.org/docs/create-your-site/)
