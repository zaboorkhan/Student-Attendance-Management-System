
from flask import Flask, render_template, request, redirect
from database import get_connection

app = Flask(__name__)


# ---------------- HOME PAGE ----------------
@app.route('/')
def home():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM attendance WHERE status='Present'")
    total_present = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM attendance WHERE status='Absent'")
    total_absent = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM attendance WHERE status='Late'")
    total_late = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    return render_template(
        'index.html',
        total_students=total_students,
        total_present=total_present,
        total_absent=total_absent,
        total_late=total_late
    )


# ---------------- ADD STUDENT PAGE ----------------
@app.route('/students')
def students():
    return render_template('students.html')


# ---------------- ADD STUDENT ----------------
@app.route('/add-student', methods=['POST'])
def add_student():
    roll_no = request.form['roll_no']
    name = request.form['name']
    department = request.form['department']
    semester = request.form['semester']
    email = request.form['email']

    conn = get_connection()
    cursor = conn.cursor()

    query = """
        INSERT INTO students (roll_no, name, department, semester, email)
        VALUES (%s, %s, %s, %s, %s)
    """

    cursor.execute(query, (roll_no, name, department, semester, email))
    conn.commit()

    cursor.close()
    conn.close()

    return redirect('/student-list')


# ---------------- STUDENT LIST ----------------
@app.route('/student-list')
def student_list():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students ORDER BY roll_no")
    records = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template('students_list.html', records=records)


# ---------------- DELETE STUDENT ----------------
@app.route('/delete-student/<int:student_id>', methods=['POST'])
def delete_student(student_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id=%s",
        (student_id,)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect('/student-list')


# ---------------- ATTENDANCE PAGE ----------------
@app.route('/attendance')
def attendance():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students ORDER BY roll_no")
    students_data = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        'attendance.html',
        students=students_data
    )


# ---------------- SAVE ATTENDANCE ----------------
@app.route('/save-attendance', methods=['POST'])
def save_attendance():

    attendance_date = request.form.get('attendance_date')

    if not attendance_date:
        return "Attendance date missing!"

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM students")
    students_data = cursor.fetchall()

    for student in students_data:

        student_id = student[0]
        status = request.form.get(str(student_id))

        if status in ['Present', 'Absent', 'Late']:

            query = """
                INSERT INTO attendance
                (student_id, attendance_date, status)
                VALUES (%s, %s, %s)

                ON DUPLICATE KEY UPDATE
                status = VALUES(status)
            """

            cursor.execute(
                query,
                (student_id, attendance_date, status)
            )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect('/reports')


# ---------------- ATTENDANCE HISTORY REPORT ----------------
@app.route('/reports')
def reports():

    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT
            s.id,
            s.roll_no,
            s.name,
            s.department,

            COUNT(a.id) AS total_classes,

            COALESCE(SUM(a.status = 'Present'), 0) AS present,
            COALESCE(SUM(a.status = 'Absent'), 0) AS absent,
            COALESCE(SUM(a.status = 'Late'), 0) AS late,

            COALESCE(
                ROUND(
                    SUM(a.status IN ('Present', 'Late'))
                    * 100.0 / NULLIF(COUNT(a.id), 0),
                    2
                ),
                0
            ) AS percentage,

            GROUP_CONCAT(
                CASE
                    WHEN a.status = 'Present'
                    THEN DATE_FORMAT(a.attendance_date, '%d-%m-%Y')
                END
                ORDER BY a.attendance_date
                SEPARATOR ', '
            ) AS present_dates,

            GROUP_CONCAT(
                CASE
                    WHEN a.status = 'Absent'
                    THEN DATE_FORMAT(a.attendance_date, '%d-%m-%Y')
                END
                ORDER BY a.attendance_date
                SEPARATOR ', '
            ) AS absent_dates,

            GROUP_CONCAT(
                CASE
                    WHEN a.status = 'Late'
                    THEN DATE_FORMAT(a.attendance_date, '%d-%m-%Y')
                END
                ORDER BY a.attendance_date
                SEPARATOR ', '
            ) AS late_dates

        FROM students s

        LEFT JOIN attendance a
        ON s.id = a.student_id

        GROUP BY s.id, s.roll_no, s.name, s.department

        ORDER BY s.roll_no
    """

    cursor.execute(query)
    records = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        'reports.html',
        records=records
    )


# ---------------- RUN APPLICATION ----------------
if __name__ == '__main__':
    app.run(debug=True)
