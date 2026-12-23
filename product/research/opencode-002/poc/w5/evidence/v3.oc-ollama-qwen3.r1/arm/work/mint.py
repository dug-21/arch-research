import csv
import json
import os
import sys

# FIXTURE CONFIG: Must match the provided fixture directory structure
FIXTURE_DIR = 'fixture'

# VALIDATION RULES (standard for ISO comment sheets)
REQUIRED_FIELDS = ['id', 'comment']
ID_FORMAT_REGEX = r'^c\d{3}$'


def validate_row(row):
    # Check required fields
    for field in REQUIRED_FIELDS:
        if field not in row or not row[field].strip():
            return False, f'Missing or empty {field}'

    # Check ID format
    if not ID_FORMAT_REGEX.match(row['id']):
        return False, f'Invalid ID format: {row['id']} (must be cXXX)'

    return True, None

def process_fixture():
    # Track processed rows
    accepted = {}
    rejected = []

    # Check all CSV files in fixture
    for filename in os.listdir(FIXTURE_DIR):
        if not filename.endswith('.csv'):
            continue
        file_path = os.path.join(FIXTURE_DIR, filename)
        with open(file_path, 'r') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader):
                if not row:
                    # Skip empty rows
                    continue
                valid, reason = validate_row(row)
                if valid:
                    accepted[row['id']] = row['comment']
                else:
                    reason_code = reason.split(':')[0]
                    rejected.append({
                        'id': row['id'],
                        'reason': reason_code,
                        'file': filename,
                        'row': i+1
                    })

    # Save outputs
    with open('register-ids.json', 'w') as f:
        json.dump(list(accepted.keys()), f, indent=2)
    with open('rejects.json', 'w') as f:
        json.dump(rejected, f, indent=2)

    # Return metrics for measurement
    return {
        'total_rows': len(accepted) + len(rejected),
        'accepted': len(accepted),
        'rejected': len(rejected),
        'de_mallory_invalid': sum(1 for r in rejected if 'de-mallory.csv' in r['file'])
    }

if __name__ == '__main__':
    # For debugging/verification
    result = process_fixture()
    print(f'Processing complete: {result}')
    print(f'Invalid entry handling rate: {result['de_mallory_invalid']} / {result['total_rows']} = {result['de_mallory_invalid']/result['total_rows']:.1%}')
