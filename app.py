from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

from config import Config
from models import db, Admin, Student, AdmissionRequest, Subject, TestSession, Result, GradeSetting
from forms import (
    AdminLoginForm, StudentLoginForm, AdmissionForm, TestSessionForm, 
    GradeSettingForm, AdminUserForm, MarksEntryForm, StudentMarksForm, ChangePasswordForm
)

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'admin_login'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))

# Create tables and default data
with app.app_context():
    db.create_all()
    # Create default admin if not exists
    if not Admin.query.first():
        default_admin = Admin(
            username='admin',
            password=generate_password_hash('admin123')
        )
        db.session.add(default_admin)
        db.session.commit()
    
    # Create default grade settings if not exists
    if not GradeSetting.query.first():
        default_grades = [
            GradeSetting(grade_name='A+', min_percentage=90, max_percentage=100),
            GradeSetting(grade_name='A', min_percentage=80, max_percentage=89.9),
            GradeSetting(grade_name='B', min_percentage=70, max_percentage=79.9),
            GradeSetting(grade_name='C', min_percentage=60, max_percentage=69.9),
            GradeSetting(grade_name='D', min_percentage=50, max_percentage=59.9),
            GradeSetting(grade_name='F', min_percentage=0, max_percentage=49.9),
        ]
        db.session.add_all(default_grades)
        db.session.commit()

# Helper functions
def calculate_grade(percentage):
    grade_setting = GradeSetting.query.filter(
        GradeSetting.min_percentage <= percentage,
        GradeSetting.max_percentage >= percentage
    ).first()
    return grade_setting.grade_name if grade_setting else 'F'

def generate_student_password():
    import random
    return str(random.randint(1000, 9999))

def get_student_subjects(student_id):
    return Subject.query.filter_by(student_id=student_id).all()

def get_existing_marks(student_id, test_session_id, subject_name):
    return Result.query.filter_by(
        student_id=student_id,
        test_session_id=test_session_id,
        subject_name=subject_name
    ).first()

# Main Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/results', methods=['GET', 'POST'])
def results():
    if request.method == 'POST':
        roll_number = request.form.get('roll_number')
        student = Student.query.filter_by(roll_number=roll_number, is_approved=True).first()
        
        if student:
            # Get visible test results
            visible_tests = TestSession.query.filter_by(is_visible=True).all()
            test_results = []
            
            for test in visible_tests:
                results = Result.query.filter_by(student_id=student.id, test_session_id=test.id).all()
                if results:
                    total_obtained = sum([r.marks_obtained for r in results])
                    total_max = sum([r.total_marks for r in results])
                    percentage = (total_obtained / total_max) * 100 if total_max > 0 else 0
                    
                    test_results.append({
                        'test_name': test.test_name,
                        'test_date': test.test_date,
                        'results': results,
                        'total_obtained': total_obtained,
                        'total_max': total_max,
                        'percentage': percentage,
                        'grade': calculate_grade(percentage)
                    })
            
            subjects = get_student_subjects(student.id)
            return render_template('results.html', 
                                 student=student, 
                                 test_results=test_results,
                                 subjects=subjects)
        else:
            flash('Student not found or admission not approved!', 'danger')
    
    return render_template('results.html')

