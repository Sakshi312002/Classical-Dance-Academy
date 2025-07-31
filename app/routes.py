from flask import Blueprint, render_template, redirect, flash, url_for, session, request, current_app,  make_response, jsonify
from flask_login import login_user, logout_user, login_required , current_user
from app.forms import AdmissionForm, AdminLoginForm, EditClassForm, DanceStyleForm, EditDanceStyleForm, StudentLoginForm, FeedbackForm, AddAdminForm, RequestResetForm, ResetPasswordForm, InstructorForm
from app.models import Admission, db, AdminUser, DanceStyle, Feedback, AuditLog, Instructor
from app import login_manager
from flask_mail import Message
from app import mail, db
import os
from werkzeug.utils import secure_filename
from app.utils import log_action
from io import BytesIO
from datetime import datetime
from xhtml2pdf import pisa



routes_bp = Blueprint('routes_bp', __name__)

# Login Manager

@login_manager.user_loader
def load_user(user_id):
    return AdminUser.query.get(int(user_id))


# SuperAdminLogin ...... AdminLogin 

@routes_bp.route('/admin', methods=['GET', 'POST'])
def admin_login():
    form = AdminLoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data

        user = AdminUser.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)
            session['user_type'] = user.role  

            log_action("Admin logged in")

            flash(f"Welcome, {user.name}!", "success")
            if user.role == 'superadmin':
                return redirect(url_for('routes_bp.superadmin_dashboard'))
            else:
                return redirect(url_for('routes_bp.admin_dashboard'))
        else:
            flash('Invalid username or password', 'danger')

    return render_template('adminlogin.html', form=form)


# AdminDashboard

