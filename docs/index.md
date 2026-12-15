# Engineering Data Portal

An independent portfolio project exploring how Python automation can help engineers organize component data and maintain technical documentation.

## Explore the demo

[Browse the component records](components/index.md) to view the generated documentation. Each record links to a detail page with its source CSV row and metadata checks. All data is fictional.

[Open the data quality report](quality/index.md) for a summary of the checks, links to the findings and a breakdown by system.

## The problem

Component information can be difficult to use when identifiers, owners and document references are scattered across spreadsheets. Missing information and duplicate records make it harder to find a reliable starting point.

## The planned workflow

1. Read component records from a CSV file.
2. Check for duplicate identifiers, missing information and invalid dates.
3. Generate a documentation page for each component.
4. Publish a data quality report alongside the component overview.

## Current progress

| Area | Status |
| --- | --- |
| Documentation homepage | Local build and browser preview confirmed |
| Sample component data | 20 fictional records prepared, including deliberate data issues |
| Python CSV import | Reads and displays all 20 records in the terminal |
| Data validation | Reports missing values, duplicate IDs, invalid ID/date/URL formats and extra CSV values in the terminal |
| Generated component pages | Component overview and 20 detail pages generated from the CSV file |
| Data quality report | Summary, linked findings, affected records and a breakdown by system |
| Automated publishing | GitHub Actions tests, generates and builds changes; successful main builds publish to GitHub Pages |

The portal combines a fictional dataset, metadata validation, generated component documentation and a linked quality report. The demo dataset produces four deliberate validation findings affecting five records, including both records sharing the duplicate ID. GitHub Actions runs the checks and publishes successful main builds to GitHub Pages.

## About this demo

All component records introduced in this project will be fictional and clearly labelled. This is a personal portfolio project, independent of any employer. It is not an engineering calculation tool.

Built by **Abdulhady Ghabour** using Python, Markdown and Zensical.
