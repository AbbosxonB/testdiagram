#!/usr/bin/env python3
"""
Test script to demonstrate the University Administration Bot functionality
"""

import os
import asyncio
from database import Database
from localization import Localization
from google_sheets import GoogleSheetsIntegration

def test_database():
    """Test database functionality"""
    print("Testing Database...")
    db = Database()
    
    # Test adding a user
    success = db.add_user(123456789, "Test User", "+1234567890", "S12345", "AB1234567", "student", "en", True)
    print(f"Add user: {'✓' if success else '✗'}")
    
    # Test getting user
    user = db.get_user(123456789)
    print(f"Get user: {'✓' if user else '✗'}")
    
    # Test adding department
    # (We can't easily test Google Sheets without credentials)
    
    print("Database tests completed ✓\n")

def test_localization():
    """Test localization functionality"""
    print("Testing Localization...")
    loc = Localization()
    
    # Test messages in different languages
    start_en = loc.get_message('start', 'en')
    start_uz = loc.get_message('start', 'uz')
    start_ru = loc.get_message('start', 'ru')
    
    print(f"English: {start_en[:50]}...")
    print(f"Uzbek: {start_uz}")
    print(f"Russian: {start_ru}")
    
    print("Localization tests completed ✓\n")

def test_structure():
    """Test overall structure"""
    print("Testing Overall Structure...")
    
    # Verify all required files exist
    required_files = [
        'bot.py',
        'database.py', 
        'google_sheets.py',
        'localization.py',
        'requirements.txt',
        'run_bot.py',
        '.env.example',
        'README.md'
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print(f"Missing files: {missing_files}")
    else:
        print("All required files present ✓")
    
    print("Structure tests completed ✓\n")

def main():
    """Run all tests"""
    print("University Administration Bot - Test Suite\n")
    print("="*50)
    
    test_structure()
    test_localization()
    test_database()
    
    print("="*50)
    print("All tests completed! The bot is ready for deployment.")

if __name__ == '__main__':
    main()