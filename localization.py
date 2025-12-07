import json
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class Localization:
    def __init__(self):
        # Define all messages in multiple languages
        self.messages = {
            'start': {
                'en': "Welcome to University Administration Bot! 🎓\n\n"
                      "Are you a student of [UNIVERSITY_NAME]?",
                'uz': "[UNIVERSITY_NAME] talabasimisiz?",
                'ru': "Вы студент [UNIVERSITY_NAME]?"
            },
            'yes_button': {
                'en': "✅ Yes",
                'uz': "✅ Ha",
                'ru': "✅ Да"
            },
            'no_button': {
                'en': "❌ No",
                'uz': "❌ Yo'q",
                'ru': "❌ Нет"
            },
            'student_verification': {
                'en': "Please provide your Student ID:",
                'uz': "Iltimos, talaba ID'ingizni kiriting:",
                'ru': "Пожалуйста, укажите ваш ID студента:"
            },
            'passport_verification': {
                'en': "Please provide your passport series:",
                'uz': "Iltimos, pasport seriyangizni kiriting:",
                'ru': "Пожалуйста, укажите серию паспорта:"
            },
            'student_verification_success': {
                'en': "✅ Student verified successfully! Please provide your phone number:",
                'uz': "✅ Talaba muvaffaqiyatli tekshirildi! Iltimos, telefon raqamingizni kiriting:",
                'ru': "✅ Студент успешно проверен! Пожалуйста, укажите ваш номер телефона:"
            },
            'student_verification_failed': {
                'en': "❌ Student verification failed. Please check your details and try again.",
                'uz': "❌ Talabani tekshirishda xatolik. Ma'lumotlaringizni tekshiring va qaytadan urinib ko'ring.",
                'ru': "❌ Не удалось проверить студента. Проверьте данные и попробуйте снова."
            },
            'guest_registration': {
                'en': "Please provide your full name:",
                'uz': "Iltimos, to'liq ismingizni kiriting:",
                'ru': "Пожалуйста, укажите ваше полное имя:"
            },
            'phone_number_request': {
                'en': "Please provide your phone number:",
                'uz': "Iltimos, telefon raqamingizni kiriting:",
                'ru': "Пожалуйста, укажите ваш номер телефона:"
            },
            'registration_complete': {
                'en': "✅ Registration complete! Welcome to our university administration system.",
                'uz': "✅ Ro'yxatdan o'tish yakunlandi! Universitet boshqaruv tizimimizga xush kelibsiz.",
                'ru': "✅ Регистрация завершена! Добро пожаловать в систему управления университетом."
            },
            'main_menu': {
                'en': "What would you like to inquire about?",
                'uz': "Nimaga oid so'rov yubormoqchisiz?",
                'ru': "По какому вопросу вы хотите подать запрос?"
            },
            'departments_title': {
                'en': "Select a department:",
                'uz': "Bo'limni tanlang:",
                'ru': "Выберите отдел:"
            },
            'select_request_type': {
                'en': "Select a request type:",
                'uz': "So'rov turini tanlang:",
                'ru': "Выберите тип запроса:"
            },
            'inquiry_title': {
                'en': "Please enter the title of your inquiry:",
                'uz': "Iltimos, so'rovingizning sarlavhasini kiriting:",
                'ru': "Пожалуйста, введите заголовок вашего запроса:"
            },
            'inquiry_description': {
                'en': "Please describe your inquiry in detail:",
                'uz': "Iltimos, so'rovingizni batafsil tavsiflang:",
                'ru': "Пожалуйста, подробно опишите ваш запрос:"
            },
            'inquiry_submitted': {
                'en': "✅ Your inquiry has been submitted successfully! We will respond as soon as possible.",
                'uz': "✅ So'rovingiz muvaffaqiyatli yuborildi! Sizga tez orada javob beriladi.",
                'ru': "✅ Ваш запрос успешно отправлен! Мы ответим в ближайшее время."
            },
            'change_language': {
                'en': "🌐 Change Language",
                'uz': "🌐 Tilni o'zgartirish",
                'ru': "🌐 Изменить язык"
            },
            'language_changed': {
                'en': "✅ Language changed successfully!",
                'uz': "✅ Til muvaffaqiyatli o'zgartirildi!",
                'ru': "✅ Язык успешно изменен!"
            },
            'select_language': {
                'en': "Select your preferred language:",
                'uz': "Afzal ko'rgan tilingizni tanlang:",
                'ru': "Выберите предпочитаемый язык:"
            },
            'english': {
                'en': "🇬🇧 English",
                'uz': "🇬🇧 Inglizcha",
                'ru': "🇬🇧 Английский"
            },
            'russian': {
                'en': "🇷🇺 Russian",
                'uz': "🇷🇺 Ruscha",
                'ru': "🇷🇺 Русский"
            },
            'uzbek': {
                'en': "🇺🇿 Uzbek",
                'uz': "🇺🇿 O'zbekcha",
                'ru': "🇺🇿 Узбекский"
            },
            'back': {
                'en': "⬅️ Back",
                'uz': "⬅️ Orqaga",
                'ru': "⬅️ Назад"
            },
            'cancel': {
                'en': "❌ Cancel",
                'uz': "❌ Bekor qilish",
                'ru': "❌ Отмена"
            },
            'admin_panel': {
                'en': "Admin Panel",
                'uz': "Admin Paneli",
                'ru': "Панель администратора"
            },
            'admin_menu': {
                'en': "Admin Menu:",
                'uz': "Admin Menyusi:",
                'ru': "Меню администратора:"
            },
            'view_inquiries': {
                'en': "View All Inquiries",
                'uz': "Barcha So'rovlarni Ko'rish",
                'ru': "Просмотреть все запросы"
            },
            'manage_departments': {
                'en': "Manage Departments",
                'uz': "Bo'limlarni Boshqarish",
                'ru': "Управление отделами"
            },
            'update_students': {
                'en': "🔄 Update Student Data",
                'uz': "🔄 Talaba Ma'lumotlarini Yangilash",
                'ru': "🔄 Обновить данные студентов"
            },
            'statistics': {
                'en': "📊 Statistics",
                'uz': "📊 Statistika",
                'ru': "📊 Статистика"
            },
            'no_inquiries': {
                'en': "No inquiries found.",
                'uz': "Hech qanday so'rov topilmadi.",
                'ru': "Запросы не найдены."
            },
            'inquiry_details': {
                'en': "Inquiry #{id}\nTitle: {title}\nDescription: {description}\nStatus: {status}\nCreated: {created_at}\nUser: {user_name}",
                'uz': "So'rov #{id}\nSarlavha: {title}\nTavsif: {description}\nHolat: {status}\nYaratilgan: {created_at}\nFoydalanuvchi: {user_name}",
                'ru': "Запрос #{id}\nЗаголовок: {title}\nОписание: {description}\nСтатус: {status}\nСоздан: {created_at}\nПользователь: {user_name}"
            },
            'total_users': {
                'en': "Total Users: {count}",
                'uz': "Jami Foydalanuvchilar: {count}",
                'ru': "Всего пользователей: {count}"
            },
            'total_inquiries': {
                'en': "Total Inquiries: {count}",
                'uz': "Jami So'rovar: {count}",
                'ru': "Всего запросов: {count}"
            },
            'department_enabled': {
                'en': "Department enabled successfully!",
                'uz': "Bo'lim muvaffaqiyatli yoqildi!",
                'ru': "Отдел успешно включен!"
            },
            'department_disabled': {
                'en': "Department disabled successfully!",
                'uz': "Bo'lim muvaffaqiyatli o'chirildi!",
                'ru': "Отдел успешно выключен!"
            },
            'students_updated': {
                'en': "✅ Student data updated successfully! {count} records processed.",
                'uz': "✅ Talaba ma'lumotlari muvaffaqiyatli yangilandi! {count} ta yozuv qayta ishlandi.",
                'ru': "✅ Данные студентов успешно обновлены! {count} записей обработано."
            },
            'error_occurred': {
                'en': "An error occurred. Please try again later.",
                'uz': "Xatolik yuz berdi. Iltimos, keyinroq qaytadan urinib ko'ring.",
                'ru': "Произошла ошибка. Пожалуйста, повторите попытку позже."
            },
            'admin_access_denied': {
                'en': "❌ Access denied. You are not authorized as an admin.",
                'uz': "❌ Kirish rad etildi. Siz admin sifatida tasdiqlanmagansiz.",
                'ru': "❌ Доступ запрещен. Вы не авторизованы как администратор."
            },
            'main_menu_button': {
                'en': "🏠 Main Menu",
                'uz': "🏠 Asosiy Menyu",
                'ru': "🏠 Главное меню"
            }
        }
    
    def get_message(self, key: str, language: str = 'en') -> str:
        """
        Get localized message by key and language
        
        Args:
            key: Message key
            language: Language code ('en', 'uz', 'ru')
        
        Returns:
            Localized message string
        """
        if key in self.messages:
            if language in self.messages[key]:
                return self.messages[key][language]
            else:
                # Fallback to English if language not found
                return self.messages[key].get('en', f'Message key not found: {key}')
        else:
            logger.warning(f"Message key not found: {key}")
            return f'Message key not found: {key}'
    
    def get_all_languages(self) -> Dict[str, str]:
        """Get all available languages with their display names"""
        return {
            'en': self.get_message('english', 'en'),
            'uz': self.get_message('uzbek', 'uz'),
            'ru': self.get_message('russian', 'ru')
        }