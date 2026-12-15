import csv
import sys
from pathlib import Path

from validation import REQUIRED_FIELDS, validate_components


def load_components(csv_path):
    # Read each CSV record as a dictionary using the column names.
    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        if reader.fieldnames != REQUIRED_FIELDS:
            raise ValueError("CSV header must be: " + ",".join(REQUIRED_FIELDS))
        components = list(reader)

    return components


def main():
    # Find the data relative to this script, not the terminal's directory.
    project_dir = Path(__file__).resolve().parent
    csv_path = project_dir / "data" / "components.csv"

    try:
        components = load_components(csv_path)
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        print(f"Could not load component data: {error}", file=sys.stderr)
        return 2

    print("Engineering Data Portal")
    print(f"Loaded {len(components)} component records.")
    print("CSV row 1 contains the column names; data starts at row 2.")
    print()

    # Use the same CSV row numbers as the validation findings.
    for row_number, component in enumerate(components, start=2):
        print(f"CSV row {row_number} | ID: {component['component_id']} - {component['name']}")
        print(f"   System: {component['system']}")
        print(f"   Owner: {component['owner']}")
        print(f"   Document: {component['document_url']}")
        print(f"   Last reviewed: {component['last_reviewed']}")
        print()

    issues = validate_components(components)
    print("Data validation")

    if issues:
        print(f"Found {len(issues)} validation issues.")
        for issue in issues:
            print(
                f"CSV row {issue['row']} | ID: {issue['component_id']} | "
                f"Field: {issue['field']} | {issue['message']}"
            )
        return 1

    print("No validation issues found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