@routes_bp.route('/admindashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash("Access denied!", "danger")
        return redirect(url_for('routes_bp.admin_login'))
    permissions = current_user.permissions.split(',') if current_user.permissions else []

    return render_template("admindashboard.html",  user=current_user, permissions=permissions)


# SuperAdminDashboard

@routes_bp.route('/superadmin_dashboard')
@login_required
def superadmin_dashboard():
    if current_user.role != 'superadmin':
        flash("Access denied!", "danger")
        return redirect(url_for('routes_bp.admin_login'))

    style_data = (db.session.query(DanceStyle.name, db.func.count(Admission.id)).join(Admission, Admission.style_id == DanceStyle.id).group_by(DanceStyle.name).all())
    style_labels = [s[0] for s in style_data]
    style_counts = [s[1] for s in style_data]

    return render_template("superadmin_dashboard.html", user=current_user, style_labels=style_labels, style_counts=style_counts)


# AddAdmin

@routes_bp.route('/add_admin', methods=['GET', 'POST'])
@login_required
def add_admin():
    form = AddAdminForm()

    if form.validate_on_submit():
        name = form.name.data
        username = form.username.data
        email = form.email.data
        password = form.password.data
        role = form.role.data
        permissions_list = form.permissions.data
        photo_file = request.files['photo']

        filename = None
        if photo_file and photo_file.filename != '':
            filename = secure_filename(photo_file.filename)
            image_folder = os.path.join('static', 'image')
            
            os.makedirs(image_folder, exist_ok=True)
            
            photo_path = os.path.join(image_folder, filename)
            photo_file.save(photo_path)

        new_admin = AdminUser(
            name=name,
            username=username,
            email=email,
            role=role,
            permissions=','.join(permissions_list),
            photo=f"image/{filename}" if filename else None
        )
        new_admin.set_password(password)

        db.session.add(new_admin)
        db.session.commit()

        log_action(f"Superadmin added new admin: {name}")
        flash("Admin added successfully!", "success")
        return redirect(url_for('routes_bp.admin_dashboard'))

    return render_template('add_admin.html', form=form)


#Admin List

@routes_bp.route('/admin_list')
@login_required
def admin_list():
    if current_user.role != 'superadmin':
        flash("Access denied!", "danger")
        return redirect(url_for('routes_bp.admin_dashboard'))

    admins = AdminUser.query.all()
    return render_template('admin_list.html', admins=admins)


#Admin Edit 

@routes_bp.route('/edit_admin/<int:admin_id>', methods=['GET', 'POST'])
@login_required
def edit_admin(admin_id):
    if current_user.role != 'superadmin':
        flash("Access denied!", "danger")
        return redirect(url_for('routes_bp.admin_dashboard'))

    admin = AdminUser.query.get_or_404(admin_id)
    form = AddAdminForm(obj=admin)

    if form.validate_on_submit():
        admin.name = form.name.data
        admin.username = form.username.data
        admin.email = form.email.data
        admin.role = form.role.data
        admin.permissions = ','.join(form.permissions.data)

        photo_file = request.files.get('photo')
        if photo_file and photo_file.filename:
            filename = secure_filename(photo_file.filename)
            photo_path = os.path.join('static/image', filename)
            photo_file.save(photo_path)
            admin.photo = f'image/{filename}'

        if form.password.data:
            admin.set_password(form.password.data)

        db.session.commit()

        log_action(f"Superadmin deleted admin '{admin.name}'")
        flash("Admin updated successfully!", "success")
        return redirect(url_for('routes_bp.admin_list'))

    return render_template('edit_admin.html', form=form, admin=admin)


# Admin Delete

@routes_bp.route('/admindelete/<int:admin_id>', methods=['POST'])
@login_required
def delete_admin(admin_id):
    if current_user.role != 'superadmin':
        flash("Access denied!", "danger")
        return redirect(url_for('routes_bp.admin_dashboard'))

    admin = AdminUser.query.get_or_404(admin_id)
    if admin.role == 'superadmin':
        flash("Cannot delete Superadmin!", "danger")
        return redirect(url_for('routes_bp.admin_list'))

    db.session.delete(admin)
    db.session.commit()

    log_action(f"Superadmin deleted admin '{admin.name}'")

    flash("Admin deleted successfully!", "success")
    return redirect(url_for('routes_bp.admin_list'))


# View admin 

@routes_bp.route('/view_admin/<int:admin_id>')
def view_admin(admin_id):
    admin = AdminUser.query.get_or_404(admin_id)
    return render_template('view_admin.html', admin=admin)


# Class Management ..........ManageClasses

@routes_bp.route('/manage_class')
@login_required
def view_classes():
    classes = Admission.query.all()
    return render_template('manage_class.html', classes=classes)


# Add Classes

@routes_bp.route('/add_class', methods=['GET', 'POST'])
@login_required
def add_class():
    form = AdmissionForm()
    if form.validate_on_submit():
        new_class = Admission(
            student_name="N/A",
            age=0,
            email="N/A",
            contact="N/A",
            style_name=form.style_name.data,
            level=form.level.data,
            schedule=form.schedule.data,
            description=form.description.data,
            day=form.day.data,
            time=form.time.data,
            instructor=form.instructor.data
        )
        db.session.add(new_class)
        db.session.commit()

        log_action(f"Admin added class '{new_class.name}'")
        flash("New class added successfully!", "success")
        return redirect(url_for('routes_bp.view_classes'))
    return render_template('add_class.html', form=form)


# Edit Classes

@routes_bp.route('/edit_class/<int:class_id>', methods=['GET', 'POST'])
@login_required
def edit_class(class_id):
    cls = Admission.query.get_or_404(class_id)
    form = EditClassForm(obj=cls)
    
    form.style_id.choices = [(style.id, style.name) for style in DanceStyle.query.all()]
    form.instructor_id.choices = [(inst.id, inst.name) for inst in Instructor.query.all()]

    if form.validate_on_submit():
        name = f"Class ID {cls.id}"
        form.populate_obj(cls)
        db.session.commit()

        log_action(f"Admin edited class '{name}' ")
        flash('Class updated successfully!', 'success')
        return redirect(url_for('routes_bp.view_classes'))

    return render_template('edit_class.html', form=form)


# Delete Classes

@routes_bp.route('/admin/classes/delete/<int:class_id>')
@login_required
def delete_class(class_id):
    dance_class = Admission.query.get_or_404(class_id)
    class_name = dance_class.class_name
    db.session.delete(dance_class)
    db.session.commit()

    log_action(f"Admin deleted class '{class_name}' ")
    flash("Class deleted successfully!", "success")
    return redirect(url_for('routes_bp.view_classes'))


# Student Management ..... Manage Student

@routes_bp.route('/manage_student')
@login_required
def manage_students():
    students = Admission.query.all()
    return render_template('manage_student.html', students=students)


# Edit Student 

@routes_bp.route('/edit_student/<int:student_id>', methods=['GET', 'POST'])
def edit_student(student_id):
    student = Admission.query.get_or_404(student_id)
    form = AdmissionForm(obj=student)

    form.style_id.choices = [(style.id, style.name) for style in DanceStyle.query.all()]
    form.instructor_id.choices = [(inst.id, inst.name) for inst in Instructor.query.all()]
    
    if form.validate_on_submit():
        old_photo = student.photo
        form.populate_obj(student)
        photo_file = form.photo.data

        if photo_file and photo_file.filename != '':
            filename = secure_filename(photo_file.filename)
            upload_folder = current_app.config['UPLOAD_FOLDER']
            os.makedirs(upload_folder, exist_ok=True)
            photo_path = os.path.join(upload_folder, filename)
            photo_file.save(photo_path)
            student.photo = filename
        else:
            student.photo = old_photo
            
        db.session.commit()

        log_action(f"Admin edited student '{student.student_name}'")
        flash('Student details updated successfully!', 'success')
        return redirect(url_for('routes_bp.manage_students'))

    return render_template('edit_student.html', form=form, student=student)


# Delete Student

@routes_bp.route('/delete/<int:student_id>')
def delete_student(student_id):
    student = Admission.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    
    log_action(f"Admin deleted student ID: {student.id}")
    flash('Student deleted successfully!', 'danger')
    return redirect(url_for('routes_bp.manage_students'))


# Fee Details 

@routes_bp.route('/fee_details')
@login_required
def fee_details():
    students = Admission.query.all()
    return render_template('fee_details.html', students=students)


# Download Fee Receipt

@routes_bp.route('/receipt/<int:student_id>')
@login_required
def download_receipt(student_id):
    student = Admission.query.get_or_404(student_id)

    # Custom receipt number
    receipt_no = f"RCPT-{student.id:04d}"
    current_date = datetime.now().strftime('%d-%m-%Y')

    rendered = render_template(
        'fee_receipt.html',
        student=student,
        receipt_no=receipt_no,
        current_date=current_date
    )

    result = BytesIO()
    pisa.CreatePDF(BytesIO(rendered.encode('utf-8')), dest=result)
    
    response = make_response(result.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=receipt_{student.id}.pdf'
    return response


# View Fee Receipt 

@routes_bp.route('/view_receipt/<int:student_id>')
@login_required
def view_receipt(student_id):
    student = Admission.query.get(student_id)
    
    receipt_no = f"Receipt No: {student.id}"
    current_date = datetime.now().strftime("%d-%m-%Y")

    return render_template('view_receipt.html',student=student,receipt_no=receipt_no,current_date=current_date)


# Student ID Card

@routes_bp.route('/studentid_card/<int:student_id>')
def student_id_card(student_id):
    student = Admission.query.get_or_404(student_id)
    return render_template('studentid_card.html', student=student)


# View Feedback

@routes_bp.route("/view_feedback")
@login_required
def view_feedback():
    feedbacks = Feedback.query.order_by(Feedback.created_at.desc()).all()
    return render_template("view_feedback.html", feedbacks=feedbacks)


# Main , Home , About 


@routes_bp.route('/')
def main():
    classical_images = [
        'ghungroo.jpg',
        'mudra.jpg',
        'g1.jpg',
        't1.jpg',
        'e1.jpg',
        'm1.jpg',
        'temple_dancer.jpg',
        'e2.jpg',
    ]
    return render_template('main.html',  classical_images=classical_images)

@routes_bp.route('/')
def home():
    return render_template('home.html')

@routes_bp.route('/about')
def about():
    return render_template('about.html')


# Contact

@routes_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    form = FeedbackForm()
    if form.validate_on_submit():
        new_feedback = Feedback(
            name=form.name.data,
            email=form.email.data,
            message=form.message.data
        )
        db.session.add(new_feedback)
        db.session.commit()
        flash("Thank you for your feedback!", "success")
        return redirect('/contact')
    return render_template("contact.html", form=form)


# Dance Style

@routes_bp.route('/style')
def dance_style():
    styles = DanceStyle.query.all()
    return render_template('style.html', styles=styles)


# Admin Manage Dance Styles

@routes_bp.route('/manage_style')
def manage_style():
    styles = DanceStyle.query.all()
    return render_template('manage_style.html', styles=styles)


# Admin Add dance style 

@routes_bp.route('/add_style', methods=['GET', 'POST'])
def add_style():
    form = DanceStyleForm()
    if form.validate_on_submit():
        print("Form validated!")  
        new_style = DanceStyle(
            name=form.name.data,
            image_filename=form.image_filename.data,
            description=form.description.data,
            fee=form.fee.data  
        )
        db.session.add(new_style)
        db.session.commit()
        flash('Dance style added successfully!', 'success')
        return redirect(url_for('routes_bp.manage_style'))
    else:
        print("Form errors:", form.errors)  
    return render_template('add_style.html', form=form)


# Edit Style

@routes_bp.route('/edit_style/<int:style_id>', methods=['GET', 'POST'])
def edit_style(style_id):
    style = DanceStyle.query.get_or_404(style_id)
    form = EditDanceStyleForm(obj=style)
    if form.validate_on_submit():
        style.name = form.name.data
        style.image_filename = form.image_filename.data
        style.description = form.description.data
        style.fee = form.fee.data
        db.session.commit()
        flash('Dance style updated!', 'success')
        return redirect(url_for('routes_bp.manage_style'))
    return render_template('edit_style.html', form=form)


# Delete Style

@routes_bp.route('/admin/styles/delete/<int:style_id>')
def delete_style(style_id):
    style = DanceStyle.query.get_or_404(style_id)
    db.session.delete(style)
    db.session.commit()
    flash('Dance style deleted!', 'info')
    return redirect(url_for('routes_bp.manage_style'))


# Join Class ...... Admission 

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

@routes_bp.route('/joinclass', methods=['GET', 'POST'])
def join_class():  
    form = AdmissionForm()

    # Load styles into dropdown
    styles = DanceStyle.query.all()
    form.style_id.choices = [(0, 'Select Style')] + [(style.id, style.name) for style in styles]

    amount_paid = int(form.amount_paid.data) if form.amount_paid.data else 0

    if form.style_id.data:
        instructors = Instructor.query.filter_by(style_id=form.style_id.data).all()
        form.instructor_id.choices = [(i.id, i.name) for i in instructors]
    else:
        form.instructor_id.choices = []

    if form.validate_on_submit():
        photo_filename = None
        if form.photo.data:
            photo = form.photo.data
            photo_filename = secure_filename(photo.filename)
            upload_folder = current_app.config['UPLOAD_FOLDER']
            os.makedirs(upload_folder, exist_ok=True)
            photo.save(os.path.join(upload_folder, photo_filename))

        signature_filename = None
        if form.signature.data:
            signature = form.signature.data
            signature_filename = secure_filename(signature.filename)
            signature_folder = os.path.join(current_app.root_path, 'static', 'image')
            os.makedirs(signature_folder, exist_ok=True)
            signature.save(os.path.join(signature_folder, signature_filename))

        style = DanceStyle.query.get(form.style_id.data)
        instructor = Instructor.query.get(form.instructor_id.data)

        fee = int(form.fee.data) if form.fee.data.isdigit() else 0

        admission = Admission(
            student_name=form.student_name.data,
            dob=form.dob.data,
            email=form.email.data,
            contact=form.contact.data,
            style_id=style.id if style else None,
            instructor_id=instructor.id if instructor else None,
            level=form.level.data,
            schedule=form.schedule.data,
            day=form.day.data,
            time=form.time.data,
            description=form.description.data,
            fee=fee,
            amount_paid=amount_paid,
            payment_method=form.payment_method.data,
            username=form.username.data,
            photo=photo_filename,
            signature=signature_filename
        )
        admission.set_password(form.password.data)

        db.session.add(admission)
        db.session.commit()

        try:
            msg = Message("RhythmWave Admission Confirmation", recipients=[form.email.data])
            msg.body = f"""Dear {form.student_name.data},Congratulations! Your admission to RhythmWave has been confirmed.
            Class Details:- Dance Style: {style.name if style else ''}
                          - Level: {form.level.data}
                          - Schedule: {form.schedule.data} ({form.day.data} at {form.time.data})
                          - Instructor: {instructor.name if instructor else ''}
                          - Amount Paid: ₹{amount_paid}
                          We look forward to seeing you in class! Warm regards, RhythmWave Team"""
            mail.send(msg)
        except Exception as e:
            flash("Admission saved, but failed to send confirmation email.", "warning")
            print(f"Email Error: {e}")
        else:
            flash("Admission successful! A confirmation email has been sent.", "success")

        return redirect(url_for('routes_bp.join_class'))

    return render_template('joinclass.html', form=form, styles=styles)


# Student Login

@routes_bp.route('/student_login', methods=['GET', 'POST'])
def student_login():
    form = StudentLoginForm()
    if form.validate_on_submit():
        user = Admission.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            session['student_id'] = user.id
            session['user_type'] = 'student'
            flash('Login successful', "success")
            return redirect(url_for('routes_bp.student_profile'))
        else:
            flash('Invalid username or password', 'danger')
    return render_template('student_login.html', form=form)


# Student Dashboard

@routes_bp.route('/student_profile')
def student_profile():
    if 'student_id' not in session:
        flash('Please login to view your profile.', 'warning')
        return redirect(url_for('routes_bp.student_login'))
    
    student = Admission.query.get(session['student_id'])
    return render_template('student_profile.html', student=student)


# View Audit Logs

@routes_bp.route('/audit_logs')
@login_required
def view_audit_logs():
    if current_user.role != 'superadmin':
        flash("Access Denied!", "danger")
        return redirect(url_for('routes_bp.superadmin_dashboard'))

    logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).all()
    return render_template("audit_logs.html", logs=logs)


# Student Logout....Admin Logout

@routes_bp.route('/logout')
def logout():
    user_type = session.get('user_type')  

    logout_user()        
    session.clear()    

    if user_type in ['admin', 'superadmin']:
        return redirect(url_for('routes_bp.admin_login'))
    elif user_type == 'student':
        return redirect(url_for('routes_bp.student_login'))
    else:
        return redirect(url_for('routes_bp.home'))  


# Forgot Password - Request reset link

@routes_bp.route('/reset_password', methods=['GET', 'POST'])
def reset_request():
    from_user = request.args.get('from_user', 'admin')  

    form = RequestResetForm()
    if form.validate_on_submit():
        user = AdminUser.query.filter_by(email=form.email.data).first()
        if user:
            send_reset_email(user)
            flash('A reset link has been sent to your email.', 'info')
            return redirect(url_for('routes_bp.admin_login' if from_user == 'admin' else 'routes_bp.student_login'))
        else:
            flash('Email not found.', 'danger')
    return render_template('reset_request.html', form=form, from_user=from_user)


# Set new password

@routes_bp.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_token(token):
    from_user = request.args.get('from_user', 'admin')  # default admin

    user = AdminUser.verify_reset_token(token)
    if not user:
        flash('Invalid or expired token', 'warning')
        return redirect(url_for('routes_bp.reset_request'))

    form = ResetPasswordForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        db.session.commit()
        flash('Your password has been updated!', 'success')
        return redirect(url_for('routes_bp.admin_login'))

    return render_template('reset_token.html', form=form, from_user=from_user)


# Send Email

def send_reset_email(user):
    token = user.get_reset_token()
    msg = Message('Password Reset Request',recipients=[user.email])
    msg.body = f'''To reset your password, click the following link: {url_for('routes_bp.reset_token', token=token, _external=True)} If you did not request this, simply ignore this email.'''
    mail.send(msg)


# Chatbot

@routes_bp.route('/chatbot', methods=['POST'])
def chatbot():
    user_message = request.json.get("message", "").lower().strip()

    # Basic sentence-based rules
    responses = {
        "timings": ["what are the timings", "what time are classes", "when are the classes", "class timings"],
        "fees": ["what is the fee", "what are the fees", "how much is the fee", "fee structure"],
        "batches": ["what are the batch options", "what are the batch times", "batch details", "available batches"],
        "location": ["where are you located", "what is the location", "where is the academy"],
        "styles": ["what styles do you teach", "dance styles available", "which dance forms"]
    }

    if any(phrase in user_message for phrase in responses["timings"]):
        reply = "Our classes run from 7 AM to 7 PM, Monday to Saturday."
    elif any(phrase in user_message for phrase in responses["fees"]):
        reply = "Fees vary by style. Bharatanatyam: ₹1200/month, Kathak: ₹1000/month, Odissi: ₹1000/month, Kuchipudi: ₹1300/month."
    elif any(phrase in user_message for phrase in responses["batches"]):
        reply = "We have beginner and advanced batches in the morning, afternoon, and evening."
    elif any(phrase in user_message for phrase in responses["location"]):
        reply = "We are located near ST Stand Rankala, Kolhapur."
    elif any(phrase in user_message for phrase in responses["styles"]):
        reply = "We offer Bharatanatyam, Kathak, Odissi, and Kuchipudi styles."
    else:
        reply = "Sorry, I didn't understand. Please ask about timings, fees, batches, or styles."

    return jsonify({"reply": reply})


# Fetch Instructor in Admission form 

@routes_bp.route('/get_instructors/<int:style_id>')
def get_instructors(style_id):
    instructors = Instructor.query.filter_by(style_id=style_id).all()
    return jsonify({"instructors": [{"id": instructor.id, "name": instructor.name}for instructor in instructors]})


# Fetch Fee in admission form

@routes_bp.route('/get_fee/<int:style_id>')
def get_fee(style_id):
    style = DanceStyle.query.get(style_id)
    if style:
        return jsonify({'fee': style.fee})
    return jsonify({'fee': None})


# SuperAdmin Add Instructor

@routes_bp.route('/add_instructor', methods=['GET', 'POST'])
def add_instructor():
    form = InstructorForm()

    styles = DanceStyle.query.all()
    form.style_id.choices = [(0, 'Select Style')] + [(style.id, style.name) for style in styles]

    if form.validate_on_submit():
        photo_filename = None  

        if form.photo.data:
            photo_file = form.photo.data
            photo_filename = secure_filename(photo_file.filename)

            upload_folder = current_app.config['UPLOAD_FOLDER']
            os.makedirs(upload_folder, exist_ok=True)  

            photo_path = os.path.join(upload_folder, photo_filename)
            photo_file.save(photo_path)

        instructor = Instructor(
            name=form.name.data,
            specialization=form.specialization.data,
            style_id=form.style_id.data,
            description=form.description.data,
            contact=form.contact.data,
            photo=photo_filename
        )

        db.session.add(instructor)
        db.session.commit()

        flash('Instructor added successfully!', 'success')
        return redirect(url_for('routes_bp.superadmin_dashboard'))

    return render_template('add_instructor.html', form=form)


@routes_bp.route('/instructor')
def instructor():
 instructors = Instructor.query.all()
 return render_template('instructor.html', instructors=instructors)
