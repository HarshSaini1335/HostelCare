# DB_CONFIG = {
#     "host": "localhost",
#     "user": "root",
#     "password": "Harsh@_8961",
#     "database": "hostelcare"
# }

# SECRET_KEY = "hostelcare-secret-key-change-later"

import re
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_bcrypt import Bcrypt
from config import SECRET_KEY
from database.db import get_db_connection
from ai.prediction.flask_predictor import predict_complaint

app = Flask(__name__)

app.config["SECRET_KEY"] = SECRET_KEY

bcrypt = Bcrypt(app)


# HOME ROUTE
@app.route('/')
def home():
    return render_template('index.html')

# STUDENT REGISTRATION
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        full_name = request.form.get('full_name', '').strip()
        enrollment_no = request.form.get('enrollment_no', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        room_id = request.form.get('room_id', '').strip()

        if not all([full_name, enrollment_no, email, password]):
            flash("Please fill all required fields.", "error")
            return redirect(url_for('register'))

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Please enter a valid email address.", "error")
            return redirect(url_for('register'))

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
            return redirect(url_for('register'))

        # Room ID Validation
        if room_id:
            if not room_id.isdigit() or int(room_id) <= 0:
                flash("Please enter a valid Room ID.", "error")
                return redirect(url_for('register'))

        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "error")
            return redirect(url_for('register'))

        cursor = connection.cursor()

        try:
            # Check duplicate email or enrollment number
            cursor.execute("""
                SELECT student_id
                FROM students
                WHERE email = %s OR enrollment_no = %s
            """, (email, enrollment_no))

            existing_student = cursor.fetchone()

            if existing_student:
                flash("Email or Enrollment Number already registered.", "error")
                return redirect(url_for('register'))

            # Insert new student
            query = """
                INSERT INTO students
                (full_name, enrollment_no, email, password_hash, room_id)
                VALUES (%s, %s, %s, %s, %s)
            """

            values = (
                full_name,
                enrollment_no,
                email,
                hashed_password,
                int(room_id) if room_id else None
            )

            cursor.execute(query, values)
            connection.commit()

            flash("Registration successful!", "success")

        except Exception as error:
            connection.rollback()
            print("Registration Error:", error)

            flash(
                "Registration failed. Check your details or try another email/enrollment number.",
                "error"
            )

        finally:
            cursor.close()
            connection.close()

        return redirect(url_for('register'))

    return render_template('register.html')


# STUDENT LOGIN

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        if not email or not password:
         flash("Please enter email and password.", "error")
         return render_template('login.html')

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "error")
            return render_template('login.html')

        cursor = connection.cursor(dictionary=True)

        try:
            query = "SELECT * FROM students WHERE email = %s"
            cursor.execute(query, (email,))
            student = cursor.fetchone()

            if student and bcrypt.check_password_hash(
                student['password_hash'], password
            ):

                session.clear()
                session['student_id'] = student['student_id']

                return redirect(url_for('dashboard'))

            else:
                flash("Invalid email or password.", "error")

        except Exception as error:
            print("LOGIN ERROR:", error)
            flash("Something went wrong.", "error")

        finally:
            cursor.close()
            connection.close()

    return render_template('login.html')


# STUDENT DASHBOARD
@app.route('/dashboard')
def dashboard():

    if 'student_id' not in session:
        return redirect(url_for('login'))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.", "error")
        return redirect(url_for('login'))

    cursor = connection.cursor(dictionary=True)

    try:
        query = "SELECT * FROM students WHERE student_id = %s"
        cursor.execute(query, (session['student_id'],))

        student = cursor.fetchone()

        if student is None:
            session.clear()
            return redirect(url_for('login'))

        return render_template('dashboard.html', student=student)

    except Exception as error:
        print("STUDENT DASHBOARD ERROR:", error)
        flash("Unable to load dashboard.", "error")
        return redirect(url_for('login'))

    finally:
        cursor.close()
        connection.close()

  
