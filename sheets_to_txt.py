"""
Extract data from Google Sheets and apply mappings to create a .txt report.
"""


import csv
import gspread
from google.oauth2.service_account import Credentials
import config


def load_mapping(filepath):
    """Load a mapping from a CSV file into a dictionary"""
    mapping = {}
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                mapping[row['key'].lower()] = row['value']
        print(f"✅ Loaded {len(mapping)} mappings from {filepath}")
    except FileNotFoundError:
        print(f"⚠️  Warninng: {filepath} not found. Skipping this mapping.")
    return mapping


def get_sheet_data(spreadsheet_name, worksheet_name):
    """Authenticate and fetch data from Google Sheets"""
    creds = Credentials.from_service_account_file(
        config.CREDENTIALS_FILE, 
        scopes=config.SCOPES
    )
    client = gspread.authorize(creds)

    sheet = client.open(spreadsheet_name).worksheet(worksheet_name)
    data = sheet.get_all_values()
    
    print(f"✅ Fetched {len(data)} rows from {spreadsheet_name} - {worksheet_name}")
    return data


def apply_mappings(data, mappings, column_mappings):
    """Apply mappings to the data based on specified column indices"""
    rows_processed = 0
    unmapped_values = {} # Track what didn't match

    for row_idx, row in enumerate(data[1:], start=2): # skip header
        for mapping_name, column_indices in column_mappings.items():
            # Convert single int into list for uniform handling
            if isinstance(column_indices, int):
                column_indices = [column_indices]

            # Apply mapping for each specified column
            for column_idx in column_indices:
                if mapping_name in mappings and column_idx < len(row):
                    original_value = row[column_idx]

                    lookup_key = original_value.lower()
                
                    if lookup_key in mappings[mapping_name]:
                        row[column_idx] = mappings[mapping_name][lookup_key]
                    else:
                        # Value not found in mapping, log it
                        if mapping_name not in unmapped_values:
                            unmapped_values[mapping_name] = {}
                        if original_value not in unmapped_values[mapping_name]:
                            unmapped_values[mapping_name][original_value] = []
                        unmapped_values[mapping_name][original_value].append(row_idx)
        
        rows_processed += 1
    
    # Report unmapped values
    if unmapped_values:
        print("⚠️  Unmapped values found:")
        for mapping_name, values in unmapped_values.items():
            print(f"\n {mapping_name} mapping:")
            for value, rows in values.items():
                print(f"    '{value}' in row(s): {rows}")
        print()

    print(f"✅ Applied mappings to {rows_processed} rows")
    return data


def write_to_file(data, output_file):
    """Write the processed data to a .txt file with tab delimiters"""
    with open(output_file, 'w', encoding='utf-8') as f:
        lines = ['\t'.join(row) for row in data[1:]] # skip header row
        f.write('\n'.join(lines))
    print(f"✅ File created successfully: {output_file}")
    print(f"Rows written: {len(data) - 1}") # subtract 1 for header row


def main():
    """Main pipeline execution"""
    print("=" * 50)
    print("🚀 Starting sheets-to-txt pipeline...")
    print("=" * 50)

    mappings = {}
    for name, filepath in config.MAPPING_FILES.items():
        mappings[name] = load_mapping(filepath)

    # fetch data from Google Sheets
    data = get_sheet_data(config.SPREADSHEET_NAME, config.WORKSHEET_NAME)

    # Apply mappings
    data = apply_mappings(data, mappings, config.COLUMN_MAPPINGS)

    # Write to output file
    write_to_file(data, config.OUTPUT_FILE)

    print("=" * 50)
    print("✅ Pipeline completed successfully!")
    print(f"total rows: {len(data)}")
    print(f"Output: {config.OUTPUT_FILE}")
    print("=" * 50)

if __name__ == "__main__":
    main()