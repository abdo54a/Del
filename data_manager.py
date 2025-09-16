import sqlite3
import os
from config import DATA_FILE

media_messages_to_delete = {}
auto_clean_settings = {}
kt_toet_go_dad = {}

def init_db():
    with sqlite3.connect(DATA_FILE) as conn:
        c = conn.cursor()
        # جدول تخزين رسائل الوسائط
        c.execute('''
            CREATE TABLE IF NOT EXISTS media_messages (
                chat_id INTEGER PRIMARY KEY,
                message_ids TEXT
            )
        ''')
        # جدول إعدادات التنظيف التلقائي
        c.execute('''
            CREATE TABLE IF NOT EXISTS auto_clean_settings (
                chat_id INTEGER PRIMARY KEY,
                enabled INTEGER,
                clean_limit INTEGER
            )
        ''')
        conn.commit()

def load_data():
    global media_messages_to_delete, auto_clean_settings

    media_messages_to_delete = {}
    auto_clean_settings = {}

    with sqlite3.connect(DATA_FILE) as conn:
        # تحميل رسائل الوسائط
        for row in conn.execute('SELECT chat_id, message_ids FROM media_messages'):
            chat_id = row[0]
            message_ids_str = row[1]
            message_ids = list(map(int, message_ids_str.split(','))) if message_ids_str else []
            media_messages_to_delete[chat_id] = message_ids

        # تحميل إعدادات التنظيف
        for row in conn.execute('SELECT chat_id, enabled, clean_limit FROM auto_clean_settings'):
            chat_id, enabled, clean_limit = row
            auto_clean_settings[chat_id] = {'enabled': bool(enabled), 'clean_limit': clean_limit}

def save_data():
    with sqlite3.connect(DATA_FILE) as conn:
        for chat_id, message_ids in media_messages_to_delete.items():
            message_ids_str = ','.join(map(str, message_ids))
            conn.execute('REPLACE INTO media_messages (chat_id, message_ids) VALUES (?, ?)', (chat_id, message_ids_str))

        for chat_id, settings in auto_clean_settings.items():
            enabled = int(settings.get('enabled', False))
            clean_limit = settings.get('clean_limit', 50)
            conn.execute('REPLACE INTO auto_clean_settings (chat_id, enabled, clean_limit) VALUES (?, ?, ?)',
                         (chat_id, enabled, clean_limit))

        conn.commit()

# تأكد من تهيئة القاعدة عند التشغيل
init_db()
load_data()