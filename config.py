"""
Configuration setting for the sheets-to-txt pipeline.
"""

# Google Sheets settings
SPREADSHEET_NAME = 'sire'
WORKSHEET_NAME = 'sire'

# File paths
CREDENTIALS_FILE = 'credentials.json'
OUTPUT_FILE = 'sire_report.txt'

# Mapping file paths
MAPPING_FILES = {
    'document_type': './mappings/document_codes.csv',
    'country': './mappings/country_codes.csv'
}

# Column indices for mappings (0-indexed)
COLUMN_MAPPINGS = {
    'document_type': [2],
    'country': [4, 10, 11]
}

# API Scopes
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]