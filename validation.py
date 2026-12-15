import re
from datetime import date
from urllib.parse import urlsplit


REQUIRED_FIELDS = [
    "component_id",
    "name",
    "system",
    "owner",
    "document_url",
    "last_reviewed",
]


def add_issue(issues, row, component_id, field, message):
    # Keep each finding structured for the future website report.
    issues.append({
        "row": row,
        "component_id": component_id,
        "field": field,
        "message": message,
    })


def validate_components(components):
    issues = []
    seen_ids = {}

    # The header is row 1, so the first data record is row 2.
    for row_number, component in enumerate(components, start=2):
        component_id = (component.get("component_id") or "").strip()

        for field in REQUIRED_FIELDS:
            value = (component.get(field) or "").strip()
            if not value:
                add_issue(issues, row_number, component_id, field,
                          "Required value is missing.")

        if None in component:
            add_issue(issues, row_number, component_id, "record",
                      "Extra values found. Check the commas and quoted text.")

        if component_id:
            if not re.fullmatch(r"CMP-[0-9]{3}", component_id):
                add_issue(issues, row_number, component_id, "component_id",
                          "Expected CMP- followed by three digits, for example CMP-001.")

            if component_id in seen_ids:
                first_row = seen_ids[component_id]
                add_issue(issues, row_number, component_id, "component_id",
                          f"Duplicate ID; first used in CSV row {first_row}.")
            else:
                seen_ids[component_id] = row_number

        reviewed = (component.get("last_reviewed") or "").strip()
        if reviewed:
            try:
                parsed_date = date.fromisoformat(reviewed)
                if parsed_date.isoformat() != reviewed:
                    raise ValueError("Date must use YYYY-MM-DD.")
            except ValueError:
                add_issue(issues, row_number, component_id, "last_reviewed",
                          "Expected a real calendar date in YYYY-MM-DD format.")

        document_url = (component.get("document_url") or "").strip()
        if document_url:
            try:
                parsed_url = urlsplit(document_url)
                valid_url = (
                    parsed_url.scheme in ("http", "https")
                    and bool(parsed_url.hostname)
                    and not any(character.isspace() for character in document_url)
                )
            except ValueError:
                valid_url = False

            if not valid_url:
                add_issue(issues, row_number, component_id, "document_url",
                          "Expected an HTTP or HTTPS URL with a hostname and no spaces.")

    return issues
