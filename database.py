import sqlite3
import os
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, db_path: str = "university_bot.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize the database with all required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table - stores user information
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE NOT NULL,
                full_name TEXT,
                phone_number TEXT,
                student_id TEXT,
                passport_series TEXT,
                user_type TEXT CHECK(user_type IN ('student', 'guest')) DEFAULT 'guest',
                language TEXT DEFAULT 'en',
                is_verified BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Departments table - stores available departments
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS departments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Request types table - stores different types of requests per department
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS request_types (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                department_id INTEGER,
                name TEXT NOT NULL,
                description TEXT,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (department_id) REFERENCES departments (id)
            )
        ''')
        
        # Inquiries table - stores user inquiries
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS inquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                department_id INTEGER,
                request_type_id INTEGER,
                title TEXT,
                description TEXT,
                status TEXT CHECK(status IN ('pending', 'in_progress', 'resolved', 'cancelled')) DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                admin_response TEXT,
                admin_responded_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (department_id) REFERENCES departments (id),
                FOREIGN KEY (request_type_id) REFERENCES request_types (id)
            )
        ''')
        
        # Admin users table - stores authorized admin users
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE NOT NULL,
                full_name TEXT,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Student cache table - for fast student verification
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS student_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT UNIQUE NOT NULL,
                passport_series TEXT NOT NULL,
                full_name TEXT,
                email TEXT,
                phone TEXT,
                department TEXT,
                year INTEGER,
                is_active BOOLEAN DEFAULT 1,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Insert default departments if they don't exist
        default_departments = [
            ("Dean's Office", "Academic affairs and student services"),
            ("Marketing", "Admissions and marketing services"),
            ("Academic Department", "Academic programs and courses"),
            ("Accounting", "Financial and payment services")
        ]
        
        for dept_name, dept_desc in default_departments:
            cursor.execute('''
                INSERT OR IGNORE INTO departments (name, description) 
                VALUES (?, ?)
            ''', (dept_name, dept_desc))
        
        # Insert default request types for departments
        # Dean's Office requests
        cursor.execute('SELECT id FROM departments WHERE name = ?', ("Dean\'s Office",))
        deans_office_id = cursor.fetchone()
        if deans_office_id:
            deans_office_id = deans_office_id[0]
            default_deans_requests = [
                ("Certificate", "Request for various certificates"),
                ("Transcript", "Request for academic transcripts"),
                ("Summons", "Request for summonses"),
                ("Question", "General academic question")
            ]
            
            for req_name, req_desc in default_deans_requests:
                cursor.execute('''
                    INSERT OR IGNORE INTO request_types (department_id, name, description) 
                    VALUES (?, ?, ?)
                ''', (deans_office_id, req_name, req_desc))
        
        # Marketing requests
        cursor.execute('SELECT id FROM departments WHERE name = ?', ("Marketing",))
        marketing_id = cursor.fetchone()
        if marketing_id:
            marketing_id = marketing_id[0]
            default_marketing_requests = [
                ("Contract check", "Check contract status"),
                ("Receipt check", "Check payment receipts"),
                ("Question", "General marketing question")
            ]
            
            for req_name, req_desc in default_marketing_requests:
                cursor.execute('''
                    INSERT OR IGNORE INTO request_types (department_id, name, description) 
                    VALUES (?, ?, ?)
                ''', (marketing_id, req_name, req_desc))
        
        # Academic Department requests
        cursor.execute('SELECT id FROM departments WHERE name = ?', ("Academic Department",))
        academic_id = cursor.fetchone()
        if academic_id:
            academic_id = academic_id[0]
            default_academic_requests = [
                ("Course Registration", "Register for courses"),
                ("Schedule Change", "Request schedule changes"),
                ("Grade Inquiry", "Inquire about grades"),
                ("Question", "General academic question")
            ]
            
            for req_name, req_desc in default_academic_requests:
                cursor.execute('''
                    INSERT OR IGNORE INTO request_types (department_id, name, description) 
                    VALUES (?, ?, ?)
                ''', (academic_id, req_name, req_desc))
        
        # Accounting requests
        cursor.execute('SELECT id FROM departments WHERE name = ?', ("Accounting",))
        accounting_id = cursor.fetchone()
        if accounting_id:
            accounting_id = accounting_id[0]
            default_accounting_requests = [
                ("Payment Verification", "Verify payment status"),
                ("Fee Inquiry", "Inquire about fees"),
                ("Receipt", "Request payment receipt"),
                ("Question", "General accounting question")
            ]
            
            for req_name, req_desc in default_accounting_requests:
                cursor.execute('''
                    INSERT OR IGNORE INTO request_types (department_id, name, description) 
                    VALUES (?, ?, ?)
                ''', (accounting_id, req_name, req_desc))
        
        conn.commit()
        conn.close()
        logger.info("Database initialized successfully")
    
    def get_connection(self):
        """Get a database connection"""
        return sqlite3.connect(self.db_path)
    
    def add_user(self, telegram_id: int, full_name: str = None, phone_number: str = None, 
                 student_id: str = None, passport_series: str = None, user_type: str = 'guest',
                 language: str = 'en', is_verified: bool = False) -> bool:
        """Add a new user to the database"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO users 
                (telegram_id, full_name, phone_number, student_id, passport_series, 
                 user_type, language, is_verified, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (telegram_id, full_name, phone_number, student_id, passport_series, 
                  user_type, language, is_verified))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error adding user {telegram_id}: {e}")
            return False
    
    def get_user(self, telegram_id: int) -> Optional[Dict[str, Any]]:
        """Get user information by telegram ID"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, telegram_id, full_name, phone_number, student_id, 
                       passport_series, user_type, language, is_verified
                FROM users WHERE telegram_id = ?
            ''', (telegram_id,))
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'id': result[0],
                    'telegram_id': result[1],
                    'full_name': result[2],
                    'phone_number': result[3],
                    'student_id': result[4],
                    'passport_series': result[5],
                    'user_type': result[6],
                    'language': result[7],
                    'is_verified': result[8]
                }
            return None
        except Exception as e:
            logger.error(f"Error getting user {telegram_id}: {e}")
            return None
    
    def update_user_language(self, telegram_id: int, language: str) -> bool:
        """Update user's language preference"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE users SET language = ?, updated_at = CURRENT_TIMESTAMP 
                WHERE telegram_id = ?
            ''', (language, telegram_id))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error updating language for user {telegram_id}: {e}")
            return False
    
    def verify_student(self, student_id: str, passport_series: str) -> Optional[Dict[str, Any]]:
        """Verify student against cached data"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT student_id, passport_series, full_name, email, phone, department, year
                FROM student_cache 
                WHERE student_id = ? AND passport_series = ? AND is_active = 1
            ''', (student_id, passport_series))
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'student_id': result[0],
                    'passport_series': result[1],
                    'full_name': result[2],
                    'email': result[3],
                    'phone': result[4],
                    'department': result[5],
                    'year': result[6]
                }
            return None
        except Exception as e:
            logger.error(f"Error verifying student {student_id}: {e}")
            return None
    
    def get_departments(self) -> List[Dict[str, Any]]:
        """Get all active departments"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, name, description, is_active
                FROM departments WHERE is_active = 1
                ORDER BY name
            ''')
            results = cursor.fetchall()
            conn.close()
            
            return [{'id': r[0], 'name': r[1], 'description': r[2], 'is_active': r[3]} for r in results]
        except Exception as e:
            logger.error(f"Error getting departments: {e}")
            return []
    
    def get_request_types_by_department(self, department_id: int) -> List[Dict[str, Any]]:
        """Get all active request types for a department"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, name, description
                FROM request_types 
                WHERE department_id = ? AND is_active = 1
                ORDER BY name
            ''', (department_id,))
            results = cursor.fetchall()
            conn.close()
            
            return [{'id': r[0], 'name': r[1], 'description': r[2]} for r in results]
        except Exception as e:
            logger.error(f"Error getting request types for department {department_id}: {e}")
            return []
    
    def create_inquiry(self, user_id: int, department_id: int, request_type_id: int, 
                      title: str, description: str) -> bool:
        """Create a new inquiry"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO inquiries (user_id, department_id, request_type_id, title, description)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, department_id, request_type_id, title, description))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error creating inquiry for user {user_id}: {e}")
            return False
    
    def get_inquiries(self, department_id: int = None, status: str = None) -> List[Dict[str, Any]]:
        """Get all inquiries with optional filtering"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            query = '''
                SELECT i.id, i.title, i.description, i.status, i.created_at, 
                       u.full_name, u.telegram_id, rt.name as request_type_name
                FROM inquiries i
                JOIN users u ON i.user_id = u.id
                JOIN request_types rt ON i.request_type_id = rt.id
            '''
            params = []
            
            conditions = []
            if department_id:
                conditions.append('i.department_id = ?')
                params.append(department_id)
            if status:
                conditions.append('i.status = ?')
                params.append(status)
            
            if conditions:
                query += ' WHERE ' + ' AND '.join(conditions)
            
            query += ' ORDER BY i.created_at DESC'
            
            cursor.execute(query, params)
            results = cursor.fetchall()
            conn.close()
            
            return [{
                'id': r[0], 'title': r[1], 'description': r[2], 'status': r[3], 
                'created_at': r[4], 'user_name': r[5], 'user_id': r[6], 'request_type': r[7]
            } for r in results]
        except Exception as e:
            logger.error(f"Error getting inquiries: {e}")
            return []
    
    def add_admin_user(self, telegram_id: int, full_name: str) -> bool:
        """Add an admin user"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO admin_users (telegram_id, full_name, is_active)
                VALUES (?, ?, 1)
            ''', (telegram_id, full_name))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error adding admin user {telegram_id}: {e}")
            return False
    
    def is_admin_user(self, telegram_id: int) -> bool:
        """Check if user is an admin"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT 1 FROM admin_users 
                WHERE telegram_id = ? AND is_active = 1
            ''', (telegram_id,))
            result = cursor.fetchone()
            conn.close()
            return result is not None
        except Exception as e:
            logger.error(f"Error checking admin status for {telegram_id}: {e}")
            return False
    
    def update_inquiry_status(self, inquiry_id: int, status: str) -> bool:
        """Update inquiry status"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE inquiries SET status = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (status, inquiry_id))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error updating inquiry {inquiry_id} status: {e}")
            return False
    
    def get_all_users_count(self) -> int:
        """Get total number of registered users"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM users')
            result = cursor.fetchone()
            conn.close()
            return result[0] if result else 0
        except Exception as e:
            logger.error(f"Error getting user count: {e}")
            return 0
    
    def get_inquiries_count(self) -> int:
        """Get total number of inquiries"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM inquiries')
            result = cursor.fetchone()
            conn.close()
            return result[0] if result else 0
        except Exception as e:
            logger.error(f"Error getting inquiries count: {e}")
            return 0
    
    def update_department_status(self, department_id: int, is_active: bool) -> bool:
        """Update department status (enable/disable)"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE departments SET is_active = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (is_active, department_id))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error updating department {department_id} status: {e}")
            return False
    
    def add_student_to_cache(self, student_id: str, passport_series: str, full_name: str = None,
                            email: str = None, phone: str = None, department: str = None, year: int = None) -> bool:
        """Add or update a student in the cache"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO student_cache 
                (student_id, passport_series, full_name, email, phone, department, year, is_active, last_updated)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1, CURRENT_TIMESTAMP)
            ''', (student_id, passport_series, full_name, email, phone, department, year))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error adding student {student_id} to cache: {e}")
            return False
    
    def clear_student_cache(self) -> bool:
        """Clear all student cache"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('DELETE FROM student_cache')
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"Error clearing student cache: {e}")
            return False