# SUBMIT STUDENT COMPLAINT
@app.route('/complaint', methods=['GET', 'POST'])
def complaint():

    if 'student_id' not in session:
        return redirect(url_for('login'))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.", "error")
        return redirect(url_for('dashboard'))

    cursor = connection.cursor(dictionary=True)

    try:
        if request.method == 'POST':

            category_id = request.form.get('category_id')
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            priority = request.form.get('priority', 'Medium')

            if not all([category_id, title, description]):
                flash("Please fill all required fields.", "error")

            elif priority not in ['Low', 'Medium', 'High']:
                flash("Invalid priority selected.", "error")

            elif not category_id.isdigit() or int(category_id) <= 0:
                    flash("Please select a valid complaint category.", "error")

            else:
                import uuid

                tracking_code = "HC-" + uuid.uuid4().hex[:8].upper()

                query = """
                    INSERT INTO complaints
                    (tracking_code, student_id, category_id, title,
                     description, priority)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """

                values = (
                    tracking_code,
                    session['student_id'],
                    int(category_id),
                    title,
                    description,
                    priority
                )

                cursor.execute(query, values)
                connection.commit()

                flash(
                    "Complaint submitted! Tracking ID: " + tracking_code,
                    "success"
                )

        cursor.execute(
            "SELECT * FROM complaint_categories ORDER BY category_id"
        )
        categories = cursor.fetchall()

        return render_template(
            'complaint.html',
            categories=categories
        )

    except Exception as error:
        connection.rollback()
        print("COMPLAINT ERROR:", error)
        flash("Complaint submission failed. Please try again.", "error")

        cursor.execute(
            "SELECT * FROM complaint_categories ORDER BY category_id"
        )
        categories = cursor.fetchall()

        return render_template(
            'complaint.html',
            categories=categories
        )

    finally:
        cursor.close()
        connection.close()

# STUDENT MY COMPLAINTS

