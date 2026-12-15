# Engineering Data Portal

[![Build status](https://github.com/Hady0963/engineering-data-portal/actions/workflows/ci.yml/badge.svg)](https://github.com/Hady0963/engineering-data-portal/actions/workflows/ci.yml)

[Live demo](https://hady0963.github.io/engineering-data-portal/) · [Component documentation](https://hady0963.github.io/engineering-data-portal/components/) · [Data quality report](https://hady0963.github.io/engineering-data-portal/quality/)

A small engineering documentation pipeline built with **Python, Markdown, Zensical and GitHub Actions**. It turns a CSV component register into searchable documentation and a linked data quality report.

## The problem

Technical records are harder to maintain when identifiers, ownership and document references are inconsistent. This project demonstrates a repeatable workflow for checking those records and publishing their documentation from one source of data.

All component records, owners and document references are fictional. This independent portfolio project uses metadata checks to demonstrate the workflow.

## What it does

- Reads a CSV register using Python's standard library.
- Checks required fields, ID format and uniqueness, calendar dates, document URL syntax and extra CSV values.
- Generates an overview and one documentation page per record, including records that need review.
- Keeps duplicate IDs on separate pages and links findings to the source records.
- Reports overall and per-system data quality without counting the same affected record twice.
- Runs tests, generates the pages and builds the site on pushes to `main` and pull requests.
- Publishes successful `main` builds to GitHub Pages.

## Try the demo

1. Open [Components](https://hady0963.github.io/engineering-data-portal/components/) and select a component ID.
2. Open [Data Quality](https://hady0963.github.io/engineering-data-portal/quality/) and follow a finding to its component page.
3. Compare the two `CMP-004` records: both remain available on separate pages.

The included dataset deliberately contains these results:

| Metric | Value |
| --- | --- |
| Component records | 20 |
| Distinct IDs | 19 |
| Validation findings | 4 |
| Records needing review | 5 |
| Records passing checks | 15 (75%) |

Four findings affect five records because both occurrences of a duplicate ID need review. The other sample issues are a missing owner, an impossible date and a missing document URL. See [the data guide](data/README.md) for the exact CSV rows and column definitions.

## How the files fit together

| File | Responsibility |
| --- | --- |
| `data/components.csv` | Source component records |
| `main.py` | CSV loading and terminal validation output |
| `validation.py` | Reusable metadata checks and structured findings |
| `generate_docs.py` | Component pages and quality report generation |
| `docs/` | Homepage and generated Markdown documentation |
| `zensical.toml` | Website navigation, appearance and public URL |
| `.github/workflows/ci.yml` | Automated tests, build and Pages deployment |

## Run locally

Use Python 3.14. On Windows, open PowerShell and run:

```powershell
git clone https://github.com/Hady0963/engineering-data-portal.git
cd engineering-data-portal
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe generate_docs.py
.\.venv\Scripts\python.exe -m zensical serve
```

Open <http://localhost:8000/>. On macOS or Linux, use `.venv/bin/python` in place of `.\.venv\Scripts\python.exe`.

After editing the CSV file, rerun `generate_docs.py` to refresh the component pages and report. Zensical watches the resulting Markdown files. Generated pages include an ownership comment; the generator preserves handwritten files and removes only its own obsolete component pages.

## Tests and build

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
.\.venv\Scripts\python.exe generate_docs.py
.\.venv\Scripts\python.exe -m zensical build --clean
```

The 18 tests cover validation rules, quoted CSV values, duplicate page handling, safe regeneration, report counts, links and empty datasets. The generated static website is written to `site/`.

To inspect validation findings in the terminal:

```powershell
.\.venv\Scripts\python.exe main.py
```

This command returns exit code `0` for no findings, `1` for data quality findings and `2` for an input failure. The bundled demo intentionally returns `1`. Documentation generation returns `0` when the review pages are generated successfully, allowing the expected demo findings to remain visible on the website.

## Deployment

The GitHub Actions workflow tests and builds each change. Only successful runs on `main` publish to the `github-pages` environment; pull requests run the checks and build without publishing. To initialize a fork, select **Settings → Pages → Source → GitHub Actions** and update `site_url` in `zensical.toml` for the fork's Pages address.

Zensical is pinned to `0.1.6` so local builds and automation use the same direct dependency version.

## Scope and next improvements

The demo validates metadata and generates static documentation. Document URLs use `example.com` placeholders; URL availability and engineering calculations are outside the checks. Possible extensions include SharePoint or Azure integration, configurable review intervals and a larger dataset.

Built by **Abdulhady Ghabour**.
