from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, SubmitField, SelectField, PasswordField, TextAreaField, FileField, SelectMultipleField, DateField
from wtforms.validators import DataRequired, Email,  InputRequired , Length, NumberRange
from flask_wtf.file import FileAllowed
from wtforms.widgets import ListWidget, CheckboxInput
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Email
from wtforms import PasswordField
from wtforms.validators import Length, EqualTo

# AdmissionForm

class AdmissionForm(FlaskForm):
    student_name = StringField('Full Name', validators=[DataRequired()])
    dob = DateField('Date of Birth', format='%Y-%m-%d', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    contact = StringField('Contact Number', validators=[DataRequired()])
    photo = FileField('Photo', validators=[FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')])
    signature = FileField('Signature', validators=[FileAllowed(['jpg', 'png'])]) 
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=25)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])

    style_id = SelectField("Dance Style", coerce=int, validators=[DataRequired()])
    instructor_id = SelectField("Instructor", coerce=int, validators=[DataRequired()])

    level = SelectField('Level', choices=[
        ('Select level', 'Select level'),
        ('Beginner', 'Beginner'),
        ('Intermediate', 'Intermediate'),
        ('Advanced', 'Advanced'),
    ], validators=[DataRequired()])

    schedule = SelectField('Schedule', choices=[
        ('Select schedule', 'Select schedule'),
        ('Morning', 'Morning'),
        ('Afternoon', 'Afternoon'),
        ('Evening', 'Evening'),
    ], validators=[DataRequired()])

    day = SelectField('Day', choices=[
        ('Select day', 'Select day'),
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
    ], validators=[DataRequired()])

    time = SelectField('Time', choices=[
        ('Select time', 'Select time'),
        ('7:00 AM', '7:00 AM'),
        ('10:00 AM', '10:00 AM'),
        ('2:00 PM', '2:00 PM'),
        ('5:00 PM', '5:00 PM'),
        ('7:00 PM', '7:00 PM'),
    ], validators=[DataRequired()])

    description = SelectField('Description', choices=[
        ('Select description', 'Select description'),
        ('Basic posture and movements', 'Basic posture and movements'),
        ('Rhythm and expression practice', 'Rhythm and expression practice'),
        ('Advanced choreography', 'Advanced choreography')
    ], validators=[DataRequired()])
    
    fee = StringField('Fee', validators=[DataRequired()])  

    amount_paid = IntegerField("Amount Paid", validators=[NumberRange(min=0)])

    payment_method = SelectField('Payment Method', choices=[('Select Payment Method', 'Select Payment Method'),('UPI', 'UPI'), ('Cash', 'Cash'), ('Card', 'Card')], validators=[DataRequired()])

    submit = SubmitField('Join Class')


# EditClassForm

class EditClassForm(FlaskForm):
    style_id = SelectField("Dance Style", coerce=int, validators=[DataRequired()])
    instructor_id = SelectField("Instructor", coerce=int, validators=[DataRequired()])

    level = SelectField('Level', choices=[
        ('Beginner', 'Beginner'),
        ('Intermediate', 'Intermediate'),
        ('Advanced', 'Advanced'),
    ], validators=[DataRequired()])

    schedule = SelectField('Schedule', choices=[
        ('Morning', 'Morning'),
        ('Afternoon', 'Afternoon'),
        ('Evening', 'Evening'),
    ], validators=[DataRequired()])

    day = SelectField('Day', choices=[
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
    ], validators=[DataRequired()])

    time = SelectField('Time', choices=[
        ('7:00 AM', '7:00 AM'),
        ('10:00 AM', '10:00 AM'),
        ('2:00 PM', '2:00 PM'),
        ('5:00 PM', '5:00 PM'),
        ('7:00 PM', '7:00 PM'),
    ], validators=[DataRequired()])

    description = TextAreaField('Description', validators=[DataRequired()])  

    submit = SubmitField('Update')

# DanceStyleForm

class DanceStyleForm(FlaskForm):
    name = StringField('Style Name', validators=[DataRequired()]) 
    image_filename = StringField('Image Filename', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[DataRequired()])
    fee = StringField('Fee', validators=[DataRequired()])
    submit = SubmitField('Add')

#EditDanceStyleForm

class EditDanceStyleForm(FlaskForm):
    name = StringField('Style Name', validators=[DataRequired()])
    image_filename = StringField('Image Filename', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[DataRequired()])
    fee = StringField('Fee', validators=[DataRequired()])
    submit = SubmitField('Update')  

# AdminLoginForm

class AdminLoginForm(FlaskForm):
    username = StringField('Username', validators=[InputRequired()])
    password = PasswordField('Password', validators=[InputRequired()])
    submit = SubmitField("Login")

# AddAdminForm

class AddAdminForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(min=2)])
    username = StringField('Username', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    photo = FileField('Profile Photo', validators=[FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')])
    role = SelectField("Role", choices=[("admin", "Admin"),("superadmin","SuperAdmin")], validators=[DataRequired()])
    permissions = SelectMultipleField(
        'Permissions',
        choices=[
            ('student', 'Student Management'),
            ('class', 'Class Management'),
            ('style', 'Style Management'),
            ('feedback', 'View Feedback')
        ],
        option_widget=CheckboxInput(),
        widget=ListWidget(prefix_label=False)
    )
    submit = SubmitField('Add Admin')


#FeedbackForm / ContactForm

class FeedbackForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    message = TextAreaField('Your Message', validators=[DataRequired()])
    submit = SubmitField('Send')


# StudentLogiForm

class StudentLoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


#Email RequestResetForm

class RequestResetForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    submit = SubmitField('Send Reset Link')


# Email ResetPasswordForm

class ResetPasswordForm(FlaskForm):
    password = PasswordField('New Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Reset Password')

# InstructorForm

class InstructorForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(max=100)])
    photo = FileField('Photo', validators=[FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')])
    specialization = StringField('Specialization', validators=[DataRequired()])  
    style_id = SelectField('Dance Style', coerce=int, validators=[DataRequired()]) 
    description = TextAreaField('Description', validators=[DataRequired(), Length(max=500)])
    contact = StringField('Contact Number', validators=[DataRequired(), Length(max=15)])
    submit = SubmitField('Add')