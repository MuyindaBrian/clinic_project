from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Q
from .models import User, DoctorProfile, DoctorSchedule, Appointment, MedicalRecord, ContactMessage
from .forms import (PatientRegistrationForm, LoginForm, AppointmentForm,
                    AppointmentStatusForm, MedicalRecordForm, ContactForm,
                    DoctorScheduleForm, UserProfileForm)


def home(request):
    doctors = DoctorProfile.objects.filter(is_available=True).select_related('user')[:6]
    total_patients = User.objects.filter(role='patient').count()
    total_doctors = DoctorProfile.objects.count()
    total_appointments = Appointment.objects.count()
    return render(request, 'home.html', {
        'doctors': doctors,
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'total_appointments': total_appointments,
    })


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name}! Your account has been created.')
            return redirect('dashboard')
    else:
        form = PatientRegistrationForm()
    return render(request, 'register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            return redirect('dashboard')
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form})


@login_required
def user_logout(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@login_required
def dashboard(request):
    user = request.user
    if user.is_admin_user():
        return redirect('admin_dashboard')
    elif user.role == 'doctor':
        return redirect('doctor_dashboard')
    else:
        upcoming = Appointment.objects.filter(
            patient=user,
            status__in=['pending', 'approved'],
            appointment_date__gte=timezone.now().date()
        ).select_related('doctor__user').order_by('appointment_date')[:5]
        recent_records = MedicalRecord.objects.filter(patient=user).select_related('doctor__user')[:3]
        return render(request, 'patient_dashboard.html', {
            'upcoming_appointments': upcoming,
            'recent_records': recent_records,
        })


@login_required
def doctor_dashboard(request):
    if request.user.role != 'doctor':
        return redirect('dashboard')
    try:
        doctor = request.user.doctor_profile
    except DoctorProfile.DoesNotExist:
        messages.error(request, 'Doctor profile not found.')
        return redirect('home')
    today = timezone.now().date()
    today_appointments = Appointment.objects.filter(
        doctor=doctor, appointment_date=today
    ).select_related('patient').order_by('appointment_time')
    pending = Appointment.objects.filter(doctor=doctor, status='pending').count()
    total = Appointment.objects.filter(doctor=doctor).count()
    schedules = DoctorSchedule.objects.filter(doctor=doctor, is_active=True)
    return render(request, 'doctor_dashboard.html', {
        'doctor': doctor,
        'today_appointments': today_appointments,
        'pending_count': pending,
        'total_appointments': total,
        'schedules': schedules,
    })


@login_required
def admin_dashboard(request):
    if not request.user.is_admin_user():
        return redirect('dashboard')
    total_patients = User.objects.filter(role='patient').count()
    total_doctors = DoctorProfile.objects.count()
    total_appointments = Appointment.objects.count()
    pending = Appointment.objects.filter(status='pending').count()
    unread_messages = ContactMessage.objects.filter(is_read=False).count()
    recent_appointments = Appointment.objects.select_related('patient', 'doctor__user').order_by('-created_at')[:10]
    recent_messages = ContactMessage.objects.filter(is_read=False)[:5]
    return render(request, 'admin_dashboard.html', {
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'total_appointments': total_appointments,
        'pending_appointments': pending,
        'unread_messages': unread_messages,
        'recent_appointments': recent_appointments,
        'recent_messages': recent_messages,
    })


@login_required
def book_appointment(request):
    if request.user.role != 'patient':
        messages.error(request, 'Only patients can book appointments.')
        return redirect('dashboard')
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appt = form.save(commit=False)
            appt.patient = request.user
            appt.save()
            messages.success(request, 'Appointment booked successfully! Awaiting approval.')
            return redirect('my_appointments')
    else:
        form = AppointmentForm()
    doctors = DoctorProfile.objects.filter(is_available=True).select_related('user')
    return render(request, 'book_appointment.html', {'form': form, 'doctors': doctors})


@login_required
def my_appointments(request):
    if request.user.role == 'doctor':
        try:
            doctor = request.user.doctor_profile
            appts = Appointment.objects.filter(doctor=doctor).select_related('patient').order_by('-appointment_date')
        except DoctorProfile.DoesNotExist:
            appts = Appointment.objects.none()
    else:
        appts = Appointment.objects.filter(patient=request.user).select_related('doctor__user').order_by('-appointment_date')
    return render(request, 'appointments_list.html', {'appointments': appts})


@login_required
def appointment_detail(request, pk):
    appt = get_object_or_404(Appointment, pk=pk)
    if request.user != appt.patient and not request.user.is_admin_user():
        try:
            if request.user.doctor_profile != appt.doctor:
                messages.error(request, 'Access denied.')
                return redirect('dashboard')
        except DoctorProfile.DoesNotExist:
            messages.error(request, 'Access denied.')
            return redirect('dashboard')
    return render(request, 'appointment_detail.html', {'appointment': appt})


@login_required
def update_appointment_status(request, pk):
    appt = get_object_or_404(Appointment, pk=pk)
    can_update = request.user.is_admin_user()
    if not can_update:
        try:
            if request.user.doctor_profile == appt.doctor:
                can_update = True
        except DoctorProfile.DoesNotExist:
            pass
    if not can_update:
        messages.error(request, 'Permission denied.')
        return redirect('dashboard')
    if request.method == 'POST':
        form = AppointmentStatusForm(request.POST, instance=appt)
        if form.is_valid():
            form.save()
            messages.success(request, f'Appointment status updated to {appt.get_status_display()}.')
            return redirect('my_appointments')
    else:
        form = AppointmentStatusForm(instance=appt)
    return render(request, 'update_appointment.html', {'form': form, 'appointment': appt})


@login_required
def cancel_appointment(request, pk):
    appt = get_object_or_404(Appointment, pk=pk)
    if request.user != appt.patient and not request.user.is_admin_user():
        messages.error(request, 'Permission denied.')
        return redirect('dashboard')
    if appt.status not in ['pending', 'approved']:
        messages.error(request, 'This appointment cannot be cancelled.')
        return redirect('my_appointments')
    appt.status = 'cancelled'
    appt.save()
    messages.success(request, 'Appointment cancelled successfully.')
    return redirect('my_appointments')


@login_required
def doctor_schedule(request):
    doctors = DoctorProfile.objects.filter(is_available=True).select_related('user').prefetch_related('schedules')
    selected_doctor = None
    schedules = []
    doctor_id = request.GET.get('doctor')
    if doctor_id:
        selected_doctor = get_object_or_404(DoctorProfile, pk=doctor_id)
        schedules = DoctorSchedule.objects.filter(doctor=selected_doctor, is_active=True).order_by('day_of_week')
    return render(request, 'doctor_schedule.html', {
        'doctors': doctors,
        'selected_doctor': selected_doctor,
        'schedules': schedules,
    })


@login_required
def medical_history(request):
    if request.user.role == 'patient':
        records = MedicalRecord.objects.filter(patient=request.user).select_related('doctor__user').order_by('-date')
        return render(request, 'medical_history.html', {'records': records})
    elif request.user.role == 'doctor':
        try:
            doctor = request.user.doctor_profile
            patients = User.objects.filter(
                appointments__doctor=doctor, role='patient'
            ).distinct()
            patient_id = request.GET.get('patient')
            records = []
            selected_patient = None
            if patient_id:
                selected_patient = get_object_or_404(User, pk=patient_id)
                records = MedicalRecord.objects.filter(
                    patient=selected_patient, doctor=doctor
                ).order_by('-date')
            return render(request, 'medical_history_doctor.html', {
                'patients': patients,
                'selected_patient': selected_patient,
                'records': records,
            })
        except DoctorProfile.DoesNotExist:
            pass
    return redirect('dashboard')


@login_required
def add_medical_record(request, appointment_id):
    appt = get_object_or_404(Appointment, pk=appointment_id)
    if request.user.role != 'doctor':
        messages.error(request, 'Only doctors can add medical records.')
        return redirect('dashboard')
    try:
        doctor = request.user.doctor_profile
        if appt.doctor != doctor:
            messages.error(request, 'Access denied.')
            return redirect('dashboard')
    except DoctorProfile.DoesNotExist:
        return redirect('dashboard')
    if request.method == 'POST':
        form = MedicalRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.patient = appt.patient
            record.doctor = doctor
            record.appointment = appt
            record.save()
            appt.status = 'completed'
            appt.save()
            messages.success(request, 'Medical record added successfully.')
            return redirect('doctor_dashboard')
    else:
        form = MedicalRecordForm()
    return render(request, 'add_medical_record.html', {'form': form, 'appointment': appt})


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your message has been sent! We will get back to you soon.')
            return redirect('contact')
    else:
        form = ContactForm()
    return render(request, 'contact.html', {'form': form})


@login_required
def profile(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, 'profile.html', {'form': form})


@login_required
def manage_messages(request):
    if not request.user.is_admin_user():
        return redirect('dashboard')
    msgs = ContactMessage.objects.all().order_by('-created_at')
    return render(request, 'manage_messages.html', {'messages_list': msgs})


@login_required
def mark_message_read(request, pk):
    if not request.user.is_admin_user():
        return redirect('dashboard')
    msg = get_object_or_404(ContactMessage, pk=pk)
    msg.is_read = True
    msg.save()
    return redirect('manage_messages')


@login_required
def manage_users(request):
    if not request.user.is_admin_user():
        return redirect('dashboard')
    patients = User.objects.filter(role='patient').order_by('-date_joined')
    doctors = User.objects.filter(role='doctor').select_related('doctor_profile').order_by('-date_joined')
    return render(request, 'manage_users.html', {'patients': patients, 'doctors': doctors})


@login_required
def all_appointments_admin(request):
    if not request.user.is_admin_user():
        return redirect('dashboard')
    status_filter = request.GET.get('status', '')
    appts = Appointment.objects.select_related('patient', 'doctor__user').order_by('-created_at')
    if status_filter:
        appts = appts.filter(status=status_filter)
    return render(request, 'all_appointments.html', {
        'appointments': appts,
        'status_filter': status_filter,
    })


def doctors_list(request):
    doctors = DoctorProfile.objects.filter(is_available=True).select_related('user').prefetch_related('schedules')
    specialization = request.GET.get('specialization', '')
    if specialization:
        doctors = doctors.filter(specialization=specialization)
    return render(request, 'doctors_list.html', {
        'doctors': doctors,
        'specializations': DoctorProfile.SPECIALIZATION_CHOICES,
        'selected_specialization': specialization,
    })