@app.route('/my-complaints')
def my_complaints():

    if 'student_id' not in session:
        return redirect(url_for('login'))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.", "error")
        return redirect(url_for('dashboard'))

    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                c.complaint_id,
                c.tracking_code,
                c.title,
                c.description,
                c.priority,
                c.status,
                c.created_at,
                cc.category_name
            FROM complaints c
            JOIN complaint_categories cc
                ON c.category_id = cc.category_id
            WHERE c.student_id = %s
            ORDER BY c.created_at DESC
        """

        cursor.execute(query, (session['student_id'],))
        complaints = cursor.fetchall()

    except Exception as error:
        print("MY COMPLAINTS ERROR:", error)
        complaints = []

    finally:
        cursor.close()
        connection.close()

    return render_template(
        'my_complaints.html',
        complaints=complaints
    )      

# ADMIN LOGIN

@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():

    if request.method == 'POST':

        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        if not email or not password:
         flash("Please enter email and password.", "error")
         return render_template('admin_login.html')

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "error")
            return render_template('admin_login.html')

        cursor = connection.cursor(dictionary=True)

        try:
            query = "SELECT * FROM admins WHERE email = %s"
            cursor.execute(query, (email,))
            admin = cursor.fetchone()

            if admin and bcrypt.check_password_hash(
                admin['password_hash'], password
            ):
                session.clear()
                session['admin_id'] = admin['admin_id']

                flash("Admin login successful!", "success")
                return redirect(url_for('admin_dashboard'))

            else:
                flash("Invalid email or password.", "error")

        except Exception as error:
            print("ADMIN LOGIN ERROR:", error)
            flash("Something went wrong.", "error")

        finally:
            cursor.close()
            connection.close()

    return render_template('admin_login.html')


@app.route('/staff-login', methods=['GET', 'POST'])
def staff_login():

    if request.method == 'POST':

        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        if not email or not password:
          flash("Please enter email and password.", "error")
          return render_template('staff_login.html')

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "error")
            return redirect(url_for('staff_login'))

        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute("""
                SELECT staff_id, full_name, email, password_hash,
                       department, hostel_id
                FROM staff
                WHERE email = %s
            """, (email,))

            staff = cursor.fetchone()

            if staff and bcrypt.check_password_hash(
                staff['password_hash'], password
            ):
                session.clear()
                session['staff_id'] = staff['staff_id']
                session['staff_name'] = staff['full_name']

                flash("Staff login successful!", "success")
                return redirect(url_for('staff_dashboard'))

            flash("Invalid email or password.", "error")

        except Exception as error:
            print("STAFF LOGIN ERROR:", error)
            flash("Unable to login.", "error")

        finally:
            cursor.close()
            connection.close()

    return render_template('staff_login.html')


@app.route('/create-staff', methods=['GET', 'POST'])
def create_staff():

    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.", "error")
        return redirect(url_for('admin_dashboard'))

    cursor = connection.cursor(dictionary=True)

    try:
        if request.method == 'POST':

            full_name = request.form.get('full_name', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '')
            department = request.form.get('department', '').strip()
            hostel_id = request.form.get('hostel_id', '').strip()

            if not all([full_name, email, password, department, hostel_id]):
                flash("Please fill all fields.", "error")

            elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                flash("Please enter a valid email address.", "error")

            elif len(password) < 8:
                flash("Password must be at least 8 characters.", "error")

            elif not hostel_id.isdigit() or int(hostel_id) <= 0:
                flash("Please select a valid hostel.", "error")

            else:
                cursor.execute(
                    "SELECT hostel_id FROM hostels WHERE hostel_id = %s",
                    (int(hostel_id),)
                )

                hostel = cursor.fetchone()

                if hostel is None:
                    flash("Please select a valid hostel.", "error")

                else:
                    password_hash = bcrypt.generate_password_hash(
                        password
                    ).decode('utf-8')

                    cursor.execute("""
                        INSERT INTO staff
                        (hostel_id, full_name, email, password_hash, department)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (
                        int(hostel_id),
                        full_name,
                        email,
                        password_hash,
                        department
                    ))

                    connection.commit()

                    flash("Staff account created successfully!", "success")
                    return redirect(url_for('create_staff'))

        cursor.execute("""
            SELECT hostel_id, hostel_name
            FROM hostels
            ORDER BY hostel_name
        """)

        hostels = cursor.fetchall()

        return render_template(
            'create_staff.html',
            hostels=hostels
        )

    except Exception as error:
        connection.rollback()
        print("CREATE STAFF ERROR:", error)
        flash("Unable to create staff account. Check the email or details.", "error")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for('create_staff'))

