import sqlite3 
import os 
from datetime import datetime

def setup_database():
    conn = sqlite3.connect("my_profile.db") #เชื่อมต่อฐานข้อมูล (จะสร้างไฟล์ถ้ายังไม่มี)
    cursor = conn.cursor() 
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, student_id TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL, password TEXT NOT NULL,
            name TEXT, faculty TEXT, branch TEXT, role TEXT
        ) 
    ''') #สำหรับเก็บข้อมูลผู้ใช้โดยมี username เป็น Unique Key
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
            subject TEXT, exam_type TEXT, score INTEGER, total_score INTEGER, date_taken TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''') #history สำหรับเก็บประวัติการสอบของผู้ใช้ โดยมี user_id เป็น Foreign Key ที่เชื่อมกับตาราง users
    conn.commit() 
    conn.close() 

def register_user(student_id, username, password, name, faculty, branch, role):
    try:
        conn = sqlite3.connect("my_profile.db") 
        cursor = conn.cursor() 
        cursor.execute('INSERT INTO users (student_id, username, password, name, faculty, branch, role) VALUES (?, ?, ?, ?, ?, ?, ?)', 
                       (student_id, username, password, name, faculty, branch, role)) 
        conn.commit() 
        conn.close()
        return True, "สมัครสมาชิกสำเร็จ!"
    except sqlite3.IntegrityError: 
        return False, "ชื่อผู้ใช้นี้มีคนใช้ไปแล้ว"
    except Exception as e: #จับข้อผิดพลาดอื่นๆ 
        return False, f"เกิดข้อผิดพลาด: {e}"