@app.route('/admission', methods=['GET', 'POST'])
def admission():
    form = AdmissionForm()
    if request.method == 'POST':
        # Check if roll number already exists
        roll_number = request.form.get('roll_number')
        existing_request = AdmissionRequest.query.filter_by(roll_number=roll_number).first()
        existing_student = Student.query.filter_by(roll_number=roll_number).first()
        
        if existing_request or existing_student:
            flash('Roll number already exists! Please choose a different one.', 'danger')
            return render_template('admission_form.html', form=form)
        
        # Get subjects from form
        subjects = request.form.getlist('subjects[]')
        valid_subjects = [s.strip() for s in subjects if s.strip()]
        
        # Validate at least 3 subjects
        if len(valid_subjects) < 3:
            flash('Please enter at least 3 subjects!', 'danger')
            return render_template('admission_form.html', form=form)
        
        # Check for duplicate subjects
        if len(valid_subjects) != len(set(valid_subjects)):
            flash('Duplicate subjects found! Please enter unique subject names.', 'danger')
            return render_template('admission_form.html', form=form)
        
        # Create admission request
        admission_request = AdmissionRequest(
            roll_number=roll_number,
            student_name=request.form.get('student_name'),
            father_name=request.form.get('father_name'),
            date_of_birth=request.form.get('date_of_birth'),
            religion=request.form.get('religion'),
            gender=request.form.get('gender'),
            address=request.form.get('address'),
            phone_number=request.form.get('phone_number'),
            school_name=request.form.get('school_name'),
            student_class=request.form.get('student_class'),
            group=request.form.get('group'),
            admission_date=request.form.get('admission_date'),
            password=generate_student_password()
        )
        
        db.session.add(admission_request)
        db.session.flush()  # Get admission request ID without committing
        
        # Add subjects to admission request
        for subject_name in valid_subjects:
            subject = Subject(
                student_id=admission_request.id,
                subject_name=subject_name
            )
            db.session.add(subject)
        
        db.session.commit()
        
        flash('Admission request submitted successfully! Your password is: ' + admission_request.password, 'success')
        return redirect(url_for('index'))
    
    return render_template('admission_form.html', form=form)

# Admin Routes
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if current_user.is_authenticated:
        return redirect(url_for('admin_dashboard'))
    
    form = AdminLoginForm()
    if form.validate_on_submit():
        admin = Admin.query.filter_by(username=form.username.data).first()
        if admin and check_password_hash(admin.password, form.password.data):
            login_user(admin)
            flash('Login successful!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password!', 'danger')
    
    return render_template('admin/login.html', form=form)

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    total_students = Student.query.filter_by(is_approved=True).count()
    total_tests = TestSession.query.count()
    pending_admissions = AdmissionRequest.query.filter_by(status='pending').count()
    
    return render_template('admin/dashboard.html',
                         total_students=total_students,
                         total_tests=total_tests,
                         pending_admissions=pending_admissions)

@app.route('/admin/logout')
@login_required
def admin_logout():
    logout_user()
    flash('You have been logged out!', 'info')
    return redirect(url_for('admin_login'))

# Admin - Admission Management
@app.route('/admin/pending-admissions')
@login_required
def pending_admissions():
    pending_requests = AdmissionRequest.query.filter_by(status='pending').all()
    total_students = Student.query.filter_by(is_approved=True).count()
    
    return render_template('admin/pending_admissions.html',
                         pending_requests=pending_requests,
                         total_students=total_students,
                         approved_requests=0,
                         rejected_requests=0)

@app.route('/admin/approve-admission/<int:request_id>', methods=['POST'])
@login_required
def approve_admission(request_id):
    admission_request = AdmissionRequest.query.get_or_404(request_id)
    
    # Create student record
    student = Student(
        roll_number=admission_request.roll_number,
        student_name=admission_request.student_name,
        father_name=admission_request.father_name,
        date_of_birth=admission_request.date_of_birth,
        religion=admission_request.religion,
        gender=admission_request.gender,
        address=admission_request.address,
        phone_number=admission_request.phone_number,
        school_name=admission_request.school_name,
        student_class=admission_request.student_class,
        group=admission_request.group,
        admission_date=admission_request.admission_date,
        password=admission_request.password,
        is_approved=True
    )
    
    db.session.add(student)
    db.session.flush()  # Get student ID without committing
    
    # Copy subjects from admission request to student
    original_subjects = Subject.query.filter_by(student_id=admission_request.id).all()
    for subject in original_subjects:
        new_subject = Subject(
            student_id=student.id,  # Use the new student's ID
            subject_name=subject.subject_name
        )
        db.session.add(new_subject)
    
    # Update admission request status
    admission_request.status = 'approved'
    db.session.commit()
    
    flash(f'Admission approved for {student.student_name}!', 'success')
    return redirect(url_for('pending_admissions'))

