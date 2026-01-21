import sqlite3
import os

DATABASE = 'face_system.db'
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            filepath TEXT NOT NULL,
            upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def insert_image(filename, filepath):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO images (filename, filepath) VALUES (?, ?)',
        (filename, filepath)
    )
    image_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return image_id

def get_image_by_id(image_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM images WHERE id = ?', (image_id,))
    result = cursor.fetchone()
    conn.close()
    return result

def get_image_ids_by_ids(id_list):
    if not id_list:
        return []
    conn = get_db_connection()
    cursor = conn.cursor()
    placeholders = ','.join('?' * len(id_list))
    cursor.execute(f'SELECT * FROM images WHERE id IN ({placeholders})', id_list)
    results = cursor.fetchall()
    conn.close()
    return results