@app.route('/staff-dashboard')
def staff_dashboard():

    if 'staff_id' not in session:
        return redirect(url_for('staff_login'))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.", "error")
        return redirect(url_for('staff_login'))

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                c.complaint_id,
                c.tracking_code,
                c.title,
                c.description,
                c.priority,
                c.status,
                c.created_at,
                cc.category_name
            FROM complaints c
            JOIN complaint_categories cc
                ON c.category_id = cc.category_id
            WHERE c.staff_id = %s
            ORDER BY c.created_at DESC
        """, (session['staff_id'],))

        complaints = cursor.fetchall()

        return render_template(
            'staff_dashboard.html',
            complaints=complaints
        )

    except Exception as error:
        print("STAFF DASHBOARD ERROR:", error)
        flash("Unable to load dashboard.", "error")
        return redirect(url_for('staff_login'))

    finally:
        cursor.close()
        connection.close()

@app.route('/staff-update-complaint/<int:complaint_id>', methods=['POST'])
def staff_update_complaint(complaint_id):

    if 'staff_id' not in session:
        return redirect(url_for('staff_login'))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.", "error")
        return redirect(url_for('staff_dashboard'))

    cursor = connection.cursor(dictionary=True)

    try:
        new_status = request.form.get('status')
        remarks = request.form.get('remarks', '').strip()

        if len(remarks) > 500:
          flash("Remarks cannot exceed 500 characters.", "error")
          return redirect(url_for('staff_dashboard'))

        allowed_statuses = ['In Progress', 'Resolved']

        if new_status not in allowed_statuses:
            flash("Invalid complaint status.", "error")
            return redirect(url_for('staff_dashboard'))

        cursor.execute("""
            SELECT status
            FROM complaints
            WHERE complaint_id = %s AND staff_id = %s
        """, (complaint_id, session['staff_id']))

        complaint = cursor.fetchone()

        if complaint is None:
            flash("Complaint not found or not assigned to you.", "error")
            return redirect(url_for('staff_dashboard'))

        old_status = complaint['status']

        if old_status == 'Resolved':
          flash("This complaint is already resolved.", "error")
          return redirect(url_for('staff_dashboard'))

        cursor.execute("""
            UPDATE complaints
            SET status = %s
            WHERE complaint_id = %s
        """, (new_status, complaint_id))

        cursor.execute("""
            INSERT INTO complaint_updates
            (complaint_id, updated_by_role, updated_by_id,
             remarks, old_status, new_status)
            VALUES (%s, 'Staff', %s, %s, %s, %s)
        """, (
            complaint_id,
            session['staff_id'],
            remarks,
            old_status,
            new_status
        ))

        connection.commit()

        flash("Complaint status updated successfully!", "success")

    except Exception as error:
        connection.rollback()
        print("STAFF STATUS UPDATE ERROR:", error)
        flash("Unable to update complaint status.", "error")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for('staff_dashboard'))

@app.route('/staff-logout')
def staff_logout():

    session.pop('staff_id', None)
    session.pop('staff_name', None)

    flash("Staff logged out successfully!", "success")

    return redirect(url_for('staff_login'))



# ADMIN DASHBOARD

@app.route('/admin-dashboard')
def admin_dashboard():

    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.", "error")
        return redirect(url_for('admin_login'))

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT COUNT(*) AS total FROM complaints")
        total_complaints = cursor.fetchone()['total']

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM complaints
            WHERE status = 'Pending'
        """)
        pending_complaints = cursor.fetchone()['total']

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM complaints
            WHERE status = 'In Progress'
        """)
        in_progress_complaints = cursor.fetchone()['total']

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM complaints
            WHERE status = 'Resolved'
        """)
        resolved_complaints = cursor.fetchone()['total']

    except Exception as error:
        print("ADMIN DASHBOARD ERROR:", error)
        total_complaints = 0
        pending_complaints = 0
        in_progress_complaints = 0
        resolved_complaints = 0

    finally:
        cursor.close()
        connection.close()

    return render_template(
        'admin_dashboard.html',
        total_complaints=total_complaints,
        pending_complaints=pending_complaints,
        in_progress_complaints=in_progress_complaints,
        resolved_complaints=resolved_complaints
    )

    
# CREATE ADMIN ROUTE
@app.route('/create-admin', methods=['GET', 'POST'])
def create_admin():

    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))

    if request.method == 'POST':

        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        if not full_name or not email or not password:
            flash("Please fill all fields.", "error")
            return render_template('create_admin.html')

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
            return render_template('create_admin.html')

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.", "error")
            return render_template('create_admin.html')

        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT admin_id FROM admins WHERE email = %s",
                (email,)
            )

            existing_admin = cursor.fetchone()

            if existing_admin:
                flash("An admin with this email already exists.", "error")
                return render_template('create_admin.html')

            password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

            cursor.execute("""
                INSERT INTO admins (full_name, email, password_hash)
                VALUES (%s, %s, %s)
            """, (full_name, email, password_hash))

            connection.commit()

            flash("New admin created successfully!", "success")
            return redirect(url_for('create_admin'))

        except Exception as error:
            connection.rollback()
            print("CREATE ADMIN ERROR:", error)
            flash("Something went wrong while creating admin.", "error")

        finally:
            cursor.close()
            connection.close()

    return render_template('create_admin.html')