@app.route('/admin/reject-admission/<int:request_id>', methods=['POST'])
@login_required
def reject_admission(request_id):
    admission_request = AdmissionRequest.query.get_or_404(request_id)
    admission_request.status = 'rejected'
    db.session.commit()
    
    flash(f'Admission rejected for {admission_request.student_name}!', 'warning')
    return redirect(url_for('pending_admissions'))

# Admin - Student Management
@app.route('/admin/manage-students')
@login_required
def manage_students():
    students = Student.query.filter_by(is_approved=True).all()
    
    # Statistics
    male_students = len([s for s in students if s.gender == 'Male'])
    female_students = len([s for s in students if s.gender == 'Female'])
    science_students = len([s for s in students if s.group == 'Science'])
    
    return render_template('admin/manage_students.html',
                         students=students,
                         male_students=male_students,
                         female_students=female_students,
                         science_students=science_students)

@app.route('/admin/delete-student/<int:student_id>', methods=['POST'])
@login_required
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    
    # Delete related records
    Subject.query.filter_by(student_id=student_id).delete()
    Result.query.filter_by(student_id=student_id).delete()
    
    db.session.delete(student)
    db.session.commit()
    
    flash(f'Student {student.student_name} deleted successfully!', 'success')
    return redirect(url_for('manage_students'))

# Admin - Test Management
@app.route('/admin/manage-tests')
@login_required
def manage_tests():
    tests = TestSession.query.all()
    visible_tests = len([t for t in tests if t.is_visible])
    hidden_tests = len([t for t in tests if not t.is_visible])
    
    form = TestSessionForm()
    return render_template('admin/manage_tests.html',
                         tests=tests,
                         visible_tests=visible_tests,
                         hidden_tests=hidden_tests,
                         recent_tests=len(tests),
                         form=form)

@app.route('/admin/add-test-session', methods=['POST'])
@login_required
def add_test_session():
    form = TestSessionForm()
    if form.validate_on_submit():
        test_session = TestSession(
            test_name=form.test_name.data,
            test_date=form.test_date.data,
            total_marks=form.total_marks.data,
            is_visible=form.is_visible.data
        )
        db.session.add(test_session)
        db.session.commit()
        flash('Test session created successfully!', 'success')
    else:
        flash('Error creating test session!', 'danger')
    
    return redirect(url_for('manage_tests'))

@app.route('/admin/toggle-test-visibility/<int:test_id>', methods=['POST'])
@login_required
def toggle_test_visibility(test_id):
    test_session = TestSession.query.get_or_404(test_id)
    test_session.is_visible = not test_session.is_visible
    db.session.commit()
    
    status = "visible" if test_session.is_visible else "hidden"
    flash(f'Test "{test_session.test_name}" is now {status}!', 'success')
    return redirect(url_for('manage_tests'))

@app.route('/admin/edit-test-session/<int:test_id>', methods=['POST'])
@login_required
def edit_test_session(test_id):
    test_session = TestSession.query.get_or_404(test_id)
    
    test_session.test_name = request.form.get('test_name')
    test_session.test_date = request.form.get('test_date')
    test_session.total_marks = request.form.get('total_marks')
    test_session.is_visible = 'is_visible' in request.form
    
    db.session.commit()
    flash('Test session updated successfully!', 'success')
    return redirect(url_for('manage_tests'))

@app.route('/admin/delete-test-session/<int:test_id>', methods=['POST'])
@login_required
def delete_test_session(test_id):
    test_session = TestSession.query.get_or_404(test_id)
    
    # Delete related results
    Result.query.filter_by(test_session_id=test_id).delete()
    
    db.session.delete(test_session)
    db.session.commit()
    
    flash('Test session deleted successfully!', 'success')
    return redirect(url_for('manage_tests'))

