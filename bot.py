import os
import asyncio
import logging
from typing import Dict, Any, Optional
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from database import Database
from google_sheets import GoogleSheetsIntegration
from localization import Localization

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class UniversityBot:
    def __init__(self, token: str):
        self.token = token
        self.db = Database()
        self.localization = Localization()
        self.application = Application.builder().token(token).build()
        
        # State management for user conversations
        self.user_states: Dict[int, Dict[str, Any]] = {}
        
        # Google Sheets integration (will be initialized when needed)
        self.google_sheets = None
        
        self.setup_handlers()
    
    def setup_handlers(self):
        """Set up all bot handlers"""
        # Command handlers
        self.application.add_handler(CommandHandler('start', self.start_command))
        self.application.add_handler(CommandHandler('admin', self.admin_command))
        self.application.add_handler(CommandHandler('update', self.update_command))
        self.application.add_handler(CommandHandler('help', self.help_command))
        
        # Callback query handler (for inline keyboards)
        self.application.add_handler(CallbackQueryHandler(self.handle_callback_query))
        
        # Message handler (for text inputs)
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        user_id = update.effective_user.id
        user_name = update.effective_user.full_name
        
        # Add user to database if not exists
        existing_user = self.db.get_user(user_id)
        if not existing_user:
            self.db.add_user(user_id, user_name)
        
        # Reset user state
        self.user_states[user_id] = {'step': 'start', 'data': {}}
        
        # Get user's language
        user = self.db.get_user(user_id)
        language = user['language'] if user else 'en'
        
        # Send welcome message with yes/no buttons
        keyboard = [
            [
                InlineKeyboardButton(
                    self.localization.get_message('yes_button', language),
                    callback_data='student_verification'
                ),
                InlineKeyboardButton(
                    self.localization.get_message('no_button', language),
                    callback_data='guest_registration'
                )
            ],
            [
                InlineKeyboardButton(
                    self.localization.get_message('change_language', language),
                    callback_data='change_language'
                )
            ]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            self.localization.get_message('start', language).replace('[UNIVERSITY_NAME]', 'Your University'),
            reply_markup=reply_markup
        )
    
    async def admin_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /admin command"""
        user_id = update.effective_user.id
        user_name = update.effective_user.full_name
        
        # Check if user is admin
        if not self.db.is_admin_user(user_id):
            # Add user as potential admin (for demo purposes)
            # In production, you'd want to have a predefined list of admin IDs
            self.db.add_admin_user(user_id, user_name)
            if not self.db.is_admin_user(user_id):
                await update.message.reply_text(
                    self.localization.get_message('admin_access_denied', 'en')
                )
                return
        
        # Show admin panel
        language = 'en'  # Default to English for admin panel
        keyboard = [
            [InlineKeyboardButton(self.localization.get_message('view_inquiries', language), callback_data='admin_view_inquiries')],
            [InlineKeyboardButton(self.localization.get_message('manage_departments', language), callback_data='admin_manage_departments')],
            [InlineKeyboardButton(self.localization.get_message('update_students', language), callback_data='admin_update_students')],
            [InlineKeyboardButton(self.localization.get_message('statistics', language), callback_data='admin_statistics')],
            [InlineKeyboardButton(self.localization.get_message('back', language), callback_data='main_menu')]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            self.localization.get_message('admin_menu', language),
            reply_markup=reply_markup
        )
    
    async def update_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /update command to refresh student data from Google Sheets"""
        user_id = update.effective_user.id
        
        # Check if user is admin
        if not self.db.is_admin_user(user_id):
            await update.message.reply_text(
                self.localization.get_message('admin_access_denied', 'en')
            )
            return
        
        # Initialize Google Sheets if credentials exist
        if not self.google_sheets:
            credentials_file = os.getenv('GOOGLE_SHEETS_CREDENTIALS_FILE')
            spreadsheet_id = os.getenv('GOOGLE_SHEETS_SPREADSHEET_ID')
            
            if not credentials_file or not spreadsheet_id:
                await update.message.reply_text(
                    "Google Sheets credentials not configured. Please set GOOGLE_SHEETS_CREDENTIALS_FILE and GOOGLE_SHEETS_SPREADSHEET_ID environment variables."
                )
                return
            
            try:
                self.google_sheets = GoogleSheetsIntegration(credentials_file, spreadsheet_id)
            except Exception as e:
                await update.message.reply_text(f"Error initializing Google Sheets: {str(e)}")
                return
        
        try:
            # Clear existing student cache
            self.db.clear_student_cache()
            
            # Fetch students from Google Sheets
            students = self.google_sheets.fetch_students_from_sheet()
            
            # Add students to cache
            success_count = 0
            for student in students:
                if self.db.add_student_to_cache(
                    student['student_id'],
                    student['passport_series'],
                    student['full_name'],
                    student['email'],
                    student['phone'],
                    student['department'],
                    student['year']
                ):
                    success_count += 1
            
            await update.message.reply_text(
                self.localization.get_message('students_updated', 'en').format(count=success_count)
            )
        except Exception as e:
            logger.error(f"Error updating students: {e}")
            await update.message.reply_text(
                self.localization.get_message('error_occurred', 'en')
            )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        user_id = update.effective_user.id
        user = self.db.get_user(user_id)
        language = user['language'] if user else 'en'
        
        help_text = (
            "🎓 University Administration Bot Help\n\n"
            "This bot helps you interact with university departments.\n\n"
            "Commands:\n"
            "/start - Start the bot\n"
            "/admin - Access admin panel (admin users only)\n"
            "/update - Update student data from Google Sheets (admin only)\n"
            "/help - Show this help message\n\n"
            "You can switch languages anytime using the language button in the menu."
        )
        
        await update.message.reply_text(help_text)
    
    async def handle_callback_query(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle callback queries from inline keyboards"""
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        user = self.db.get_user(user_id)
        language = user['language'] if user else 'en'
        
        if query.data == 'student_verification':
            self.user_states[user_id] = {'step': 'student_id', 'data': {}}
            await query.edit_message_text(
                self.localization.get_message('student_verification', language)
            )
        
        elif query.data == 'guest_registration':
            self.user_states[user_id] = {'step': 'guest_name', 'data': {}}
            await query.edit_message_text(
                self.localization.get_message('guest_registration', language)
            )
        
        elif query.data == 'change_language':
            await self.show_language_selection(update, context)
        
        elif query.data.startswith('dept_'):
            # User selected a department
            dept_id = int(query.data.split('_')[1])
            self.user_states[user_id]['data']['department_id'] = dept_id
            self.user_states[user_id]['step'] = 'select_request_type'
            
            # Get request types for this department
            request_types = self.db.get_request_types_by_department(dept_id)
            
            if request_types:
                keyboard = []
                for req_type in request_types:
                    keyboard.append([
                        InlineKeyboardButton(
                            req_type['name'],
                            callback_data=f'request_type_{req_type["id"]}'
                        )
                    ])
                
                keyboard.append([
                    InlineKeyboardButton(
                        self.localization.get_message('back', language),
                        callback_data='main_menu'
                    )
                ])
                
                reply_markup = InlineKeyboardMarkup(keyboard)
                await query.edit_message_text(
                    self.localization.get_message('select_request_type', language),
                    reply_markup=reply_markup
                )
            else:
                await query.edit_message_text(
                    "No request types available for this department.",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton(
                            self.localization.get_message('back', language),
                            callback_data='main_menu'
                        )
                    ]])
                )
        
        elif query.data.startswith('request_type_'):
            # User selected a request type
            request_type_id = int(query.data.split('_')[2])
            self.user_states[user_id]['data']['request_type_id'] = request_type_id
            self.user_states[user_id]['step'] = 'inquiry_title'
            
            await query.edit_message_text(
                self.localization.get_message('inquiry_title', language)
            )
        
        elif query.data == 'main_menu':
            await self.show_main_menu(update, context)
        
        elif query.data == 'admin_panel':
            await self.show_admin_panel(update, context)
        
        elif query.data == 'admin_view_inquiries':
            await self.show_admin_inquiries(update, context)
        
        elif query.data == 'admin_manage_departments':
            await self.show_manage_departments(update, context)
        
        elif query.data == 'admin_update_students':
            await self.update_command(update, context)
        
        elif query.data == 'admin_statistics':
            await self.show_admin_statistics(update, context)
        
        elif query.data.startswith('lang_'):
            # User selected a language
            selected_lang = query.data.split('_')[1]
            self.db.update_user_language(user_id, selected_lang)
            
            # Update user state to reflect new language
            current_state = self.user_states.get(user_id, {})
            if current_state:
                current_state['language'] = selected_lang
                self.user_states[user_id] = current_state
            
            await query.edit_message_text(
                self.localization.get_message('language_changed', selected_lang)
            )
            
            # Show main menu in new language
            await self.show_main_menu(update, context)
    
    async def show_language_selection(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show language selection menu"""
        query = update.callback_query
        user_id = query.from_user.id
        user = self.db.get_user(user_id)
        current_language = user['language'] if user else 'en'
        
        keyboard = [
            [InlineKeyboardButton(self.localization.get_message('english', 'en'), callback_data='lang_en')],
            [InlineKeyboardButton(self.localization.get_message('russian', 'ru'), callback_data='lang_ru')],
            [InlineKeyboardButton(self.localization.get_message('uzbek', 'uz'), callback_data='lang_uz')],
            [InlineKeyboardButton(self.localization.get_message('back', current_language), callback_data='main_menu')]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            self.localization.get_message('select_language', current_language),
            reply_markup=reply_markup
        )
    
    async def show_main_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show main menu with departments"""
        query = update.callback_query
        user_id = query.from_user.id
        user = self.db.get_user(user_id)
        language = user['language'] if user else 'en'
        
        # Get all active departments
        departments = self.db.get_departments()
        
        if departments:
            keyboard = []
            for dept in departments:
                keyboard.append([
                    InlineKeyboardButton(
                        dept['name'],
                        callback_data=f'dept_{dept["id"]}'
                    )
                ])
            
            keyboard.append([
                InlineKeyboardButton(
                    self.localization.get_message('change_language', language),
                    callback_data='change_language'
                )
            ])
        else:
            keyboard = [[
                InlineKeyboardButton(
                    self.localization.get_message('change_language', language),
                    callback_data='change_language'
                )
            ]]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            self.localization.get_message('main_menu', language),
            reply_markup=reply_markup
        )
    
    async def show_admin_panel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show admin panel"""
        query = update.callback_query
        user_id = query.from_user.id
        user = self.db.get_user(user_id)
        language = user['language'] if user else 'en'
        
        keyboard = [
            [InlineKeyboardButton(self.localization.get_message('view_inquiries', language), callback_data='admin_view_inquiries')],
            [InlineKeyboardButton(self.localization.get_message('manage_departments', language), callback_data='admin_manage_departments')],
            [InlineKeyboardButton(self.localization.get_message('update_students', language), callback_data='admin_update_students')],
            [InlineKeyboardButton(self.localization.get_message('statistics', language), callback_data='admin_statistics')],
            [InlineKeyboardButton(self.localization.get_message('back', language), callback_data='main_menu')]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            self.localization.get_message('admin_menu', language),
            reply_markup=reply_markup
        )
    
    async def show_admin_inquiries(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show all inquiries to admin"""
        query = update.callback_query
        user_id = query.from_user.id
        user = self.db.get_user(user_id)
        language = user['language'] if user else 'en'
        
        inquiries = self.db.get_inquiries()
        
        if inquiries:
            response = "📋 All Inquiries:\n\n"
            for inquiry in inquiries[:10]:  # Show first 10 inquiries
                response += self.localization.get_message('inquiry_details', language).format(
                    id=inquiry['id'],
                    title=inquiry['title'],
                    description=inquiry['description'][:50] + "..." if len(inquiry['description']) > 50 else inquiry['description'],
                    status=inquiry['status'],
                    created_at=inquiry['created_at'],
                    user_name=inquiry['user_name']
                ) + "\n\n"
        else:
            response = self.localization.get_message('no_inquiries', language)
        
        keyboard = [
            [InlineKeyboardButton(self.localization.get_message('back', language), callback_data='admin_panel')]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(response, reply_markup=reply_markup)
    
    async def show_manage_departments(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show department management interface"""
        query = update.callback_query
        user_id = query.from_user.id
        user = self.db.get_user(user_id)
        language = user['language'] if user else 'en'
        
        departments = self.db.get_departments()
        
        if departments:
            keyboard = []
            for dept in departments:
                status_text = "🟢 Active" if dept['is_active'] else "🔴 Inactive"
                status_callback = f"dept_disable_{dept['id']}" if dept['is_active'] else f"dept_enable_{dept['id']}"
                
                keyboard.append([
                    InlineKeyboardButton(f"{dept['name']} - {status_text}", callback_data=status_callback)
                ])
            
            keyboard.append([
                InlineKeyboardButton(self.localization.get_message('back', language), callback_data='admin_panel')
            ])
        else:
            keyboard = [[
                InlineKeyboardButton(self.localization.get_message('back', language), callback_data='admin_panel')
            ]]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text("Manage Departments:", reply_markup=reply_markup)
    
    async def toggle_department_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE, dept_id: int, new_status: bool):
        """Toggle department status"""
        query = update.callback_query
        success = self.db.update_department_status(dept_id, new_status)
        
        if success:
            status_msg = self.localization.get_message('department_enabled', 'en') if new_status else self.localization.get_message('department_disabled', 'en')
            await query.answer(status_msg)
            # Refresh the department management view
            await self.show_manage_departments(update, context)
        else:
            await query.answer("Error updating department status")
    
    async def show_admin_statistics(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show admin statistics"""
        query = update.callback_query
        user_id = query.from_user.id
        user = self.db.get_user(user_id)
        language = user['language'] if user else 'en'
        
        total_users = self.db.get_all_users_count()
        total_inquiries = self.db.get_inquiries_count()
        
        stats_text = (
            f"📊 Statistics:\n\n"
            f"{self.localization.get_message('total_users', language).format(count=total_users)}\n"
            f"{self.localization.get_message('total_inquiries', language).format(count=total_inquiries)}"
        )
        
        keyboard = [
            [InlineKeyboardButton(self.localization.get_message('back', language), callback_data='admin_panel')]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(stats_text, reply_markup=reply_markup)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle text messages"""
        user_id = update.effective_user.id
        message_text = update.message.text
        user = self.db.get_user(user_id)
        language = user['language'] if user else 'en'
        
        # Get current state for this user
        current_state = self.user_states.get(user_id, {})
        step = current_state.get('step', 'start')
        
        if step == 'student_id':
            # User provided student ID
            self.user_states[user_id]['data']['student_id'] = message_text
            self.user_states[user_id]['step'] = 'student_passport'
            
            await update.message.reply_text(
                self.localization.get_message('passport_verification', language)
            )
        
        elif step == 'student_passport':
            # User provided passport series, verify student
            student_id = self.user_states[user_id]['data']['student_id']
            passport_series = message_text
            
            # Verify against cached student data
            student_info = self.db.verify_student(student_id, passport_series)
            
            if student_info:
                # Student verified successfully
                self.user_states[user_id]['data']['passport_series'] = passport_series
                self.user_states[user_id]['step'] = 'student_phone'
                
                await update.message.reply_text(
                    self.localization.get_message('student_verification_success', language)
                )
            else:
                # Student verification failed
                self.user_states[user_id]['step'] = 'start'  # Reset to start
                await update.message.reply_text(
                    self.localization.get_message('student_verification_failed', language)
                )
        
        elif step == 'student_phone':
            # User provided phone number after student verification
            phone_number = message_text
            student_id = self.user_states[user_id]['data']['student_id']
            passport_series = self.user_states[user_id]['data']['passport_series']
            
            # Update user in database
            self.db.add_user(
                user_id,
                update.effective_user.full_name,
                phone_number,
                student_id,
                passport_series,
                'student',
                language,
                True  # is_verified
            )
            
            # Reset state
            self.user_states[user_id] = {'step': 'main_menu', 'data': {}}
            
            await update.message.reply_text(
                self.localization.get_message('registration_complete', language)
            )
            
            # Show main menu
            await self.show_main_menu_for_user(update, context)
        
        elif step == 'guest_name':
            # User provided full name as guest
            full_name = message_text
            self.user_states[user_id]['data']['full_name'] = full_name
            self.user_states[user_id]['step'] = 'guest_phone'
            
            await update.message.reply_text(
                self.localization.get_message('phone_number_request', language)
            )
        
        elif step == 'guest_phone':
            # User provided phone number as guest
            phone_number = message_text
            full_name = self.user_states[user_id]['data']['full_name']
            
            # Update user in database
            self.db.add_user(
                user_id,
                full_name,
                phone_number,
                user_type='guest',
                language=language
            )
            
            # Reset state
            self.user_states[user_id] = {'step': 'main_menu', 'data': {}}
            
            await update.message.reply_text(
                self.localization.get_message('registration_complete', language)
            )
            
            # Show main menu
            await self.show_main_menu_for_user(update, context)
        
        elif step == 'inquiry_title':
            # User provided inquiry title
            self.user_states[user_id]['data']['title'] = message_text
            self.user_states[user_id]['step'] = 'inquiry_description'
            
            await update.message.reply_text(
                self.localization.get_message('inquiry_description', language)
            )
        
        elif step == 'inquiry_description':
            # User provided inquiry description, create the inquiry
            description = message_text
            title = self.user_states[user_id]['data']['title']
            department_id = self.user_states[user_id]['data']['department_id']
            request_type_id = self.user_states[user_id]['data']['request_type_id']
            
            # Get user ID from database
            user_info = self.db.get_user(user_id)
            if user_info:
                success = self.db.create_inquiry(
                    user_info['id'],
                    department_id,
                    request_type_id,
                    title,
                    description
                )
                
                if success:
                    await update.message.reply_text(
                        self.localization.get_message('inquiry_submitted', language)
                    )
                else:
                    await update.message.reply_text(
                        self.localization.get_message('error_occurred', language)
                    )
            else:
                await update.message.reply_text(
                    self.localization.get_message('error_occurred', language)
                )
            
            # Reset state and show main menu
            self.user_states[user_id] = {'step': 'main_menu', 'data': {}}
            await self.show_main_menu_for_user(update, context)
    
    async def show_main_menu_for_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show main menu to user (helper function)"""
        user_id = update.effective_user.id
        user = self.db.get_user(user_id)
        language = user['language'] if user else 'en'
        
        # Get all active departments
        departments = self.db.get_departments()
        
        if departments:
            keyboard = []
            for dept in departments:
                keyboard.append([
                    InlineKeyboardButton(
                        dept['name'],
                        callback_data=f'dept_{dept["id"]}'
                    )
                ])
            
            keyboard.append([
                InlineKeyboardButton(
                    self.localization.get_message('change_language', language),
                    callback_data='change_language'
                )
            ])
        else:
            keyboard = [[
                InlineKeyboardButton(
                    self.localization.get_message('change_language', language),
                    callback_data='change_language'
                )
            ]]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            self.localization.get_message('main_menu', language),
            reply_markup=reply_markup
        )
    
    def run(self):
        """Start the bot"""
        logger.info("Starting bot...")
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    # Get bot token from environment variable
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not bot_token:
        logger.error("TELEGRAM_BOT_TOKEN environment variable not set")
        exit(1)
    
    bot = UniversityBot(bot_token)
    bot.run()