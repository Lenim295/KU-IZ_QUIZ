import customtkinter as ctk 
import tkinter.messagebox as messagebox 
from tkinter import filedialog
import hashlib
import random
import csv
import os
import database_manager as db

BG_PRIMARY = "#1E1E1E"
BG_SURFACE = "#3A3A3A"
ACCENT = "#D85A30"
ACCENT_SOFT = "#F0997B"
TEXT_PRIMARY = "#F5F5F0"
TEXT_SECONDARY = "#888888"
BORDER_COLOR = "#2E2E2E"

class App(ctk.CTk): # Main Application Class
    def __init__(self): # แม่แบบของหน้าต่างแอป (Constructor) เรียกใช้ครั้งเดียวตอนเริ่มโปรแกรม
        super().__init__() # ยืมโครงหน้าต่างพื้นฐานสำเร็จรูปมารองรับ
        db.setup_database()
        db.setup_exam_database()
        # self. ตัวแปรประจำตัวของแอปนี้ เพื่อเก็บข้อมูลผู้ใช้ที่ล็อกอินสำเร็จและสามารถแชร์ไปใช้ในฟังก์ชันอื่นๆ ได้
        self.current_user = None 
        self.quiz_questions = []
        self.user_answers = {}
        self.current_q_index = 0
        self.time_left = 0
        self.selected_subject = ""
        self.selected_exam_type = "Pre-test"
        self.teacher_questions_preview = []
        self.imported_class_results = []

        self.title("KU-?Z UNIVERSAL QUIZ")
        self.geometry("950x700")
        self.configure(fg_color=BG_PRIMARY)
        self.show_login_page()
    # ลบ widget ทั้งหมดในหน้าจอปัจจุบัน เพื่อโหลดหน้าจอใหม่
    def clear_screen(self): 
        for widget in self.winfo_children(): widget.destroy()

    # ================= LOGIN / REGISTER =================
    def show_login_page(self): # widget ของหน้าล็อกอิน
        self.clear_screen()
        self.geometry("450x600")
        ctk.CTkLabel(self, text="KU-?Z", font=("Arial", 40, "bold"), text_color=ACCENT).pack(pady=(50, 5))
        ctk.CTkLabel(self, text="UNIVERSAL ONSITE QUIZ SYSTEM", font=("Arial", 11), text_color=TEXT_SECONDARY).pack(pady=(0, 30))
        # สร้างกรอบฟอร์มสำหรับใส่ Username และ Password
        form_frame = ctk.CTkFrame(self, fg_color=BG_SURFACE, corner_radius=15, border_width=1, border_color=BORDER_COLOR) 
        form_frame.pack(pady=10, padx=40, fill="both")
        # สร้างช่องกรอก Username และ Password
        self.username_entry = ctk.CTkEntry(form_frame, placeholder_text="Username", height=45, fg_color=BG_PRIMARY)
        self.username_entry.pack(pady=(30, 10), padx=20, fill="x")
        self.password_entry = ctk.CTkEntry(form_frame, placeholder_text="Password", show="*", height=45, fg_color=BG_PRIMARY)
        self.password_entry.pack(pady=10, padx=20, fill="x")

        ctk.CTkButton(form_frame, text="LOGIN", font=("Arial", 16, "bold"), fg_color=ACCENT, hover_color=ACCENT_SOFT, height=45, command=self.login_logic).pack(pady=(30, 30), padx=20, fill="x")
        ctk.CTkButton(self, text="Don't have an account? Register here", fg_color="transparent", text_color=ACCENT_SOFT, hover=False, command=self.show_register_page).pack(pady=10)
    # ฟังก์ชันตรวจสอบ Username และ Password กับฐานข้อมูล
    def show_register_page(self): # widget ของหน้าสมัครสมาชิก
        self.clear_screen()
        ctk.CTkLabel(self, text="REGISTER ACCOUNT", font=("Arial", 26, "bold"), text_color=ACCENT).pack(pady=(30, 15))

        form_frame = ctk.CTkScrollableFrame(self, fg_color=BG_SURFACE, corner_radius=15, height=380)
        form_frame.pack(pady=10, padx=40, fill="both")

        self.reg_student_id = ctk.CTkEntry(form_frame, placeholder_text="Student ID", height=40, fg_color=BG_PRIMARY)
        self.reg_student_id.pack(pady=5, padx=20, fill="x")
        self.reg_user = ctk.CTkEntry(form_frame, placeholder_text="Username", height=40, fg_color=BG_PRIMARY)
        self.reg_user.pack(pady=5, padx=20, fill="x")
        self.reg_pass = ctk.CTkEntry(form_frame, placeholder_text="Password", show="*", height=40, fg_color=BG_PRIMARY)
        self.reg_pass.pack(pady=5, padx=20, fill="x")
        self.reg_name = ctk.CTkEntry(form_frame, placeholder_text="Full Name", height=40, fg_color=BG_PRIMARY)
        self.reg_name.pack(pady=5, padx=20, fill="x")
        self.reg_faculty = ctk.CTkEntry(form_frame, placeholder_text="Faculty", height=40, fg_color=BG_PRIMARY)
        self.reg_faculty.pack(pady=5, padx=20, fill="x")
        self.reg_branch = ctk.CTkEntry(form_frame, placeholder_text="Branch", height=40, fg_color=BG_PRIMARY)
        self.reg_branch.pack(pady=5, padx=20, fill="x")

        self.reg_role = ctk.CTkOptionMenu(form_frame, values=["Student", "Teacher"], fg_color=BG_PRIMARY, button_color=ACCENT)
        self.reg_role.pack(pady=10, padx=20, fill="x")

        ctk.CTkButton(self, text="CREATE ACCOUNT", font=("Arial", 16, "bold"), fg_color=ACCENT, height=45, command=self.register_logic).pack(pady=(20, 0), padx=60, fill="x")
        ctk.CTkButton(self, text="Back to Login", fg_color="transparent", text_color=TEXT_SECONDARY, command=self.show_login_page).pack()

    # ================= MAIN WORKSPACE =================
    def show_main_app(self): # แสดงหน้าหลักหลังจากล็อกอินสำเร็จ แสดง role logout 3 tap # widget ของหน้าหลัก
        self.clear_screen()
        self.geometry("950x800") 

        header = ctk.CTkFrame(self, fg_color=BG_SURFACE, height=60, corner_radius=0)
        header.pack(fill="x", side="top")
        info_str = f"Welcome, {self.current_user[4]} [{self.current_user[1]}] — Role: {self.current_user[7]}"
        ctk.CTkLabel(header, text=info_str, font=("Arial", 14, "bold"), text_color=ACCENT_SOFT).pack(side="left", padx=20)
        ctk.CTkButton(header, text="LOGOUT", width=80, fg_color="transparent", command=self.show_login_page).pack(side="right", padx=20)

        self.tabview = ctk.CTkTabview(self, fg_color=BG_PRIMARY, segmented_button_fg_color=BG_SURFACE, segmented_button_selected_color=ACCENT)
        self.tabview.pack(pady=10, padx=15, fill="both", expand=True)

        self.tab_dash = self.tabview.add("📊 Dashboard & Reports")
        self.tab_take = self.tabview.add("📝 Take Quiz (Student)")
        self.tab_build = self.tabview.add("🛠️ Quiz Builder (Teacher)")

        self.render_dashboard()
        self.render_student_tab()
        self.render_teacher_tab()

    # ---------------- TAB 1: DASHBOARD (ปรับปรุงใหม่ แยกรายวิชาแบบเรียลไทม์) ----------------
    def render_dashboard(self): # widget ของหน้าสรุปสถิติและประวัติการสอบ
        for w in self.tab_dash.winfo_children(): w.destroy() 
        
        # 1. แถบเลือกวิชาเพื่อดูสถิติเจาะลึก
        selector_frame = ctk.CTkFrame(self.tab_dash, fg_color="transparent")
        selector_frame.pack(fill="x", pady=(10, 5), padx=10)
        
        ctk.CTkLabel(selector_frame, text="📊 เลือกวิชาเพื่อดูสถิติวิเคราะห์:", font=("Arial", 13, "bold"), text_color=ACCENT_SOFT).pack(side="left", padx=5)
        
        subjects = db.get_all_subjects() # ดึงรายชื่อวิชาทั้งหมดจากฐานข้อมูล
        if not subjects: subjects = ["No Exam Loaded"]
            
        self.dash_sub_menu = ctk.CTkOptionMenu(selector_frame, values=subjects, command=self.update_dashboard_stats, fg_color=BG_PRIMARY, button_color=ACCENT, width=200)
        self.dash_sub_menu.pack(side="left", padx=10)
        
        # 2. กรอบแสดงกล่องสถิติคะแนนสูงสุดตัวใหม่
        stats_frame = ctk.CTkFrame(self.tab_dash, fg_color="transparent")
        stats_frame.pack(fill="x", pady=5, padx=10)
        
        # กล่อง Pre-test
        self.box_pre = ctk.CTkFrame(stats_frame, fg_color=BG_SURFACE, width=240, height=85, corner_radius=10)
        self.box_pre.grid(row=0, column=0, padx=10, sticky="nsew")
        self.box_pre.grid_propagate(False)
        ctk.CTkLabel(self.box_pre, text="📝 Pre-test สูงสุด", font=("Arial", 13, "bold"), text_color=ACCENT_SOFT).pack(pady=(8, 2))
        self.pre_box_lbl = ctk.CTkLabel(self.box_pre, text="-", font=("Arial", 13), text_color=TEXT_PRIMARY)
        self.pre_box_lbl.pack()
        
        # กล่อง Post-test
        self.box_post = ctk.CTkFrame(stats_frame, fg_color=BG_SURFACE, width=240, height=85, corner_radius=10)
        self.box_post.grid(row=0, column=1, padx=10, sticky="nsew")
        self.box_post.grid_propagate(False)
        ctk.CTkLabel(self.box_post, text="🏆 Post-test สูงสุด", font=("Arial", 13, "bold"), text_color=ACCENT_SOFT).pack(pady=(8, 2))
        self.post_box_lbl = ctk.CTkLabel(self.box_post, text="-", font=("Arial", 13), text_color=TEXT_PRIMARY)
        self.post_box_lbl.pack()
        
        # กล่องวิเคราะห์พัฒนาการ (Progress Tracking รวมไว้ที่นี่เลย)
        self.box_analysis = ctk.CTkFrame(stats_frame, fg_color=BG_SURFACE, width=280, height=85, corner_radius=10)
        self.box_analysis.grid(row=0, column=2, padx=10, sticky="nsew")
        self.box_analysis.grid_propagate(False)
        ctk.CTkLabel(self.box_analysis, text="📈 วิเคราะห์พัฒนาการของวิชา นี้", font=("Arial", 13, "bold"), text_color=ACCENT_SOFT).pack(pady=(8, 2))
        self.progress_status_lbl = ctk.CTkLabel(self.box_analysis, text="-", font=("Arial", 12, "bold"))
        self.progress_status_lbl.pack(pady=5)
        
        # สั่งโหลดข้อมูลวิชาแรกแสดงผลขึ้นจอทันที 
        self.update_dashboard_stats(subjects[0]) 

        # 3. ส่วนของตารางประวัติทั้งหมด (คงเดิม)
        filter_frame = ctk.CTkFrame(self.tab_dash, fg_color="transparent")
        filter_frame.pack(fill="x", padx=10, pady=(15, 5))
        ctk.CTkLabel(filter_frame, text="Filter History Table:", font=("Arial", 13, "bold")).pack(side="left", padx=5)
        self.dash_filter_var = ctk.StringVar(value="All")
        for f_type in ["All", "Pre-test", "Post-test"]:
            ctk.CTkRadioButton(filter_frame, text=f_type, value=f_type, variable=self.dash_filter_var, command=self.reload_history_table, fg_color=ACCENT).pack(side="left", padx=15)

        self.history_scroll = ctk.CTkScrollableFrame(self.tab_dash, fg_color=BG_SURFACE, height=220, corner_radius=10)
        self.history_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        self.reload_history_table()

        action_frame = ctk.CTkFrame(self.tab_dash, fg_color="transparent")
        action_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkButton(action_frame, text="🗑️ ลบรายการที่เลือก", fg_color="#D32F2F", hover_color="#B71C1C", command=self.delete_selected_history).pack(side="left", padx=10)
        ctk.CTkButton(action_frame, text="📤 Send Result to Teacher (.db)", fg_color="#2E7D32", hover_color="#1B5E20",command=self.export_student_db_result).pack(side="right", padx=10)
        ctk.CTkButton(action_frame, text="📁 Export Report (.txt)", fg_color=ACCENT, hover_color="#C8451A", command=self.export_text_report).pack(side="right", padx=10)

    # ฟังก์ชันตัวเก่งสำหรับคำนวณและอัปเดตสถิติตาม Dropdown รายวิชา
    def update_dashboard_stats(self, selected_sub): # logic
        if selected_sub == "No Exam Loaded":
            self.pre_box_lbl.configure(text="ไม่มีข้อมูล")
            self.post_box_lbl.configure(text="ไม่มีข้อมูล")
            self.progress_status_lbl.configure(text="➖ ยังไม่มีประวัติการสอบ", text_color=TEXT_SECONDARY)
            return
            
        sub_stats = db.get_subject_stats(self.current_user[0], selected_sub)
        
        # อัปเดตกล่อง Pre-test และ Post-test ด้วยข้อมูลวิชานั้นๆ
        self.pre_box_lbl.configure(text=f"Max: {sub_stats['pre_max']} / {sub_stats['pre_total']} คะแนน\n({sub_stats['pre_count']} ครั้ง)")
        self.post_box_lbl.configure(text=f"Max: {sub_stats['post_max']} / {sub_stats['post_total']} คะแนน\n({sub_stats['post_count']} ครั้ง)")
        
        # 🌟 ดึงค่าคะแนน และ จำนวนครั้งที่สอบ มาเตรียมไว้
        p_max, po_max = sub_stats['pre_max'], sub_stats['post_max']
        p_count, po_count = sub_stats['pre_count'], sub_stats['post_count'] 
        
        # 🌟 แก้ไข Logic การแสดงผลให้รัดกุมขึ้น
        if p_count == 0 and po_count == 0:
            # ยังไม่เคยสอบอะไรเลย
            msg, color = "➖ ยังไม่มีประวัติการสอบวิชานี้", TEXT_SECONDARY
            
        elif p_count == 0 or po_count == 0:
            # สอบแค่อย่างใดอย่างหนึ่ง (ขาดคู่เปรียบเทียบ)
            msg, color = "➖ สอบเพียงประเภทเดียว (รอผลเปรียบเทียบ)", TEXT_PRIMARY
            
        else:
            # สอบครบทั้ง 2 แบบแล้ว (p_count > 0 และ po_count > 0) ค่อยคำนวณ!
            imp = round(((po_max - p_max) / p_max) * 100, 1) if p_max > 0 else (100.0 if po_max > 0 else 0.0)
            
            if imp > 0:
                msg, color = f"🎉 พัฒนาการดีขึ้น +{imp}%", "#2E7D32"
            elif imp < 0:
                msg, color = f"📉 คะแนนลดลง {imp}%", "#D32F2F"
            else:
                msg, color = "➖ คะแนนคงที่", TEXT_PRIMARY
                
        # อัปเดตข้อความลงหน้าจอ
        self.progress_status_lbl.configure(text=msg, text_color=color)
            
    # ฟังก์ชันโหลดตารางประวัติการสอบใหม่ตาม Filter ที่เลือก
    def reload_history_table(self): 
        for w in self.history_scroll.winfo_children(): w.destroy()
        headers = ["เลือก", "Date / Time", "Subject Title", "Type", "Score Gained"]
        header_frame = ctk.CTkFrame(self.history_scroll, fg_color=BG_PRIMARY, height=35)
        header_frame.pack(fill="x", pady=2)
        ctk.CTkLabel(header_frame, text="เลือก", font=("Arial", 13, "bold"), text_color=ACCENT_SOFT, width=50).grid(row=0, column=0, padx=10, sticky="w")
        for i, h in enumerate(headers[1:]):
            ctk.CTkLabel(header_frame, text=h, font=("Arial", 13, "bold"), text_color=ACCENT_SOFT, width=170).grid(row=0, column=i+1, padx=10, sticky="w")

        rows = db.get_history(self.current_user[0], self.dash_filter_var.get())
        self.history_checkboxes = []
        if not rows: return ctk.CTkLabel(self.history_scroll, text="No examination record found.", text_color=TEXT_SECONDARY).pack(pady=30)
        # สร้างแถวประวัติการสอบแต่ละรายการ
        for row in rows:
            row_frame = ctk.CTkFrame(self.history_scroll, fg_color=BG_SURFACE, height=35)
            row_frame.pack(fill="x", pady=2)
            chk_var = ctk.BooleanVar(value=False)
            chk = ctk.CTkCheckBox(row_frame, text="", variable=chk_var, width=30, fg_color=ACCENT)
            chk.grid(row=0, column=0, padx=10, pady=5)
            self.history_checkboxes.append((chk_var, row))
            
            display_vals = [str(row[1]), str(row[2]), str(row[3]), f"{row[4]} / {row[5]}"]
            for i, val in enumerate(display_vals):
                ctk.CTkLabel(row_frame, text=val, text_color=TEXT_PRIMARY, width=170, anchor="w").grid(row=0, column=i+1, padx=10, pady=5)
    # ฟังก์ชันดึงรายการประวัติที่ถูกติ๊กเลือก
    def get_selected_history_rows(self):
        return [row for chk_var, row in self.history_checkboxes if chk_var.get()]

    def delete_selected_history(self):
        selected = self.get_selected_history_rows()
        if not selected: return messagebox.showwarning("Warning", "กรุณาติ๊กช่องด้านหน้าเพื่อเลือกรายการที่ต้องการลบค่ะ")
        if messagebox.askyesno("Confirm Delete", f"ต้องการลบประวัติจำนวน {len(selected)} รายการใช่หรือไม่?"):
            if db.delete_history_records([row[0] for row in selected]):
                self.render_dashboard() # โหลดหน้าจอใหม่ทั้งหมดเพื่อเคลียร์สถิติด้วย
                messagebox.showinfo("Success", "ลบประวัติเรียบร้อยแล้วค่ะ")

    def export_text_report(self):
        selected = self.get_selected_history_rows()
        if not selected: return messagebox.showwarning("Warning", "กรุณาติ๊กเลือกรายการที่ต้องการ Export 1 รายการค่ะ")
        
        h_id, date_t, subj, e_type, score, total = selected[0]
        save_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt")])
        if not save_path: return
        
        with open(save_path, "w", encoding="utf-8") as f:
            f.write("=======================================\n        KU-?Z QUIZ EXAMINATION REPORT  \n=======================================\n")
            f.write(f"Student ID   : {self.current_user[1]}\nStudent Name : {self.current_user[4]}\nSubject      : {subj}\n")
            f.write(f"Exam Type    : {e_type}\nScore Gained : {score} / {total}\nDate Taken   : {date_t}\n---------------------------------------\n")
            
            if e_type == "Pre-test":
                f.write("[System Note]: ข้อสอบประเภท Pre-test จะไม่มีการเปิดเผยข้อมูลเฉลยคำตอบในหน้ารายงานตามข้อกำหนดหลักสูตร\n")
            else:
                f.write("[Report Type]: Detailed Report (Post-test)\n---------------------------------------\n[เฉลยข้อสอบ / Answer Key]\n")
                questions, _ = db.get_questions_by_subject(subj)
                if questions:
                    for i, q in enumerate(questions):
                        ans_letter = q[5]
                        ans_index = ord(ans_letter.upper()) - 64
                        ans_text = q[ans_index] if 1 <= ans_index <= 4 else ""
                        f.write(f"ข้อ {i+1}: {q[0]}\n-> เฉลย: {ans_letter}. {ans_text}\n\n")
        messagebox.showinfo("Export Successful", "บันทึกรายงานแบบละเอียดสำเร็จ!")

    def export_student_db_result(self):
        selected = self.get_selected_history_rows()
        if not selected: return messagebox.showwarning("Warning", "กรุณาติ๊กเลือกประวัติการสอบที่ต้องการส่งค่ะ")
        save_path = filedialog.asksaveasfilename(defaultextension=".db", filetypes=[("Database Files", "*.db")], initialfile="student_result.db")
        if not save_path: return
        
        success_count = 0
        for row in selected:
            h_id, date_t, subj, e_type, score, total = row
            if db.export_student_result_db(self.current_user, subj, e_type, score, total, save_path):
                success_count += 1
                
        if success_count > 0:
            messagebox.showinfo("Success", f"แพ็กไฟล์ผลคะแนนดิบจำนวน {success_count} รายการลง {os.path.basename(save_path)} สำเร็จ!")
        else:
            messagebox.showerror("Error", "เกิดข้อผิดพลาดในการแพ็กไฟล์")

    # ---------------- TAB 2: TAKE QUIZ ----------------
    def render_student_tab(self): # widget ของหน้าทำข้อสอบ
        for w in self.tab_take.winfo_children(): w.destroy()
        setup_frame = ctk.CTkFrame(self.tab_take, fg_color=BG_SURFACE, corner_radius=12)
        setup_frame.pack(pady=40, padx=60, fill="both", expand=True)
        ctk.CTkLabel(setup_frame, text="STUDENT TESTING CENTER", font=("Arial", 22, "bold"), text_color=ACCENT).pack(pady=(25, 10))
        ctk.CTkButton(setup_frame, text="📥 Import External Quiz Package (.db)", fg_color="#1F538D", command=self.student_import_quiz_file).pack(pady=15)
        
        # ----------- เริ่มส่วนที่เปลี่ยนใหม่ -----------
        ctk.CTkLabel(setup_frame, text="Select Subject Course:", font=("Arial", 14, "bold")).pack(pady=5)
        subjects = db.get_all_subjects()
        
        subj_frame = ctk.CTkFrame(setup_frame, fg_color="transparent")
        subj_frame.pack(pady=5)
        
        self.student_subject_menu = ctk.CTkOptionMenu(subj_frame, values=subjects if subjects else ["No Exam Loaded"], width=280, fg_color=BG_PRIMARY, button_color=ACCENT)
        self.student_subject_menu.pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(subj_frame, text="🗑️ ลบวิชานี้", fg_color="#D32F2F", hover_color="#B71C1C", width=80, command=self.delete_imported_subject_logic).pack(side="left")
        # ----------- สิ้นสุดส่วนที่เปลี่ยนใหม่ -----------
        
        ctk.CTkLabel(setup_frame, text="Select Examination Type:", font=("Arial", 14, "bold")).pack(pady=(15, 5))
        self.exam_type_var = ctk.StringVar(value="Pre-test")
        type_frame = ctk.CTkFrame(setup_frame, fg_color="transparent")
        type_frame.pack()
        ctk.CTkRadioButton(type_frame, text="Pre-test", value="Pre-test", variable=self.exam_type_var, fg_color=ACCENT).pack(side="left", padx=20)
        ctk.CTkRadioButton(type_frame, text="Post-test", value="Post-test", variable=self.exam_type_var, fg_color=ACCENT).pack(side="left", padx=20)
        ctk.CTkButton(setup_frame, text="🚀 START EXAMINATION", font=("Arial", 16, "bold"), fg_color=ACCENT, height=45, command=self.start_quiz_session).pack(pady=40)

    def student_import_quiz_file(self):
        f_path = filedialog.askopenfilename(filetypes=[("Database Files", "*.db")])
        if f_path and db.import_quiz_file(f_path)[0]:
            messagebox.showinfo("Import Success", "เพิ่มวิชาเข้าคลังเรียบร้อยแล้วค่ะ!")
            self.show_main_app() # รีโหลดภาพรวมทั้งหมดเพื่อให้ติดไปโผล่ที่หน้าแดชบอร์ดด้วย

    def delete_imported_subject_logic(self):
        subj = self.student_subject_menu.get()
        if subj == "No Exam Loaded": 
            return messagebox.showwarning("Warning", "ไม่มีวิชาให้ลบค่ะ")
            
        # เด้งถามเพื่อความชัวร์ ป้องกันคนมือลั่น
        if messagebox.askyesno("Confirm Delete", f"แน่ใจหรือไม่ว่าต้องการลบรายวิชา '{subj}' ออกจากระบบ?"):
            if db.delete_quiz_subject(subj):
                messagebox.showinfo("Success", "ลบรายวิชาออกจากระบบเรียบร้อยแล้วค่ะ!")
                # รีโหลดหน้าจอหลักใหม่ เพื่อให้ Dropdown อัปเดตข้อมูลวิชาที่เหลืออยู่
                self.show_main_app() 
            else:
                messagebox.showerror("Error", "เกิดข้อผิดพลาดในการลบรายวิชา")

    def start_quiz_session(self):
        self.selected_subject = self.student_subject_menu.get()
        if self.selected_subject == "No Exam Loaded": return messagebox.showwarning("Warning", "ไม่มีชุดวิชาสำหรับทำข้อสอบ")
        self.selected_exam_type = self.exam_type_var.get()
        self.quiz_questions, duration_mins = db.get_questions_by_subject(self.selected_subject)
        if not self.quiz_questions: return messagebox.showwarning("Warning", "วิชานี้ไม่มีโจทย์ในระบบ")
        #ข้อสอบให้สลับตำแหน่งกัน  
        random.shuffle(self.quiz_questions)

        self.current_q_index, self.score, self.user_answers = 0, 0, {i: "" for i in range(len(self.quiz_questions))}
        self.time_left = duration_mins * 60 # ตั้งเวลาเป็นวินาทีจากจำนวนนาทีที่ดึงมาจากฐานข้อมูล
        self.launch_quiz_interface()
    
    def launch_quiz_interface(self): # widget ของหน้าทำข้อสอบ
        for w in self.tab_take.winfo_children(): w.destroy()
        
        top_bar = ctk.CTkFrame(self.tab_take, fg_color="transparent")
        top_bar.pack(fill="x", pady=10, padx=20)
        self.progress_lbl = ctk.CTkLabel(top_bar, text=f"Question: 1 / {len(self.quiz_questions)}", font=("Arial", 14, "bold"))
        self.progress_lbl.pack(side="left")
        self.timer_lbl = ctk.CTkLabel(top_bar, text="Timer: --:--", font=("Arial", 14, "bold"), text_color="#E53935")
        self.timer_lbl.pack(side="right")
        self.quiz_p_bar = ctk.CTkProgressBar(self.tab_take, fg_color=BG_SURFACE, progress_color=ACCENT, height=10)
        self.quiz_p_bar.pack(fill="x", padx=20, pady=(0, 20))
        self.quiz_p_bar.set(0.0)

        self.q_text_lbl = ctk.CTkLabel(self.tab_take, text="", font=("Arial", 20, "bold"), wraplength=750, justify="left")
        self.q_text_lbl.pack(pady=30, padx=30, anchor="w")

        self.choice_var = ctk.StringVar(value="")
        self.choice_radios = []
        choices_mapped = ['A', 'B', 'C', 'D']
        for i in range(4):
            rb = ctk.CTkRadioButton(self.tab_take, text="", font=("Arial", 15), variable=self.choice_var, value=choices_mapped[i], fg_color=ACCENT)
            rb.pack(pady=10, padx=50, anchor="w")
            self.choice_radios.append(rb)

        nav_frame = ctk.CTkFrame(self.tab_take, fg_color="transparent")
        nav_frame.pack(fill="x", side="bottom", pady=30, padx=30)
        self.btn_prev = ctk.CTkButton(nav_frame, text="⬅️ ข้อก่อนหน้า", fg_color=BG_SURFACE, command=self.quiz_navigate_prev)
        self.btn_prev.pack(side="left", padx=10)
        self.btn_next = ctk.CTkButton(nav_frame, text="ข้อถัดไป ➡️", fg_color=BG_SURFACE, command=self.quiz_navigate_next)
        self.btn_next.pack(side="left", padx=10)
        self.btn_submit = ctk.CTkButton(nav_frame, text="🏁 ส่งคำตอบทั้งหมด", fg_color="#E53935", hover_color="#C62828", font=("Arial", 14, "bold"), command=self.quiz_finalize_submit)
        self.btn_submit.pack(side="right", padx=10)

        self.tick_timer()
        self.load_question_into_ui()
    # ฟังก์ชันโหลดคำถามปัจจุบันขึ้น UI (ที่ละข้อ) และอัปเดต Progress Bar และปุ่มนำทาง
    def load_question_into_ui(self):
        q_data = self.quiz_questions[self.current_q_index]
        total = len(self.quiz_questions)
        self.progress_lbl.configure(text=f"Question: {self.current_q_index + 1} / {total}  [{self.selected_exam_type}]")
        self.quiz_p_bar.set((self.current_q_index + 1) / total)
        self.q_text_lbl.configure(text=f"Q{self.current_q_index+1} : {q_data[0]}") # แสดงโจทย์คำถาม
        
        choices_mapped = ['A', 'B', 'C', 'D']
        for idx, rb in enumerate(self.choice_radios):
            rb.configure(text=f"{choices_mapped[idx]}. {q_data[idx+1]}") # กำหนดข้อความให้แต่ละตัวเลือก A-D
          
        self.choice_var.set(self.user_answers.get(self.current_q_index, "")) # ดึงคำตอบที่ผู้ใช้เลือกไว้ก่อนหน้านี้ (ถ้ามี) ขึ้นมาแสดง
        self.btn_prev.configure(state="normal" if self.current_q_index > 0 else "disabled") # ปิดปุ่มย้อนกลับถ้าเป็นข้อแรก
        self.btn_next.configure(state="normal" if self.current_q_index < total - 1 else "disabled") # ปิดปุ่มถัดไปถ้าเป็นข้อสุดท้าย
    # ฟังก์ชันบันทึกคำตอบปัจจุบันก่อนเปลี่ยนข้อ
    def save_current_radio_selection(self): self.user_answers[self.current_q_index] = self.choice_var.get()
    # ฟังก์ชันเปลี่ยนข้อสอบไปข้อก่อนหน้า
    def quiz_navigate_prev(self): 
        self.save_current_radio_selection()
        if self.current_q_index > 0: # ถ้ายังไม่ใช่ข้อแรก
            self.current_q_index -= 1
            self.load_question_into_ui()
    # ฟังก์ชันเปลี่ยนข้อสอบไปข้อถัดไป
    def quiz_navigate_next(self):
        self.save_current_radio_selection()
        if self.current_q_index < len(self.quiz_questions) - 1: # ถ้ายังไม่ใช่ข้อสุดท้าย
            self.current_q_index += 1
            self.load_question_into_ui()

    def tick_timer(self):
        if hasattr(self, 'timer_lbl') and self.timer_lbl.winfo_exists(): # ตรวจสอบว่ามี widget timer_lbl อยู่จริงก่อนอัปเดต
            if self.time_left > 0:
                self.time_left -= 1 
                mins, secs = divmod(self.time_left, 60) # แปลงวินาทีเป็น นาที:วินาที
                self.timer_lbl.configure(text=f"Timer Left: {mins:02d}:{secs:02d}")
                self.after(1000, self.tick_timer) # เรียกตัวเองทุก 1 วินาที
            else:
                messagebox.showwarning("Timeout!", "หมดเวลาสอบแล้วค่ะ! ระบบกำลังส่งคำตอบอัตโนมัติ")
                self.save_current_radio_selection()
                self.quiz_finalize_submit()

    def quiz_finalize_submit(self):
        self.save_current_radio_selection()
        score_calculated = sum(1 for idx, q in enumerate(self.quiz_questions) if hashlib.sha256(self.user_answers.get(idx, "").encode('utf-8')).hexdigest() == q[5])
        db.save_quiz_result(self.current_user[0], self.selected_subject, self.selected_exam_type, score_calculated, len(self.quiz_questions))
        messagebox.showinfo("Result Summary", f"ส่งกระดาษคำตอบสำเร็จ!\nคะแนนที่คุณทำได้: {score_calculated} / {len(self.quiz_questions)}")
        self.show_main_app()

    # ---------------- TAB 3: QUIZ BUILDER ----------------
    def render_teacher_tab(self): # widget ของหน้าสร้างข้อสอบ
        for w in self.tab_build.winfo_children(): w.destroy()
        main_split = ctk.CTkFrame(self.tab_build, fg_color="transparent")
        main_split.pack(fill="both", expand=True, pady=5)
        
        left_side = ctk.CTkFrame(main_split, fg_color=BG_SURFACE, corner_radius=10)
        left_side.pack(side="left", fill="both", expand=True, padx=10, pady=5)
        right_side = ctk.CTkFrame(main_split, fg_color=BG_SURFACE, corner_radius=10)
        right_side.pack(side="right", fill="both", expand=True, padx=10, pady=5)

        ctk.CTkLabel(left_side, text="🛠️ EXAM CREATOR FRAME", font=("Arial", 15, "bold"), text_color=ACCENT_SOFT).pack(pady=10)
        self.t_subj_entry = ctk.CTkEntry(left_side, placeholder_text="ชื่อหมวดวิชา", height=35)
        self.t_subj_entry.pack(fill="x", padx=15, pady=5)
        self.t_time_entry = ctk.CTkEntry(left_side, placeholder_text="เวลาสอบ (นาที)", height=35)
        self.t_time_entry.pack(fill="x", padx=15, pady=5)
        
        ctk.CTkLabel(left_side, text="----------------- Question Inputs -----------------", text_color=TEXT_SECONDARY).pack(pady=5)
        self.t_q_text = ctk.CTkEntry(left_side, placeholder_text="ระบุโจทย์คำถาม", height=35)
        self.t_q_text.pack(fill="x", padx=15, pady=4)
        self.t_choice_a = ctk.CTkEntry(left_side, placeholder_text="ตัวเลือก A", height=30)
        self.t_choice_a.pack(fill="x", padx=15, pady=2)
        self.t_choice_b = ctk.CTkEntry(left_side, placeholder_text="ตัวเลือก B", height=30)
        self.t_choice_b.pack(fill="x", padx=15, pady=2)
        self.t_choice_c = ctk.CTkEntry(left_side, placeholder_text="ตัวเลือก C", height=30)
        self.t_choice_c.pack(fill="x", padx=15, pady=2)
        self.t_choice_d = ctk.CTkEntry(left_side, placeholder_text="ตัวเลือก D", height=30)
        self.t_choice_d.pack(fill="x", padx=15, pady=2)
        
        ans_box = ctk.CTkFrame(left_side, fg_color="transparent")
        ans_box.pack(pady=5)
        ctk.CTkLabel(ans_box, text="เฉลยที่ถูกต้อง: ").pack(side="left")
        self.t_correct_ans_menu = ctk.CTkOptionMenu(ans_box, values=["A", "B", "C", "D"], width=90, fg_color=BG_PRIMARY, button_color=ACCENT)
        self.t_correct_ans_menu.pack(side="left", padx=5)
        
        ctk.CTkButton(left_side, text="➕ เพิ่มโจทย์ข้อนี้เข้าคลังชั่วคราว", fg_color=ACCENT, command=self.teacher_add_question_to_preview).pack(fill="x", padx=15, pady=10)
        
        csv_action_frame = ctk.CTkFrame(left_side, fg_color="transparent")
        csv_action_frame.pack(fill="x", padx=15, pady=2)
        ctk.CTkButton(csv_action_frame, text="📄 สร้างไฟล์เทมเพลต (.csv)", fg_color="#455A64", command=self.teacher_export_csv_template).pack(side="left", fill="x", expand=True, padx=(0,5))
        ctk.CTkButton(csv_action_frame, text="📊 Import ผ่านไฟล์ (.csv)", fg_color="#1F538D", command=self.teacher_import_csv_logic).pack(side="right", fill="x", expand=True, padx=(5,0))

        ctk.CTkLabel(right_side, text="📋 PACKAGING PREVIEW LIST", font=("Arial", 15, "bold"), text_color=ACCENT_SOFT).pack(pady=10)
        self.teacher_preview_scroll = ctk.CTkScrollableFrame(right_side, fg_color=BG_PRIMARY, height=220)
        self.teacher_preview_scroll.pack(fill="both", expand=True, padx=10, pady=5)
        self.refresh_teacher_preview_list()
        
        ctk.CTkButton(right_side, text="🗑️ ลบข้อที่เลือก", fg_color="#D32F2F", hover_color="#B71C1C", command=self.teacher_delete_preview_items).pack(fill="x", padx=15, pady=(5, 0))
        ctk.CTkButton(right_side, text="💾 สร้างไฟล์คลังข้อสอบสำเร็จรูป (.db)", font=("Arial", 14, "bold"), fg_color="#2E7D32", command=self.teacher_export_quiz_db_file).pack(fill="x", padx=15, pady=15)

        bottom_summary_zone = ctk.CTkFrame(self.tab_build, fg_color=BG_SURFACE, height=250, corner_radius=10)
        bottom_summary_zone.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(bottom_summary_zone, text="👨‍🏫 CLASS GRADES SUMMARY (ผลสอบนักศึกษา)", font=("Arial", 14, "bold"), text_color=ACCENT_SOFT).pack(anchor="w", padx=15, pady=5)
        
        btn_frame = ctk.CTkFrame(bottom_summary_zone, fg_color="transparent")
        btn_frame.pack(fill="x", padx=15, pady=2)
        ctk.CTkButton(btn_frame, text="📥 Import ผลสอบนักเรียน (result.db)", fg_color="#1F538D", command=self.teacher_import_student_grades).pack(side="left")
        ctk.CTkButton(btn_frame, text="🗑️ ลบรายการที่เลือก", fg_color="#D32F2F", hover_color="#B71C1C", command=self.teacher_delete_summary_items).pack(side="left", padx=10)
        
        self.class_summary_scroll = ctk.CTkScrollableFrame(bottom_summary_zone, fg_color=BG_PRIMARY)
        self.class_summary_scroll.pack(fill="both", expand=True, padx=15, pady=(5, 15))
        self.render_class_summary_table()
    # ฟังก์ชันรีเฟรชเพื่อวาดหน้าจอแสดงรายการข้อสอบใหม่ เมื่อมีการ entry ข้อใหม่เข้ามา หรือมีการลบข้อสอบออกจากคลังชั่วคราว
    # ลบรายการลิสต์ตัวอย่างอันเก่าบนหน้าจอทิ้ง แล้ววาดรายการข้อสอบจากคลังตัวอย่างขึ้นมาโชว์ใหม่แบบอัปเดตล่าสุด
    def refresh_teacher_preview_list(self):
        for w in self.teacher_preview_scroll.winfo_children(): w.destroy()
        self.teacher_preview_vars = []
        if not self.teacher_questions_preview: return ctk.CTkLabel(self.teacher_preview_scroll, text="No items added yet.", text_color=TEXT_SECONDARY).pack(pady=40)
        
        for i, q in enumerate(self.teacher_questions_preview):
            chk_var = ctk.BooleanVar(value=False)
            txt = f"ข้อ {i+1}: {q['text']} [เฉลย: {q['ans']}]"
            chk = ctk.CTkCheckBox(self.teacher_preview_scroll, text=txt, variable=chk_var, text_color=TEXT_PRIMARY, fg_color=ACCENT)
            chk.pack(fill="x", padx=10, pady=5)
            self.teacher_preview_vars.append((chk_var, q))
    # ฟังก์ชันลบข้อสอบที่ติ๊กเลือกออกจากคลังชั่วคราว
    def teacher_delete_preview_items(self):
        items_to_keep = [q for chk_var, q in self.teacher_preview_vars if not chk_var.get()] # เก็บเฉพาะข้อที่ไม่ได้ติ๊กเลือก
        if len(items_to_keep) == len(self.teacher_questions_preview): # ถ้าไม่มีข้อที่ติ๊กเลือกเลย
            return messagebox.showwarning("Warning", "กรุณาติ๊กเลือกข้อที่ต้องการลบค่ะ")
        self.teacher_questions_preview = items_to_keep # อัปเดตคลังชั่วคราวด้วยรายการที่เหลือ
        self.refresh_teacher_preview_list()
    # ฟังก์ชันเพิ่มโจทย์ที่กรอกไปยังคลังชั่วคราว
    def teacher_add_question_to_preview(self):
        q, a, b, c, d = self.t_q_text.get(), self.t_choice_a.get(), self.t_choice_b.get(), self.t_choice_c.get(), self.t_choice_d.get()
        if not all([q, a, b, c, d]): return messagebox.showwarning("Warning", "กรุณากรอกให้ครบทุกช่องค่ะ")
        self.teacher_questions_preview.append({"text": q, "a": a, "b": b, "c": c, "d": d, "ans": self.t_correct_ans_menu.get()}) # เพิ่มโจทย์ใหม่ลงในคลังชั่วคราว
        # ล้างช่องกรอกข้อมูลหลังจากเพิ่มข้อสอบแล้ว
        self.t_q_text.delete(0, 'end'); self.t_choice_a.delete(0, 'end'); self.t_choice_b.delete(0, 'end'); self.t_choice_c.delete(0, 'end'); self.t_choice_d.delete(0, 'end')
        self.refresh_teacher_preview_list()
    # ฟังก์ชันสร้างไฟล์ CSV Template 
    def teacher_export_csv_template(self):
        save_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")], initialfile="quiz_template.csv")
        if not save_path: return
        try:
            with open(save_path, "w", encoding="utf-8", newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["โจทย์คำถาม", "ตัวเลือก A", "ตัวเลือก B", "ตัวเลือก C", "ตัวเลือก D", "เฉลย (A/B/C/D)"])
                writer.writerow(["ตัวอย่าง: Python ใช้คำสั่งใดในการแสดงผล?", "print()", "out()", "show()", "echo", "A"])
            messagebox.showinfo("Success", "สร้างไฟล์เทมเพลต CSV สำเร็จ! นำไปพิมพ์โจทย์ด้วย Excel แล้ว Import เข้ามาได้เลยค่ะ")
        except Exception as e: messagebox.showerror("Error", f"ไม่สามารถสร้างไฟล์ได้: {e}")
    # ฟังก์ชันนำเข้าโจทย์จากไฟล์ CSV
    def teacher_import_csv_logic(self):
        f_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if not f_path: return
        try:
            with open(f_path, newline='', encoding='utf-8') as f: # เปิดไฟล์ CSV ด้วยการเข้ารหัส UTF-8(เพื่อรองรับภาษาไทย)
                reader = csv.reader(f) 
                next(reader) # ข้ามแถวหัวตารางที่เป็นชื่อคอลัมน์
                for row in reader:
                    if len(row) >= 6 and "ตัวอย่าง:" not in row[0]: 
                        self.teacher_questions_preview.append({"text": row[0], "a": row[1], "b": row[2], "c": row[3], "d": row[4], "ans": row[5].strip().upper()})
            self.refresh_teacher_preview_list()
        except Exception as e: messagebox.showerror("Error", f"รูปแบบไฟล์ CSV ไม่ถูกต้อง: {e}")

    def teacher_export_quiz_db_file(self):
        subj_name, time_lim_str = self.t_subj_entry.get(), self.t_time_entry.get()
        if not subj_name or not time_lim_str or not self.teacher_questions_preview: return messagebox.showwarning("Fields Incomplete", "ระบุชื่อวิชา เวลาสอบ และโจทย์อย่างน้อย 1 ข้อ")
        try: t_limit = int(time_lim_str)
        except ValueError: return messagebox.showwarning("Error", "เวลาสอบต้องเป็นตัวเลข")
        hashed_preview = []
        for q in self.teacher_questions_preview:
            hashed_ans = hashlib.sha256(q["ans"].encode('utf-8')).hexdigest()
            hashed_preview.append({
                "text": q["text"], 
                "a": q["a"], "b": q["b"], "c": q["c"], "d": q["d"], 
                "ans": hashed_ans
            })
        generated_filename = db.save_custom_quiz(subj_name, t_limit, hashed_preview)
        messagebox.showinfo("Package Created", f"สร้างไฟล์ {generated_filename} สำเร็จ!")
        self.teacher_questions_preview = []; self.t_subj_entry.delete(0, 'end'); self.t_time_entry.delete(0, 'end') # ล้างช่องกรอกชื่อวิชาและเวลาสอบ
        self.refresh_teacher_preview_list(); self.show_main_app()

    def teacher_import_student_grades(self):
        f_path = filedialog.askopenfilename(filetypes=[("Database Files", "*.db")])
        if not f_path: return
        success, result = db.import_student_results(f_path)
        if success:
            if not result:
                messagebox.showinfo("ข้อมูลว่างเปล่า", "ไม่พบข้อมูลคะแนนสอบในไฟล์ก้อนนี้ค่ะ")
                return
            self.imported_class_results.extend(result) # เพิ่มผลสอบที่ดึงมาจากไฟล์เข้าไปในคลังผลสอบของครู
            self.render_class_summary_table()
            self.update_idletasks() 
            messagebox.showinfo("นำเข้าสำเร็จ", f"โหลดผลสอบของนักเรียนเข้ามา {len(result)} รายการเรียบร้อยค่ะ!")
        else:
            messagebox.showerror("เกิดข้อผิดพลาด", f"ถอดข้อมูลไฟล์ไม่ได้เนื่องจาก:\n{result}")

    def teacher_delete_summary_items(self):
        items_to_keep = [r for chk_var, r in self.teacher_class_summary_vars if not chk_var.get()] # เก็บเฉพาะรายการที่ไม่ได้ติ๊กเลือก
        if len(items_to_keep) == len(self.imported_class_results): # ถ้าไม่มีรายการที่ติ๊กเลือกเลย
            return messagebox.showwarning("Warning", "กรุณาติ๊กช่องสี่เหลี่ยมด้านหน้าเพื่อเลือกรายการผลสอบที่ต้องการลบค่ะ")
        self.imported_class_results = items_to_keep # อัปเดตคลังผลสอบของครูด้วยรายการที่เหลือ
        self.render_class_summary_table()
    # ฟังก์ชันวาดตารางสรุปผลสอบของนักเรียนที่ครูนำเข้ามา
    def render_class_summary_table(self):
        for w in self.class_summary_scroll.winfo_children(): w.destroy() 
        
        headers = ["เลือก", "ID", "Student Name", "Branch", "Subject Course", "Exam Type", "Final Score"]
        header_frame = ctk.CTkFrame(self.class_summary_scroll, fg_color=BG_SURFACE, height=35)
        header_frame.pack(fill="x", pady=2)
        # วาดหัวตาราง
        ctk.CTkLabel(header_frame, text=headers[0], font=("Arial", 12, "bold"), text_color=ACCENT_SOFT, width=40).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        for i, h in enumerate(headers[1:]): 
            ctk.CTkLabel(header_frame, text=h, font=("Arial", 12, "bold"), text_color=ACCENT_SOFT, width=110, anchor="w").grid(row=0, column=i+1, padx=5, pady=5, sticky="w")
        # วาดแถวผลสอบของนักเรียนแต่ละรายการ
        self.teacher_class_summary_vars = []
        if not self.imported_class_results: 
            ctk.CTkLabel(self.class_summary_scroll, text="No imported scores to display.", text_color=TEXT_SECONDARY).pack(pady=20)
            self.update_idletasks()
            return
            
        for r in self.imported_class_results:
            row_frame = ctk.CTkFrame(self.class_summary_scroll, fg_color=BG_SURFACE, height=35)
            row_frame.pack(fill="x", pady=2)
            
            chk_var = ctk.BooleanVar(value=False) # สร้างตัวแปร BooleanVar สำหรับเช็คบ็อกซ์แต่ละแถว
            chk = ctk.CTkCheckBox(row_frame, text="", variable=chk_var, width=30, fg_color=ACCENT)
            chk.grid(row=0, column=0, padx=10, pady=5)
            self.teacher_class_summary_vars.append((chk_var, r)) # เก็บตัวแปร BooleanVar และข้อมูลแถวผลสอบของนักเรียนแต่ละรายการไว้ในลิสต์
            
            display_values = [str(r[0]), str(r[1]), str(r[2]), str(r[3]), str(r[4]), f"{r[5]} / {r[6]}"]
            for i, val in enumerate(display_values): 
                ctk.CTkLabel(row_frame, text=val, width=110, anchor="w", text_color=TEXT_PRIMARY).grid(row=0, column=i+1, padx=10, pady=5, sticky="w")
        # เป็น Built-in Method ของ Tkinter บังคับให้อัปเดตหน้าจอทันที ทำให้โปรแกรมรู้ขนาดความกว้าง ความสูง และตำแหน่งที่แท้จริงของทุกชิ้นส่วนบนหน้าจอ ณ วินาทีนั้น
        self.update_idletasks() 

    def register_logic(self):
        s_id, user, pwd, fn, fac, br, role = self.reg_student_id.get(), self.reg_user.get(), self.reg_pass.get(), self.reg_name.get(), self.reg_faculty.get(), self.reg_branch.get(), self.reg_role.get()
        if not all([s_id, user, pwd, fn, fac, br]): return messagebox.showwarning("Warning", "กรอกข้อมูลให้ครบทุกช่องค่ะ")
        success, msg = db.register_user(s_id, user, pwd, fn, fac, br, role)
        if success: messagebox.showinfo("Success", msg); self.show_login_page()
        else: messagebox.showerror("Error", msg)

    def login_logic(self):
        success, result = db.check_login(self.username_entry.get(), self.password_entry.get())
        if success: self.current_user = result; self.show_main_app()
        else: messagebox.showerror("Error", result)

if __name__ == "__main__":
    app = App() # สร้างหน้าต่างแอปขึ้นมาจากแม่แบบพิมพ์เขียน Class App
    app.mainloop() # สั่งให้แอปเปิดทำงานค้างไว้บนหน้าจอเรื่อยๆ (Infinite Loop) จนกว่าคนจะกดปิด