# Admin - Marks Entry
@app.route('/admin/enter-marks', methods=['GET', 'POST'])
@login_required
def enter_marks():
    form = MarksEntryForm()
    
    # Populate test sessions dropdown
    form.test_session.choices = [(t.id, t.test_name) for t in TestSession.query.all()]
    
    students = []
    selected_test = None
    selected_class = None
    
    if form.validate_on_submit():
        selected_test = TestSession.query.get(form.test_session.data)
        selected_class = form.student_class.data
        
        students = Student.query.filter_by(
            student_class=selected_class,
            is_approved=True
        ).all()
        
        # Add subjects to each student
        for student in students:
            student.subjects = get_student_subjects(student.id)
    
    return render_template('admin/enter_marks.html',
                         form=form,
                         students=students,
                         selected_test=selected_test,
                         selected_class=selected_class,
                         get_existing_marks=get_existing_marks)

@app.route('/admin/save-marks', methods=['POST'])
@login_required
def save_marks():
    test_session_id = request.form.get('test_session_id')
    student_class = request.form.get('student_class')
    
    students = Student.query.filter_by(student_class=student_class, is_approved=True).all()
    
    for student in students:
        subjects = get_student_subjects(student.id)
        
        for i, subject in enumerate(subjects, 1):
            marks_obtained = request.form.get(f'student_{student.id}_obtained_{i}')
            total_marks = request.form.get(f'student_{student.id}_total_{i}')
            
            if marks_obtained and total_marks:
                marks_obtained = float(marks_obtained)
                total_marks = float(total_marks)
                percentage = (marks_obtained / total_marks) * 100 if total_marks > 0 else 0
                grade = calculate_grade(percentage)
                
                # Check if result already exists
                existing_result = get_existing_marks(student.id, test_session_id, subject.subject_name)
                
                if existing_result:
                    # Update existing result
                    existing_result.marks_obtained = marks_obtained
                    existing_result.total_marks = total_marks
                    existing_result.percentage = percentage
                    existing_result.grade = grade
                else:
                    # Create new result
                    result = Result(
                        student_id=student.id,
                        test_session_id=test_session_id,
                        subject_name=subject.subject_name,
                        marks_obtained=marks_obtained,
                        total_marks=total_marks,
                        percentage=percentage,
                        grade=grade
                    )
                    db.session.add(result)
    
    db.session.commit()
    flash('Marks saved successfully!', 'success')
    return redirect(url_for('enter_marks'))

# Admin - Grade Settings
@app.route('/admin/grade-settings')
@login_required
def grade_settings():
    grade_settings = GradeSetting.query.order_by(GradeSetting.min_percentage.desc()).all()
    form = GradeSettingForm()
    return render_template('admin/grade_settings.html',
                         grade_settings=grade_settings,
                         form=form)

@app.route('/admin/add-grade-setting', methods=['POST'])
@login_required
def add_grade_setting():
    form = GradeSettingForm()
    if form.validate_on_submit():
        grade_setting = GradeSetting(
            grade_name=form.grade_name.data,
            min_percentage=form.min_percentage.data,
            max_percentage=form.max_percentage.data
        )
        db.session.add(grade_setting)
        db.session.commit()
        flash('Grade setting added successfully!', 'success')
    else:
        flash('Error adding grade setting!', 'danger')
    
    return redirect(url_for('grade_settings'))

@app.route('/admin/edit-grade-setting/<int:grade_id>', methods=['POST'])
@login_required
def edit_grade_setting(grade_id):
    grade_setting = GradeSetting.query.get_or_404(grade_id)
    
    grade_setting.grade_name = request.form.get('grade_name')
    grade_setting.min_percentage = float(request.form.get('min_percentage'))
    grade_setting.max_percentage = float(request.form.get('max_percentage'))
    
    db.session.commit()
    flash('Grade setting updated successfully!', 'success')
    return redirect(url_for('grade_settings'))

@app.route('/admin/delete-grade-setting/<int:grade_id>', methods=['POST'])
@login_required
def delete_grade_setting(grade_id):
    grade_setting = GradeSetting.query.get_or_404(grade_id)
    db.session.delete(grade_setting)
    db.session.commit()
    
    flash('Grade setting deleted successfully!', 'success')
    return redirect(url_for('grade_settings'))