def check_login(username, password):
    try:
        conn = sqlite3.connect("my_profile.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
        user = cursor.fetchone() #ดึงข้อมูล
        conn.close()
        if user: return True, user 
        else: return False, "Username หรือ Password ไม่ถูกต้อง"
    except Exception as e: 
        return False, f"เกิดข้อผิดพลาด: {e}"
#บันทึกผลการสอบของผู้ใช้ลงในตาราง history 
def save_quiz_result(user_id, subject, exam_type, score, total_score):
    try:
        conn = sqlite3.connect("my_profile.db")
        cursor = conn.cursor()
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # ? เป็นตัวแทนของค่าที่จะถูกส่งเข้าไปในคำสั่ง SQL เพื่อป้องกันการโจมตีแบบ SQL Injection
        cursor.execute('INSERT INTO history (user_id, subject, exam_type, score, total_score, date_taken) VALUES (?, ?, ?, ?, ?, ?)', 
                       (user_id, subject, exam_type, score, total_score, current_time))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        return False
#ดึงสถิติแบบรวบรัดของผู้ใช้
def get_quick_stats(user_id):
    conn = sqlite3.connect("my_profile.db")
    cursor = conn.cursor()
    cursor.execute("SELECT MAX(score), COUNT(*) FROM history WHERE user_id=? AND exam_type='Pre-test'", (user_id,))
    pre_max, pre_count = cursor.fetchone() #ดึงคะแนนสูงสุดและจำนวนครั้งที่สอบของ Pre-test สำหรับผู้ใช้คนนี้ (ถ้าไม่มีจะได้ None)
    cursor.execute("SELECT MAX(score), COUNT(*) FROM history WHERE user_id=? AND exam_type='Post-test'", (user_id,))
    post_max, post_count = cursor.fetchone() #ดึงคะแนนสูงสุดและจำนวนครั้งที่สอบของ Post-test สำหรับผู้ใช้คนนี้ (ถ้าไม่มีจะได้ None)
    conn.close()
    
    pre_max = pre_max if pre_max is not None else 0 
    post_max = post_max if post_max is not None else 0 
    return {"pre_max": pre_max, "pre_count": pre_count, "post_max": post_max, "post_count": post_count}

# ค้นหารายชื่อวิชาทั้งหมดของคนนี้เคยสอบ เพื่อนำไปทำ Dropdown เลือกดู Progress
def get_user_taken_subjects(user_id):
    conn = sqlite3.connect("my_profile.db")
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT subject FROM history WHERE user_id=?", (user_id,)) #ดึงรายชื่อวิชาที่ไม่ซ้ำกันทั้งหมดที่ผู้ใช้คนนี้เคยสอบมาแล้วจากตาราง history
    subjects = [row[0] for row in cursor.fetchall()] #สร้างลิสต์รายชื่อวิชาจากผลลัพธ์ที่ได้ (แต่ละ row จะเป็น tuple ที่มีค่าเดียวคือชื่อวิชาอยู่ที่ index 0)
    conn.close()
    return subjects

# ดึงสถิติแบบละเอียดของผู้ใช้สำหรับวิชาที่เลือก
def get_subject_stats(user_id, subject):
    conn = sqlite3.connect("my_profile.db")
    cursor = conn.cursor()
    #ดึงคะแนนสูงสุด จำนวนครั้งที่สอบ และคะแนนเต็มของ Pre-test สำหรับวิชาที่เลือก (ถ้าไม่มีจะได้ None)
    cursor.execute("SELECT MAX(score), COUNT(*), total_score FROM history WHERE user_id=? AND subject=? AND exam_type='Pre-test'", (user_id, subject)) 
    pre_row = cursor.fetchone()
    cursor.execute("SELECT MAX(score), COUNT(*), total_score FROM history WHERE user_id=? AND subject=? AND exam_type='Post-test'", (user_id, subject))
    post_row = cursor.fetchone()
    conn.close()
    
    pre_max = pre_row[0] if pre_row and pre_row[0] is not None else 0 #ถ้า pre_row มีข้อมูลและ pre_row[0] ไม่เป็น None (แปลว่ามีคะแนนสูงสุด) ให้ใช้ค่านั้น แต่ถ้าไม่มีข้อมูลหรือเป็น None ให้ตั้งค่าเป็น 0 แทน 
    pre_count = pre_row[1] if pre_row else 0
    pre_total = pre_row[2] if pre_row and pre_row[2] is not None else 10 # Defensive Programming ไม่เคยทำแบบทดสอบมาก่อนในกรณีที่มีการคำนวณหาเปอร์เซ็นต์
    
    post_max = post_row[0] if post_row and post_row[0] is not None else 0
    post_count = post_row[1] if post_row else 0
    post_total = post_row[2] if post_row and post_row[2] is not None else 10
    
    return {
        "pre_max": pre_max, "pre_count": pre_count, "pre_total": pre_total,
        "post_max": post_max, "post_count": post_count, "post_total": post_total
    }

def get_history(user_id, filter_type="All"):
    conn = sqlite3.connect("my_profile.db")
    cursor = conn.cursor()
    if filter_type == "All":
        #ดึงประวัติการสอบจากล่าสุดไปเก่าสุด (ORDER BY id DESC) 
        cursor.execute("SELECT id, date_taken, subject, exam_type, score, total_score FROM history WHERE user_id=? ORDER BY id DESC", (user_id,)) 
    else: #ตามประเภทการสอบ (Pre-test,Post-test)
        cursor.execute("SELECT id, date_taken, subject, exam_type, score, total_score FROM history WHERE user_id=? AND exam_type=? ORDER BY id DESC", (user_id, filter_type))
    rows = cursor.fetchall() 
    conn.close()
    return rows

def delete_history_records(record_ids):
    if not record_ids: return True
    try:
        conn = sqlite3.connect("my_profile.db")
        cursor = conn.cursor()
        #สร้าง placeholders สำหรับคำสั่ง SQL โดยใช้เครื่องหมาย ? จำนวนเท่ากับจำนวน record_ids ที่ต้องการลบ เพื่อป้องกัน SQL Injection
        placeholders = ",".join("?" * len(record_ids)) 
        cursor.execute(f"DELETE FROM history WHERE id IN ({placeholders})", tuple(record_ids))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        return False
#ฟังก์ชัน setup_exam_database() จะถูกเรียกใช้เพื่อสร้างฐานข้อมูล quiz_exam.db และตารางที่จำเป็นสำหรับเก็บข้อมูลคำถามและเมตาดาต้าเกี่ยวกับวิชาและเวลาที่ใช้ในการสอบ
def setup_exam_database():
    conn = sqlite3.connect("quiz_exam.db")
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS metadata (subject TEXT PRIMARY KEY, time_limit INTEGER)')
    cursor.execute('''CREATE TABLE IF NOT EXISTS questions (
        q_id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT, question_text TEXT,
        choice_a TEXT, choice_b TEXT, choice_c TEXT, choice_d TEXT, correct_ans TEXT)''')
    conn.commit()
    conn.close()
# ดึงรายชื่อวิชาทั้งหมดที่มีอยู่ใน quiz_exam.db ลือกวิชาที่ต้องการสอบได้จาก Dropdown 
def get_all_subjects():
    if not os.path.exists("quiz_exam.db"): setup_exam_database() 
    conn = sqlite3.connect("quiz_exam.db")
    cursor = conn.cursor()
    cursor.execute("SELECT subject FROM metadata") 
    subjects = [row[0] for row in cursor.fetchall()] #สร้างลิสต์รายชื่อวิชาจากผลลัพธ์ที่ได้ (แต่ละ row จะเป็น tuple ที่มีค่าเดียวคือชื่อวิชาอยู่ที่ index 0)
    conn.close()
    return subjects
# ดึงคำถามทั้งหมดของวิชาที่เลือกจากฐานข้อมูล quiz_exam.db
def get_questions_by_subject(subject):
    conn = sqlite3.connect("quiz_exam.db")
    cursor = conn.cursor()
    cursor.execute("SELECT question_text, choice_a, choice_b, choice_c, choice_d, correct_ans FROM questions WHERE subject = ?", (subject,))
    questions = cursor.fetchall()
    cursor.execute("SELECT time_limit FROM metadata WHERE subject = ?", (subject,)) 
    time_row = cursor.fetchone()
    time_limit = time_row[0] if time_row else 10 
    conn.close()
    return questions, time_limit
# เพื่อบันทึกชุดคำถามที่ผู้ใช้สร้างขึ้นเองลงในฐานข้อมูล quiz_exam.db โดยจะสร้างไฟล์ฐานข้อมูลใหม่สำหรับแต่ละวิชา (เช่น quiz_Mathematics.db) เพื่อเก็บข้อมูลคำถามและเมตาดาต้าที่เกี่ยวข้องกับวิชานั้นๆ
def save_custom_quiz(subject, time_limit, questions): 
    filename = f"quiz_{subject.replace(' ', '_')}.db" # สร้างชื่อไฟล์ฐานข้อมูลใหม่สำหรับวิชาที่ผู้ใช้สร้างขึ้นเอง โดยแทนที่ช่องว่างด้วยเครื่องหมาย _ เพื่อให้ชื่อไฟล์ถูกต้องตามมาตรฐาน
    conn = sqlite3.connect(filename)
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS metadata (subject TEXT PRIMARY KEY, time_limit INTEGER)')
    cursor.execute('''CREATE TABLE IF NOT EXISTS questions (
        q_id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT, question_text TEXT,
        choice_a TEXT, choice_b TEXT, choice_c TEXT, choice_d TEXT, correct_ans TEXT)''')
    cursor.execute("INSERT OR REPLACE INTO metadata VALUES (?, ?)", (subject, time_limit))
    for q in questions:#
        cursor.execute('INSERT INTO questions (subject, question_text, choice_a, choice_b, choice_c, choice_d, correct_ans) VALUES (?, ?, ?, ?, ?, ?, ?)', 
                       (subject, q['text'], q['a'], q['b'], q['c'], q['d'], q['ans']))
    conn.commit()
    conn.close()
    return filename
# Packing & Delivery
def import_quiz_file(filepath):
    try:
        src_conn = sqlite3.connect(filepath) #เชื่อมต่อฐานข้อมูลต้นทาง (ไฟล์ .db ที่ผู้ใช้เลือกนำเข้า)
        src_cursor = src_conn.cursor() # สร้าง cursor สำหรับการทำงานกับฐานข้อมูลต้นทาง
        src_cursor.execute("SELECT subject, time_limit FROM metadata")
        subj, time_lim = src_cursor.fetchone()
        src_cursor.execute("SELECT question_text, choice_a, choice_b, choice_c, choice_d, correct_ans FROM questions")
        q_list = src_cursor.fetchall()
        src_conn.close()
        
        dest_conn = sqlite3.connect("quiz_exam.db") #เชื่อมต่อฐานข้อมูลปลายทาง (quiz_exam.db) ที่ใช้เก็บคำถามและเมตาดาต้าเกี่ยวกับวิชา
        dest_cursor = dest_conn.cursor()
        dest_cursor.execute("INSERT OR REPLACE INTO metadata VALUES (?, ?)", (subj, time_lim)) 
        for q in q_list:
            dest_cursor.execute('INSERT INTO questions (subject, question_text, choice_a, choice_b, choice_c, choice_d, correct_ans) VALUES (?, ?, ?, ?, ?, ?, ?)', 
                                (subj, q[0], q[1], q[2], q[3], q[4], q[5]))
        dest_conn.commit()
        dest_conn.close()
        return True, subj
    except Exception as e: return False, str(e)

def export_student_result_db(user_info, subject, exam_type, score, total_score, filepath):# user_info = (id, student_id, username, password, name, faculty, branch, role)
    try:
        conn = sqlite3.connect(filepath)
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS result_summary (
            student_id TEXT, student_name TEXT, faculty TEXT, branch TEXT,
            subject TEXT, exam_type TEXT, score INTEGER, total_score INTEGER, date_taken TEXT)''')
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute('INSERT INTO result_summary VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)', 
                       (user_info[1], user_info[4], user_info[5], user_info[6], subject, exam_type, score, total_score, current_time))
        conn.commit()
        conn.close()
        return True
    except Exception as e: return False, str(e)

def import_student_results(filepath):
    try:
        conn = sqlite3.connect(filepath)
        cursor = conn.cursor()
        cursor.execute("SELECT student_id, student_name, branch, subject, exam_type, score, total_score FROM result_summary")
        rows = cursor.fetchall()
        conn.close()
        return True, rows
    except Exception as e: return False, str(e)

def delete_quiz_subject(subject):
    try:
        conn = sqlite3.connect("quiz_exam.db")
        cursor = conn.cursor()
        # สั่งลบข้อมูลวิชานี้จากทั้ง 2 ตาราง
        cursor.execute("DELETE FROM metadata WHERE subject = ?", (subject,))
        cursor.execute("DELETE FROM questions WHERE subject = ?", (subject,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        return False