# ADMIN VIEW ALL COMPLAINTS

@app.route('/admin-complaints')
def admin_complaints():

    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.", "error")
        return redirect(url_for('admin_dashboard'))

    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                c.complaint_id,
                c.tracking_code,
                s.full_name,
                s.enrollment_no,
                cc.category_name,
                c.title,
                c.priority,
                c.status,
                c.created_at,
                c.staff_id
            FROM complaints c
            JOIN students s
                ON c.student_id = s.student_id
            JOIN complaint_categories cc
                ON c.category_id = cc.category_id
            ORDER BY c.created_at DESC
        """

        cursor.execute(query)
        complaints = cursor.fetchall()

        cursor.execute("""
            SELECT staff_id, full_name, department
            FROM staff
            ORDER BY full_name
        """)

        staff_list = cursor.fetchall()

    except Exception as error:
           print("ADMIN COMPLAINTS ERROR:", error)
           flash("Unable to load complaints. Please try again.", "error")
           complaints = []
           staff_list = []

    finally:
        cursor.close()
        connection.close()

    return render_template(
        'admin_complaints.html',
        complaints=complaints,
        staff_list=staff_list
    )

# ADMIN LOGOUT

@app.route('/admin-logout')
def admin_logout():

    session.pop('admin_id', None)

    flash("Admin logged out successfully!", "success")

    return redirect(url_for('admin_login'))

# ADMIN UPDATE COMPLAINT STATUS

@app.route('/update-complaint/<int:complaint_id>', methods=['POST'])
# def update_complaint_status():
def update_complaint_status(complaint_id):

    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.", "error")
        return redirect(url_for('admin_complaints'))

    cursor = connection.cursor(dictionary=True)

    try:
        new_status = request.form.get('status')
        remarks = request.form.get('remarks', '').strip()

        allowed_statuses = [
            'Pending',
            'In Progress',
            'Resolved',
            'Closed'
        ]

        if new_status not in allowed_statuses:
            flash("Invalid complaint status.", "error")
            return redirect(url_for('admin_complaints'))

        cursor.execute(
            "SELECT status FROM complaints WHERE complaint_id = %s",
            (complaint_id,)
        )

        complaint = cursor.fetchone()

        if complaint is None:
            flash("Complaint not found.", "error")
            return redirect(url_for('admin_complaints'))

        old_status = complaint['status']

        cursor.execute(
            """
            UPDATE complaints
            SET status = %s
            WHERE complaint_id = %s
            """,
            (new_status, complaint_id)
        )

        cursor.execute(
            """
            INSERT INTO complaint_updates
            (complaint_id, updated_by_role, updated_by_id,
             remarks, old_status, new_status)
            VALUES (%s, 'Admin', %s, %s, %s, %s)
            """,
            (
                complaint_id,
                session['admin_id'],
                remarks,
                old_status,
                new_status
            )
        )

        connection.commit()

        flash("Complaint status updated successfully!", "success")

    except Exception as error:
        connection.rollback()
        print("STATUS UPDATE ERROR:", error)
        flash("Unable to update complaint status.", "error")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for('admin_complaints'))


@app.route('/complaint-history/<int:complaint_id>')
def complaint_history(complaint_id):

    if 'student_id' not in session:
        return redirect(url_for('login'))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.", "error")
        return redirect(url_for('my_complaints'))

    cursor = connection.cursor(dictionary=True)

    try:
        # Check that this complaint belongs to the logged-in student
        cursor.execute("""
            SELECT complaint_id, tracking_code, title, status, created_at
            FROM complaints
            WHERE complaint_id = %s AND student_id = %s
        """, (complaint_id, session['student_id']))

        complaint = cursor.fetchone()

        if complaint is None:
            flash("Complaint not found.", "error")
            return redirect(url_for('my_complaints'))

        # Fetch complaint status history
        cursor.execute("""
            SELECT updated_by_role, remarks, old_status,
                   new_status, updated_at
            FROM complaint_updates
            WHERE complaint_id = %s
            ORDER BY updated_at DESC
        """, (complaint_id,))

        updates = cursor.fetchall()

        return render_template(
            'complaint_history.html',
            complaint=complaint,
            updates=updates
        )

    except Exception as error:
        print("COMPLAINT HISTORY ERROR:", error)
        flash("Unable to load complaint history.", "error")
        return redirect(url_for('my_complaints'))

    finally:
        cursor.close()
        connection.close()


@app.route('/feedback/<int:complaint_id>', methods=['GET', 'POST'])
def submit_feedback(complaint_id):

    if 'student_id' not in session:
        return redirect(url_for('login'))

    print("LOGGED IN STUDENT ID:", session.get('student_id'))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.", "error")
        return redirect(url_for('my_complaints'))

    cursor = connection.cursor(dictionary=True)

    try:
        # Check complaint ownership and status
        cursor.execute("""
            SELECT complaint_id, tracking_code, title, status
            FROM complaints
            WHERE complaint_id = %s AND student_id = %s
        """, (complaint_id, session['student_id']))

        complaint = cursor.fetchone()

        if complaint is None:
            flash("Complaint not found.", "error")
            return redirect(url_for('my_complaints'))

        if complaint['status'] != 'Resolved':
            flash("Feedback is available only for resolved complaints.", "error")
            return redirect(url_for('my_complaints'))

        # Check whether feedback already exists
        cursor.execute("""
            SELECT feedback_id
            FROM feedback
            WHERE complaint_id = %s
        """, (complaint_id,))

        existing_feedback = cursor.fetchone()

        if existing_feedback:
            flash("You have already submitted feedback.", "error")
            return redirect(url_for('my_complaints'))

        if request.method == 'POST':
            rating = request.form.get('rating')
            comments = request.form.get('comments', '').strip()

            if rating not in ['1', '2', '3', '4', '5']:
                flash("Please select a valid rating.", "error")
                return render_template(
                    'feedback.html', complaint=complaint
                )

            cursor.execute("""
                INSERT INTO feedback
                (complaint_id, student_id, rating, comments)
                VALUES (%s, %s, %s, %s)
            """, (
                complaint_id,
                session['student_id'],
                int(rating),
                comments
            ))

            connection.commit()

            flash("Feedback submitted successfully!", "success")
            return redirect(url_for('my_complaints'))

        return render_template('feedback.html', complaint=complaint)

    except Exception as error:
        connection.rollback()
        print("FEEDBACK ERROR:", error)
        flash("Unable to submit feedback.", "error")
        return redirect(url_for('my_complaints'))

    finally:
        cursor.close()
        connection.close()


# STUDENT LOGOUT
@app.route('/logout')
def logout():

    session.clear()
    flash("You have logged out successfully.", "success")

    return redirect(url_for('login'))

# # RESET ADMIN PASSWORD

# @app.route('/reset-admin-password', methods=['GET', 'POST'])
# def reset_admin_password():

#     message = ""

#     if request.method == 'POST':

#         email = request.form.get('email', '').strip()
#         new_password = request.form.get('new_password', '')

#         if len(new_password) < 8:
#             message = "Password must be at least 8 characters."
#             return render_template('reset_admin_password.html', message=message)

#         connection = get_db_connection()
#         cursor = connection.cursor()

#         try:
#             password_hash = bcrypt.generate_password_hash(
#                 new_password
#             ).decode('utf-8')

#             query = """
#                 UPDATE admins
#                 SET password_hash = %s
#                 WHERE email = %s
#             """