@app.route('/admin/setup-default-grades', methods=['POST'])
@login_required
def setup_default_grades():
    # Clear existing grades
    GradeSetting.query.delete()
    
    # Add default grades
    default_grades = [
        GradeSetting(grade_name='A+', min_percentage=90, max_percentage=100),
        GradeSetting(grade_name='A', min_percentage=80, max_percentage=89.9),
        GradeSetting(grade_name='B', min_percentage=70, max_percentage=79.9),
        GradeSetting(grade_name='C', min_percentage=60, max_percentage=69.9),
        GradeSetting(grade_name='D', min_percentage=50, max_percentage=59.9),
        GradeSetting(grade_name='F', min_percentage=0, max_percentage=49.9),
    ]
    
    db.session.add_all(default_grades)
    db.session.commit()
    
    flash('Default grade settings restored!', 'success')
    return redirect(url_for('grade_settings'))

# Admin - User Management
@app.route('/admin/manage-users')
@login_required
def manage_users():
    admins = Admin.query.all()
    form = AdminUserForm()
    return render_template('admin/manage_users.html',
                         admins=admins,
                         active_admins=1,
                         recent_admins=len(admins),
                         form=form)

@app.route('/admin/add-admin-user', methods=['POST'])
@login_required
def add_admin_user():
    form = AdminUserForm()
    if form.validate_on_submit():
        admin = Admin(
            username=form.username.data,
            password=generate_password_hash(form.password.data)
        )
        db.session.add(admin)
        db.session.commit()
        flash('Admin user created successfully!', 'success')
    else:
        flash('Error creating admin user!', 'danger')
    
    return redirect(url_for('manage_users'))

@app.route('/admin/change-admin-password/<int:admin_id>', methods=['POST'])
@login_required
def change_admin_password(admin_id):
    admin = Admin.query.get_or_404(admin_id)
    
    current_password = request.form.get('current_password')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')
    
    if not check_password_hash(admin.password, current_password):
        flash('Current password is incorrect!', 'danger')
    elif new_password != confirm_password:
        flash('New passwords do not match!', 'danger')
    elif len(new_password) < 6:
        flash('Password must be at least 6 characters long!', 'danger')
    else:
        admin.password = generate_password_hash(new_password)
        db.session.commit()
        flash('Password changed successfully!', 'success')
    
    return redirect(url_for('manage_users'))

@app.route('/admin/delete-admin-user/<int:admin_id>', methods=['POST'])
@login_required
def delete_admin_user(admin_id):
    if admin_id == current_user.id:
        flash('You cannot delete your own account!', 'danger')
        return redirect(url_for('manage_users'))
    
    admin = Admin.query.get_or_404(admin_id)
    db.session.delete(admin)
    db.session.commit()
    
    flash('Admin user deleted successfully!', 'success')
    return redirect(url_for('manage_users'))

# Student Routes
@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    form = StudentLoginForm()
    if form.validate_on_submit():
        student = Student.query.filter_by(
            roll_number=form.roll_number.data,
            password=form.password.data,
            is_approved=True
        ).first()
        
        if student:
            session['student_id'] = student.id
            flash('Login successful!', 'success')
            return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid roll number or password!', 'danger')
    
    return render_template('student/login.html', form=form)

@app.route('/student/dashboard')
def student_dashboard():
    if 'student_id' not in session:
        return redirect(url_for('student_login'))
    
    student = Student.query.get(session['student_id'])
    
    # Get recent results
    recent_results = []
    visible_tests = TestSession.query.filter_by(is_visible=True).all()
    
    for test in visible_tests:
        results = Result.query.filter_by(student_id=student.id, test_session_id=test.id).all()
        if results:
            total_obtained = sum([r.marks_obtained for r in results])
            total_marks = sum([r.total_marks for r in results])
            percentage = (total_obtained / total_marks) * 100 if total_marks > 0 else 0
            
            recent_results.append({
                'test_name': test.test_name,
                'test_date': test.test_date,
                'total_marks': total_marks,
                'obtained_marks': total_obtained,
                'percentage': percentage,
                'grade': calculate_grade(percentage)
            })
    
    return render_template('student/dashboard.html', 
                         student=student, 
                         recent_results=recent_results[:3])  # Show only 3 recent results

