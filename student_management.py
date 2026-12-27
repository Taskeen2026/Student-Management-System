
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# ================= DATABASE =================

conn = sqlite3.connect("students.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    roll TEXT UNIQUE NOT NULL,
    student_class TEXT NOT NULL,
    phone TEXT,
    marks REAL
)
""")

conn.commit()

# ================= COLORS =================

BLACK = "#171717"
ZINC = "#27272A"
PINK = "#F4A6C1"
WHITE = "#FFFFFF"
GRAY = "#A1A1AA"

root = tk.Tk()
root.title("Student Management System")
root.geometry("1100x700")
root.minsize(950, 620)
root.configure(bg=BLACK)

selected_id = {"value": None}
entries = {}

# ================= WELCOME SCREEN =================

def welcome_screen():
    for widget in root.winfo_children():
        widget.destroy()

    frame = tk.Frame(root, bg=BLACK)
    frame.pack(fill="both", expand=True)

    tk.Label(
        frame,
        text="✦ WELCOME ✦",
        font=("Arial", 18, "bold"),
        fg=PINK,
        bg=BLACK
    ).pack(pady=(130, 20))

    tk.Label(
        frame,
        text="STUDENT MANAGEMENT",
        font=("Arial", 32, "bold"),
        fg=WHITE,
        bg=BLACK
    ).pack()

    tk.Label(
        frame,
        text="SYSTEM",
        font=("Arial", 32, "bold"),
        fg=PINK,
        bg=BLACK
    ).pack()

    tk.Label(
        frame,
        text="Manage your student records easily and professionally.",
        font=("Arial", 12),
        fg=GRAY,
        bg=BLACK
    ).pack(pady=15)

    tk.Button(
        frame,
        text="GET STARTED  →",
        font=("Arial", 12, "bold"),
        bg=PINK,
        fg=BLACK,
        activebackground="#E88BAF",
        relief="flat",
        cursor="hand2",
        padx=35,
        pady=14,
        command=dashboard
    ).pack(pady=30)


# ================= DASHBOARD =================

def dashboard():

    for widget in root.winfo_children():
        widget.destroy()

    # HEADER

    header = tk.Frame(root, bg=ZINC, height=80)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="Student Management System",
        font=("Arial", 21, "bold"),
        fg=PINK,
        bg=ZINC
    ).pack(side="left", padx=25, pady=20)

    tk.Label(
        header,
        text="STUDENT RECORDS",
        font=("Arial", 10, "bold"),
        fg=WHITE,
        bg=ZINC
    ).pack(side="right", padx=25)

    # MAIN AREA

    main = tk.Frame(root, bg=BLACK)
    main.pack(fill="both", expand=True, padx=20, pady=15)

    # ================= STUDENT FORM =================

    form = tk.Frame(main, bg=ZINC, padx=18, pady=15)
    form.pack(side="left", fill="y", padx=(0, 15))

    tk.Label(
        form,
        text="Student Details",
        font=("Arial", 17, "bold"),
        fg=PINK,
        bg=ZINC
    ).pack(anchor="w", pady=(0, 15))

    fields = [
        ("Student Name", "name"),
        ("Roll Number", "roll"),
        ("Class / Section", "student_class"),
        ("Phone Number", "phone"),
        ("Marks (0-100)", "marks")
    ]

    for label_text, key in fields:

        tk.Label(
            form,
            text=label_text,
            font=("Arial", 10, "bold"),
            fg=WHITE,
            bg=ZINC
        ).pack(anchor="w", pady=(7, 4))

        entry = tk.Entry(
            form,
            font=("Arial", 11),
            bg="#3F3F46",
            fg=WHITE,
            insertbackground=WHITE,
            relief="flat",
            width=25
        )

        entry.pack(ipady=8)
        entries[key] = entry

    # ================= FUNCTIONS =================

    def clear_form():

        for entry in entries.values():
            entry.delete(0, tk.END)

        selected_id["value"] = None
        table.selection_remove(table.selection())

    def refresh_table(search=""):

        for item in table.get_children():
            table.delete(item)

        cursor.execute("""
            SELECT * FROM students
            WHERE name LIKE ?
            OR roll LIKE ?
            OR student_class LIKE ?
            ORDER BY id DESC
        """, (
            f"%{search}%",
            f"%{search}%",
            f"%{search}%"
        ))

        records = cursor.fetchall()

        for record in records:
            table.insert("", tk.END, values=record)

        cursor.execute("SELECT COUNT(*) FROM students")
        total = cursor.fetchone()[0]

        count_label.config(
            text=f"Total Students: {total}"
        )

    def get_form_data():

        name = entries["name"].get().strip()
        roll = entries["roll"].get().strip()
        student_class = entries["student_class"].get().strip()
        phone = entries["phone"].get().strip()
        marks_text = entries["marks"].get().strip()

        if not name or not roll or not student_class:
            messagebox.showwarning(
                "Missing Information",
                "Please enter student name, roll number and class."
            )
            return None

        if not marks_text:
            messagebox.showwarning(
                "Missing Marks",
                "Please enter student marks."
            )
            return None

        try:
            marks = float(marks_text)

            if not 0 <= marks <= 100:
                messagebox.showwarning(
                    "Invalid Marks",
                    "Marks must be between 0 and 100."
                )
                return None

        except ValueError:
            messagebox.showwarning(
                "Invalid Marks",
                "Please enter marks as a number."
            )
            return None

        return name, roll, student_class, phone, marks

    # ================= ADD STUDENT =================

    def add_student():

        data = get_form_data()

        if data is None:
            return

        try:
            cursor.execute("""
                INSERT INTO students
                (name, roll, student_class, phone, marks)
                VALUES (?, ?, ?, ?, ?)
            """, data)

            conn.commit()
            refresh_table()
            clear_form()

            messagebox.showinfo(
                "Success",
                "Student added successfully!"
            )

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate Roll Number",
                "This roll number already exists."
            )

    # ================= SELECT STUDENT =================

    def select_student(event):

        selected = table.focus()

        if not selected:
            return

        record = table.item(selected, "values")

        if not record:
            return

        selected_id["value"] = record[0]

        keys = [
            "name",
            "roll",
            "student_class",
            "phone",
            "marks"
        ]

        for key, value in zip(keys, record[1:]):

            entries[key].delete(0, tk.END)
            entries[key].insert(0, value)

    # ================= UPDATE STUDENT =================

    def update_student():

        if selected_id["value"] is None:
            messagebox.showwarning(
                "Select Student",
                "Please select a student from the table first."
            )
            return

        data = get_form_data()

        if data is None:
            return

        try:
            cursor.execute("""
                UPDATE students
                SET name=?,
                    roll=?,
                    student_class=?,
                    phone=?,
                    marks=?
                WHERE id=?
            """, data + (selected_id["value"],))

            conn.commit()
            refresh_table()
            clear_form()

            messagebox.showinfo(
                "Updated",
                "Student record updated successfully!"
            )

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate Roll Number",
                "This roll number is already being used."
            )

    # ================= DELETE STUDENT =================

    def delete_student():

        if selected_id["value"] is None:
            messagebox.showwarning(
                "Select Student",
                "Please select a student to delete."
            )
            return

        answer = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this student?"
        )

        if answer:

            cursor.execute(
                "DELETE FROM students WHERE id=?",
                (selected_id["value"],)
            )

            conn.commit()
            refresh_table()
            clear_form()

            messagebox.showinfo(
                "Deleted",
                "Student deleted successfully!"
            )

    # ================= CLEAR ALL RECORDS =================

    def clear_all_students():

        cursor.execute("SELECT COUNT(*) FROM students")
        total = cursor.fetchone()[0]

        if total == 0:
            messagebox.showinfo(
                "No Records",
                "There are no student records to clear."
            )
            return

        answer = messagebox.askyesno(
            "Clear All Records",
            "Are you sure you want to delete ALL student records?\n\n"
            "This action cannot be undone!"
        )

        if answer:

            cursor.execute("DELETE FROM students")
            conn.commit()

            refresh_table()
            clear_form()

            messagebox.showinfo(
                "Records Cleared",
                "All student records deleted successfully!"
            )

    # ================= SEARCH =================

    def search_student():
        refresh_table(search_entry.get().strip())

    def show_all():
        search_entry.delete(0, tk.END)
        refresh_table()

    # ================= BUTTON DESIGN =================

    def make_button(text, color, command):

        return tk.Button(
            form,
            text=text,
            font=("Arial", 10, "bold"),
            bg=color,
            fg=BLACK,
            activebackground=color,
            relief="flat",
            cursor="hand2",
            command=command
        )

    make_button(
        "ADD STUDENT",
        PINK,
        add_student
    ).pack(fill="x", pady=(20, 7), ipady=8)

    make_button(
        "UPDATE STUDENT",
        "#D4A5B5",
        update_student
    ).pack(fill="x", pady=7, ipady=8)

    make_button(
        "DELETE STUDENT",
        "#E88B8B",
        delete_student
    ).pack(fill="x", pady=7, ipady=8)

    make_button(
        "CLEAR FORM",
        "#D4D4D8",
        clear_form
    ).pack(fill="x", pady=7, ipady=8)

    make_button(
        "CLEAR ALL RECORDS",
        "#F08080",
        clear_all_students
    ).pack(fill="x", pady=7, ipady=8)

    # ================= RECORDS AREA =================

    records = tk.Frame(main, bg=BLACK)
    records.pack(side="right", fill="both", expand=True)

    tk.Label(
        records,
        text="Student Records",
        font=("Arial", 18, "bold"),
        fg=WHITE,
        bg=BLACK
    ).pack(anchor="w", pady=(0, 12))

    # SEARCH BAR

    search_frame = tk.Frame(records, bg=BLACK)
    search_frame.pack(fill="x", pady=(0, 12))

    search_entry = tk.Entry(
        search_frame,
        font=("Arial", 11),
        bg=ZINC,
        fg=WHITE,
        insertbackground=WHITE,
        relief="flat"
    )

    search_entry.pack(
        side="left",
        fill="x",
        expand=True,
        ipady=9
    )

    tk.Button(
        search_frame,
        text="SEARCH",
        bg=PINK,
        fg=BLACK,
        font=("Arial", 9, "bold"),
        relief="flat",
        cursor="hand2",
        command=search_student
    ).pack(side="left", padx=5, ipadx=12, ipady=7)

    tk.Button(
        search_frame,
        text="ALL",
        bg="#D4D4D8",
        fg=BLACK,
        font=("Arial", 9, "bold"),
        relief="flat",
        cursor="hand2",
        command=show_all
    ).pack(side="left", ipadx=10, ipady=7)

    search_entry.bind("<Return>", lambda event: search_student())

    # ================= TABLE =================

    table_frame = tk.Frame(records, bg=ZINC)
    table_frame.pack(fill="both", expand=True)

    style = ttk.Style()
    style.theme_use("clam")

    style.configure(
        "Treeview",
        background=ZINC,
        foreground=WHITE,
        fieldbackground=ZINC,
        rowheight=35,
        font=("Arial", 9)
    )

    style.configure(
        "Treeview.Heading",
        background=PINK,
        foreground=BLACK,
        font=("Arial", 9, "bold"),
        relief="flat"
    )

    style.map(
        "Treeview",
        background=[("selected", "#9D647B")],
        foreground=[("selected", WHITE)]
    )

    columns = (
        "ID",
        "Name",
        "Roll",
        "Class",
        "Phone",
        "Marks"
    )

    table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )

    widths = [40, 125, 75, 75, 105, 60]

    for col, width in zip(columns, widths):

        table.heading(col, text=col)
        table.column(
            col,
            width=width,
            anchor="center"
        )

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=table.yview
    )

    table.configure(yscrollcommand=scrollbar.set)

    table.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    table.bind("<<TreeviewSelect>>", select_student)

    # ================= FOOTER =================

    count_label = tk.Label(
        records,
        text="Total Students: 0",
        font=("Arial", 11, "bold"),
        fg=PINK,
        bg=BLACK
    )

    count_label.pack(anchor="w", pady=12)

    tk.Label(
        records,
        text="Select a student to update or delete the record.",
        font=("Arial", 9),
        fg=GRAY,
        bg=BLACK
    ).pack(anchor="w")

    refresh_table()


# ================= CLOSE PROGRAM =================

def close_program():
    conn.close()
    root.destroy()


root.protocol("WM_DELETE_WINDOW", close_program)

# START APPLICATION
welcome_screen()

root.mainloop()