#             cursor.execute(query, (password_hash, email))
#             connection.commit()

#             if cursor.rowcount > 0:
#                 message = "Admin password updated successfully!"
#             else:
#                 message = "Admin email not found."

#         except Exception as error:
#             connection.rollback()
#             print("PASSWORD RESET ERROR:", error)
#             message = "Something went wrong."

#         finally:
#             cursor.close()
#             connection.close()

#     return render_template(
#         'reset_admin_password.html',
#         message=message
#     )


@app.route('/admin-feedback')
def admin_feedback():

    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.", "error")
        return redirect(url_for('admin_dashboard'))

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                f.feedback_id,
                f.rating,
                f.comments,
                s.full_name,
                s.enrollment_no,
                c.tracking_code,
                c.title
                
            FROM feedback f
            JOIN students s ON f.student_id = s.student_id
            JOIN complaints c ON f.complaint_id = c.complaint_id
            ORDER BY f.feedback_id DESC
        """)

        feedbacks = cursor.fetchall()

        return render_template(
            'admin_feedback.html',
            feedbacks=feedbacks
        )

    except Exception as error:
        print("ADMIN FEEDBACK ERROR:", error)
        flash("Unable to load feedback.", "error")
        return redirect(url_for('admin_dashboard'))

    finally:
        cursor.close()
        connection.close()

@app.route('/assign-complaint/<int:complaint_id>', methods=['POST'])
def assign_complaint(complaint_id):

    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))

    staff_id = request.form.get('staff_id', '').strip()

    if not staff_id.isdigit():
        flash("Please select a valid staff member.", "error")
        return redirect(url_for('admin_complaints'))

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.", "error")
        return redirect(url_for('admin_complaints'))

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT staff_id FROM staff WHERE staff_id = %s",
            (staff_id,)
        )
        staff = cursor.fetchone()

        if staff is None:
            flash("Staff member not found.", "error")
            return redirect(url_for('admin_complaints'))

        cursor.execute(
            "SELECT complaint_id FROM complaints WHERE complaint_id = %s",
            (complaint_id,)
        )
        complaint = cursor.fetchone()

        if complaint is None:
            flash("Complaint not found.", "error")
            return redirect(url_for('admin_complaints'))

        cursor.execute("""
            UPDATE complaints
            SET staff_id = %s
            WHERE complaint_id = %s
        """, (staff_id, complaint_id))

        connection.commit()

        flash("Complaint assigned successfully!", "success")

    except Exception as error:
        connection.rollback()
        print("ASSIGN COMPLAINT ERROR:", error)
        flash("Unable to assign complaint.", "error")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for('admin_complaints'))


# AI DASHBOARD
@app.route('/ai-dashboard', methods=['GET', 'POST'])
def ai_dashboard():

    import csv
    import os

    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))

    prediction = None
    complaint_text = ""

    # Load cross-validation results
    def load_metrics(filename):

        file_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'ai',
            'models_expanded',
            filename
        )

        results = []

        try:
            with open(file_path, 'r', newline='', encoding='utf-8-sig') as file:
                reader = csv.DictReader(file)

                for row in reader:
                    row['model_name'] = row['Model'].replace(
                        '_', ' '
                    ).title()

                    results.append(row)

        except FileNotFoundError:
            print("METRICS FILE NOT FOUND:", file_path)

        except Exception as error:
            print("METRICS LOAD ERROR:", error)

        return results

    category_metrics = load_metrics('category_cross_validation.csv')
    priority_metrics = load_metrics('priority_cross_validation.csv')

    if request.method == 'POST':

        complaint_text = request.form.get('complaint', '').strip()

        if not complaint_text:
            flash("Please enter a complaint.", "error")

        else:
            try:
                prediction = predict_complaint(complaint_text)

            except Exception as error:
                print("AI PREDICTION ERROR:", error)
                flash("Unable to generate prediction.", "error")

    return render_template(
        'ai_dashboard.html',
        prediction=prediction,
        complaint_text=complaint_text,
        category_metrics=category_metrics,
        priority_metrics=priority_metrics
    )

# RUN APPLICATION
if __name__ == '__main__':
    import os
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 5000)),
        debug=False
    )