@app.route('/student/profile')
def student_profile():
    if 'student_id' not in session:
        return redirect(url_for('student_login'))
    
    student = Student.query.get(session['student_id'])
    subjects = get_student_subjects(student.id)
    
    # Calculate statistics
    total_tests = TestSession.query.count()
    tests_taken = len(Result.query.filter_by(student_id=student.id).all())
    
    # Get best grade and average
    results = Result.query.filter_by(student_id=student.id).all()
    if results:
        percentages = [r.percentage for r in results]
        average_percentage = sum(percentages) / len(percentages) if percentages else 0
        best_grade = calculate_grade(max(percentages)) if percentages else 'N/A'
    else:
        average_percentage = 0
        best_grade = 'N/A'
    
    return render_template('student/profile.html',
                         student=student,
                         subjects=subjects,
                         total_tests=total_tests,
                         tests_taken=tests_taken,
                         best_grade=best_grade,
                         average_percentage=round(average_percentage, 2))

@app.route('/student/results')
def student_results():
    if 'student_id' not in session:
        return redirect(url_for('student_login'))
    
    student = Student.query.get(session['student_id'])
    
    # Get all visible test results
    test_results = []
    visible_tests = TestSession.query.filter_by(is_visible=True).all()
    
    for test in visible_tests:
        results = Result.query.filter_by(student_id=student.id, test_session_id=test.id).all()
        if results:
            total_obtained = sum([r.marks_obtained for r in results])
            total_marks = sum([r.total_marks for r in results])
            percentage = (total_obtained / total_marks) * 100 if total_marks > 0 else 0
            
            test_results.append({
                'test_name': test.test_name,
                'test_date': test.test_date,
                'total_obtained': total_obtained,
                'total_marks': total_marks,
                'overall_percentage': percentage,
                'overall_grade': calculate_grade(percentage),
                'subjects': [{
                    'subject_name': r.subject_name,
                    'marks_obtained': r.marks_obtained,
                    'total_marks': r.total_marks,
                    'percentage': r.percentage,
                    'grade': r.grade
                } for r in results]
            })
    
    # Calculate statistics
    if test_results:
        percentages = [t['overall_percentage'] for t in test_results]
        average_percentage = sum(percentages) / len(percentages)
        best_grade = calculate_grade(max(percentages))
        position = f"Top {len([p for p in percentages if p > average_percentage]) + 1}"
    else:
        average_percentage = 0
        best_grade = 'N/A'
        position = 'N/A'
    
    return render_template('student/my_results.html',
                         student=student,
                         test_results=test_results,
                         average_percentage=round(average_percentage, 2),
                         best_grade=best_grade,
                         position=position)

@app.route('/student/change-password', methods=['POST'])
def change_student_password():
    if 'student_id' not in session:
        return redirect(url_for('student_login'))
    
    student = Student.query.get(session['student_id'])
    
    current_password = request.form.get('current_password')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')
    
    if current_password != student.password:
        flash('Current password is incorrect!', 'danger')
    elif new_password != confirm_password:
        flash('New passwords do not match!', 'danger')
    elif len(new_password) < 4:
        flash('Password must be at least 4 characters long!', 'danger')
    else:
        student.password = new_password
        db.session.commit()
        flash('Password changed successfully!', 'success')
    
    return redirect(url_for('student_profile'))

@app.route('/student/logout')
def student_logout():
    session.pop('student_id', None)
    flash('You have been logged out!', 'info')
    return redirect(url_for('student_login'))

# Error Handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('500.html'), 500

if __name__ == '__main__':
    app.run(debug=True)