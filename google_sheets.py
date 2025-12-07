import os
import logging
from typing import List, Dict, Any, Optional
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

logger = logging.getLogger(__name__)

class GoogleSheetsIntegration:
    def __init__(self, credentials_file: str, spreadsheet_id: str):
        """
        Initialize Google Sheets integration
        
        Args:
            credentials_file: Path to service account JSON file
            spreadsheet_id: Google Sheets spreadsheet ID
        """
        self.credentials_file = credentials_file
        self.spreadsheet_id = spreadsheet_id
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Sheets API using service account"""
        try:
            scopes = ['https://www.googleapis.com/auth/spreadsheets.readonly']
            credentials = Credentials.from_service_account_file(
                self.credentials_file,
                scopes=scopes
            )
            self.service = build('sheets', 'v4', credentials=credentials)
            logger.info("Successfully authenticated with Google Sheets API")
        except Exception as e:
            logger.error(f"Failed to authenticate with Google Sheets: {e}")
            raise
    
    def read_sheet_data(self, sheet_name: str, range_name: str = None) -> List[List[Any]]:
        """
        Read data from a specific sheet
        
        Args:
            sheet_name: Name of the sheet to read from
            range_name: Range in A1 notation (optional, defaults to entire sheet)
        
        Returns:
            List of rows, where each row is a list of cell values
        """
        try:
            if range_name is None:
                # Read entire sheet
                range_name = f"{sheet_name}"
            else:
                range_name = f"{sheet_name}!{range_name}"
            
            sheet = self.service.spreadsheets()
            result = sheet.values().get(
                spreadsheetId=self.spreadsheet_id,
                range=range_name
            ).execute()
            
            values = result.get('values', [])
            logger.info(f"Read {len(values)} rows from sheet '{sheet_name}'")
            return values
        except HttpError as error:
            logger.error(f"HTTP error reading sheet '{sheet_name}': {error}")
            return []
        except Exception as e:
            logger.error(f"Error reading sheet '{sheet_name}': {e}")
            return []
    
    def get_headers_and_rows(self, sheet_name: str, header_row: int = 1) -> tuple:
        """
        Get headers and data rows separately
        
        Args:
            sheet_name: Name of the sheet to read from
            header_row: Row number containing headers (1-indexed)
        
        Returns:
            Tuple of (headers_list, data_rows_list)
        """
        data = self.read_sheet_data(sheet_name)
        if not data:
            return [], []
        
        if len(data) < header_row:
            logger.warning(f"Sheet has fewer rows than expected header row {header_row}")
            return [], []
        
        headers = data[header_row - 1]  # Convert to 0-indexed
        rows = data[header_row:]  # Data starts after header row
        
        return headers, rows
    
    def validate_student_columns(self, headers: List[str]) -> bool:
        """
        Validate that required columns exist for student data
        
        Args:
            headers: List of column headers from the sheet
        
        Returns:
            True if all required columns are present
        """
        required_columns = ['student_id', 'passport_series', 'full_name', 'email', 'phone', 'department', 'year']
        
        # Normalize headers to lowercase and strip spaces
        normalized_headers = [h.lower().strip() for h in headers]
        
        missing_columns = []
        for col in required_columns:
            if col not in normalized_headers:
                missing_columns.append(col)
        
        if missing_columns:
            logger.error(f"Missing required columns in sheet: {missing_columns}")
            logger.info(f"Available columns: {normalized_headers}")
            return False
        
        return True
    
    def extract_student_data(self, headers: List[str], rows: List[List[Any]]) -> List[Dict[str, Any]]:
        """
        Extract student data from sheet rows based on headers
        
        Args:
            headers: Column headers from the sheet
            rows: Data rows from the sheet
        
        Returns:
            List of dictionaries containing student data
        """
        if not self.validate_student_columns(headers):
            return []
        
        # Normalize headers to lowercase and strip spaces
        normalized_headers = [h.lower().strip() for h in headers]
        
        students = []
        for row_num, row in enumerate(rows, start=2):  # Start from row 2 since header is row 1
            if len(row) < len(normalized_headers):
                # Pad row with empty values if it has fewer columns than headers
                row.extend([''] * (len(normalized_headers) - len(row)))
            
            # Create a dictionary mapping normalized headers to row values
            student_data = {}
            for i, header in enumerate(normalized_headers):
                if i < len(row):
                    student_data[header] = row[i].strip() if isinstance(row[i], str) else str(row[i])
                else:
                    student_data[header] = ''
            
            # Add to students list if we have required fields
            if student_data.get('student_id') and student_data.get('passport_series'):
                # Convert year to integer if possible
                year = student_data.get('year', '')
                try:
                    year = int(year) if year.strip().isdigit() else None
                except:
                    year = None
                
                students.append({
                    'student_id': student_data['student_id'],
                    'passport_series': student_data['passport_series'],
                    'full_name': student_data.get('full_name', ''),
                    'email': student_data.get('email', ''),
                    'phone': student_data.get('phone', ''),
                    'department': student_data.get('department', ''),
                    'year': year
                })
        
        logger.info(f"Extracted {len(students)} valid student records")
        return students
    
    def fetch_students_from_sheet(self, sheet_name: str = 'Students', header_row: int = 1) -> List[Dict[str, Any]]:
        """
        Fetch and parse student data from Google Sheet
        
        Args:
            sheet_name: Name of the sheet containing student data
            header_row: Row number containing headers (1-indexed)
        
        Returns:
            List of student dictionaries
        """
        try:
            logger.info(f"Fetching students from sheet '{sheet_name}', header row {header_row}")
            headers, rows = self.get_headers_and_rows(sheet_name, header_row)
            
            if not headers:
                logger.error(f"No headers found in sheet '{sheet_name}'")
                return []
            
            if not rows:
                logger.warning(f"No data rows found in sheet '{sheet_name}'")
                return []
            
            students = self.extract_student_data(headers, rows)
            logger.info(f"Successfully fetched {len(students)} students from Google Sheet")
            return students
            
        except Exception as e:
            logger.error(f"Error fetching students from sheet '{sheet_name}': {e}")
            return []
    
    def test_connection(self) -> bool:
        """
        Test connection to Google Sheets
        
        Returns:
            True if connection is successful
        """
        try:
            # Try to read a small range to test connection
            result = self.service.spreadsheets().get(spreadsheetId=self.spreadsheet_id).execute()
            logger.info(f"Successfully connected to spreadsheet: {result.get('properties', {}).get('title', 'Unknown')}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Google Sheets: {e}")
            return False