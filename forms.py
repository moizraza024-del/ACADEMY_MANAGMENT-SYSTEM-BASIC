from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, TextAreaField, IntegerField, FloatField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Length, EqualTo, ValidationError
from models import Student, Admin

class AdminLoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class StudentLoginForm(FlaskForm):
    roll_number = StringField('Roll Number', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class AdmissionForm(FlaskForm):
    student_name = StringField('Student Name', validators=[DataRequired(), Length(min=3, max=100)])
    father_name = StringField('Father Name', validators=[DataRequired(), Length(min=3, max=100)])
    date_of_birth = StringField('Date of Birth (DD/MM/YYYY)', validators=[DataRequired()])
    religion = StringField('Religion', validators=[DataRequired()])
    gender = SelectField('Gender', choices=[
        ('Male', 'Male'), 
        ('Female', 'Female'), 
        ('Other', 'Other')
    ], validators=[DataRequired()])
    address = TextAreaField('Address', validators=[DataRequired()])
    phone_number = StringField('Phone Number', validators=[DataRequired(), Length(min=10, max=15)])
    school_name = StringField('School Name', validators=[DataRequired()])
    student_class = SelectField('Class', choices=[
        ('9th', '9th'), 
        ('10th', '10th'), 
        ('11th Science', '11th Science'),
        ('11th Arts', '11th Arts'),
        ('12th Science', '12th Science'),
        ('12th Arts', '12th Arts')
    ], validators=[DataRequired()])
    group = SelectField('Group', choices=[
        ('Science', 'Science'), 
        ('Arts', 'Arts')
    ], validators=[DataRequired()])
    admission_date = StringField('Admission Date (DD/MM/YYYY)', validators=[DataRequired()])
    roll_number = StringField('Roll Number', validators=[DataRequired()])
    submit = SubmitField('Submit Admission Form')

    def validate_roll_number(self, roll_number):
        student = Student.query.filter_by(roll_number=roll_number.data).first()
        admission_request = AdmissionRequest.query.filter_by(roll_number=roll_number.data).first()
        if student or admission_request:
            raise ValidationError('This roll number already exists. Please choose a different one.')

    def validate_phone_number(self, phone_number):
        if not phone_number.data.isdigit():
            raise ValidationError('Phone number should contain only digits.')
        if len(phone_number.data) < 10 or len(phone_number.data) > 15:
            raise ValidationError('Phone number should be between 10-15 digits.')

class TestSessionForm(FlaskForm):
    test_name = StringField('Test Name', validators=[DataRequired()])
    test_date = StringField('Test Date (DD/MM/YYYY)', validators=[DataRequired()])
    total_marks = IntegerField('Total Marks', validators=[DataRequired()])
    is_visible = BooleanField('Make Result Visible to Students')
    submit = SubmitField('Create Test Session')

    def validate_total_marks(self, total_marks):
        if total_marks.data <= 0:
            raise ValidationError('Total marks must be greater than 0.')

class GradeSettingForm(FlaskForm):
    grade_name = StringField('Grade (A+, A, B, etc.)', validators=[DataRequired()])
    min_percentage = FloatField('Minimum Percentage', validators=[DataRequired()])
    max_percentage = FloatField('Maximum Percentage', validators=[DataRequired()])
    submit = SubmitField('Add Grade')

    def validate_min_percentage(self, min_percentage):
        if min_percentage.data < 0 or min_percentage.data > 100:
            raise ValidationError('Minimum percentage must be between 0 and 100.')

    def validate_max_percentage(self, max_percentage):
        if max_percentage.data < 0 or max_percentage.data > 100:
            raise ValidationError('Maximum percentage must be between 0 and 100.')
        
        if hasattr(self, 'min_percentage') and max_percentage.data <= self.min_percentage.data:
            raise ValidationError('Maximum percentage must be greater than minimum percentage.')

class AdminUserForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Create Admin User')

    def validate_username(self, username):
        admin = Admin.query.filter_by(username=username.data).first()
        if admin:
            raise ValidationError('This username is already taken. Please choose a different one.')

class MarksEntryForm(FlaskForm):
    test_session = SelectField('Test Session', coerce=int, validators=[DataRequired()])
    student_class = SelectField('Class', choices=[
        ('9th', '9th'), 
        ('10th', '10th'), 
        ('11th Science', '11th Science'),
        ('11th Arts', '11th Arts'),
        ('12th Science', '12th Science'),
        ('12th Arts', '12th Arts')
    ], validators=[DataRequired()])
    submit = SubmitField('Load Students')

class StudentMarksForm(FlaskForm):
    marks_obtained = FloatField('Marks Obtained', validators=[DataRequired()])
    total_marks = FloatField('Total Marks', validators=[DataRequired()])
    submit = SubmitField('Save Marks')

    def validate_marks_obtained(self, marks_obtained):
        if marks_obtained.data < 0:
            raise ValidationError('Marks obtained cannot be negative.')

    def validate_total_marks(self, total_marks):
        if total_marks.data <= 0:
            raise ValidationError('Total marks must be greater than 0.')

class ChangePasswordForm(FlaskForm):
    current_password = PasswordField('Current Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[DataRequired(), Length(min=4)])
    confirm_password = PasswordField('Confirm New Password', validators=[DataRequired(), EqualTo('new_password')])
    submit = SubmitField('Change Password')

class EditStudentForm(FlaskForm):
    student_name = StringField('Student Name', validators=[DataRequired(), Length(min=3, max=100)])
    father_name = StringField('Father Name', validators=[DataRequired(), Length(min=3, max=100)])
    date_of_birth = StringField('Date of Birth (DD/MM/YYYY)', validators=[DataRequired()])
    religion = StringField('Religion', validators=[DataRequired()])
    gender = SelectField('Gender', choices=[
        ('Male', 'Male'), 
        ('Female', 'Female'), 
        ('Other', 'Other')
    ], validators=[DataRequired()])
    address = TextAreaField('Address', validators=[DataRequired()])
    phone_number = StringField('Phone Number', validators=[DataRequired(), Length(min=10, max=15)])
    school_name = StringField('School Name', validators=[DataRequired()])
    student_class = SelectField('Class', choices=[
        ('9th', '9th'), 
        ('10th', '10th'), 
        ('11th Science', '11th Science'),
        ('11th Arts', '11th Arts'),
        ('12th Science', '12th Science'),
        ('12th Arts', '12th Arts')
    ], validators=[DataRequired()])
    group = SelectField('Group', choices=[
        ('Science', 'Science'), 
        ('Arts', 'Arts')
    ], validators=[DataRequired()])
    admission_date = StringField('Admission Date (DD/MM/YYYY)', validators=[DataRequired()])
    submit = SubmitField('Update Student Information')

    def validate_phone_number(self, phone_number):
        if not phone_number.data.isdigit():
            raise ValidationError('Phone number should contain only digits.')
        if len(phone_number.data) < 10 or len(phone_number.data) > 15:
            raise ValidationError('Phone number should be between 10-15 digits.')

class SearchForm(FlaskForm):
    search_query = StringField('Search', validators=[DataRequired()])
    submit = SubmitField('Search')

class FilterForm(FlaskForm):
    class_filter = SelectField('Class', choices=[
        ('', 'All Classes'),
        ('9th', '9th'), 
        ('10th', '10th'), 
        ('11th Science', '11th Science'),
        ('11th Arts', '11th Arts'),
        ('12th Science', '12th Science'),
        ('12th Arts', '12th Arts')
    ])
    group_filter = SelectField('Group', choices=[
        ('', 'All Groups'),
        ('Science', 'Science'), 
        ('Arts', 'Arts')
    ])
    submit = SubmitField('Apply Filters')