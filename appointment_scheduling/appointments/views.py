from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from datetime import date

from .models import Appointment, Patient, Doctor, Department
from .forms import (
    AppointmentForm, PatientForm, DoctorForm,
    DepartmentForm, SignUpForm
)
from .aws_utils import trigger_appointment_notification


# ─── Authentication Views ──────────────────────────────────────────────────────

def signup_view(request):
    """Handle user registration."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name}! Your account has been created.')
            return redirect('dashboard')
    else:
        form = SignUpForm()
    return render(request, 'appointments/signup.html', {'form': form})


def login_view(request):
    """Handle user login."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'appointments/login.html')


def logout_view(request):
    """Handle user logout."""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('login')


# ─── Dashboard ──────────────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    """Main dashboard with summary statistics."""
    today = date.today()

    context = {
        'total_appointments': Appointment.objects.count(),
        'today_appointments': Appointment.objects.filter(appointment_date=today).count(),
        'pending_appointments': Appointment.objects.filter(status='PENDING').count(),
        'total_patients': Patient.objects.count(),
        'total_doctors': Doctor.objects.count(),
        'total_departments': Department.objects.filter(is_active=True).count(),
        'recent_appointments': Appointment.objects.select_related(
            'patient', 'doctor', 'department'
        )[:5],
        'upcoming_appointments': Appointment.objects.filter(
            appointment_date__gte=today
        ).exclude(
            status__in=['CANCELLED', 'COMPLETED']
        ).select_related('patient', 'doctor')[:5],
    }
    return render(request, 'appointments/dashboard.html', context)


# ─── Appointment CRUD ──────────────────────────────────────────────────────────

@login_required
def appointment_list(request):
    """List all appointments with filtering."""
    appointments = Appointment.objects.select_related(
        'patient', 'doctor', 'department'
    )

    # Search filter
    search = request.GET.get('search', '')
    if search:
        appointments = appointments.filter(
            Q(patient__first_name__icontains=search) |
            Q(patient__last_name__icontains=search) |
            Q(doctor__first_name__icontains=search) |
            Q(doctor__last_name__icontains=search) |
            Q(reason__icontains=search)
        )

    # Status filter
    status = request.GET.get('status', '')
    if status:
        appointments = appointments.filter(status=status)

    # Date filter
    date_filter = request.GET.get('date', '')
    if date_filter:
        appointments = appointments.filter(appointment_date=date_filter)

    context = {
        'appointments': appointments,
        'search': search,
        'status': status,
        'date_filter': date_filter,
        'status_choices': Appointment.STATUS_CHOICES,
    }
    return render(request, 'appointments/appointment_list.html', context)


@login_required
def appointment_detail(request, pk):
    """View appointment details."""
    appointment = get_object_or_404(
        Appointment.objects.select_related('patient', 'doctor', 'department'),
        pk=pk
    )
    return render(request, 'appointments/appointment_detail.html', {
        'appointment': appointment
    })


@login_required
def appointment_create(request):
    """Create a new appointment."""
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.created_by = request.user
            appointment.save()
            
            # Trigger asynchronous AWS Lambda notification
            trigger_appointment_notification(appointment)
            
            messages.success(request, 'Appointment created successfully!')
            return redirect('appointment_list')
    else:
        form = AppointmentForm()
    return render(request, 'appointments/appointment_form.html', {
        'form': form,
        'title': 'Schedule New Appointment',
        'button_text': 'Schedule Appointment'
    })


@login_required
def appointment_update(request, pk):
    """Update an existing appointment."""
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Appointment updated successfully!')
            return redirect('appointment_detail', pk=pk)
    else:
        form = AppointmentForm(instance=appointment)
    return render(request, 'appointments/appointment_form.html', {
        'form': form,
        'title': 'Update Appointment',
        'button_text': 'Update Appointment',
        'appointment': appointment
    })


@login_required
def appointment_delete(request, pk):
    """Delete an appointment."""
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        appointment.delete()
        messages.success(request, 'Appointment deleted successfully!')
        return redirect('appointment_list')
    return render(request, 'appointments/appointment_confirm_delete.html', {
        'appointment': appointment
    })


# ─── Patient CRUD ──────────────────────────────────────────────────────────────

@login_required
def patient_list(request):
    """List all patients."""
    patients = Patient.objects.all()

    search = request.GET.get('search', '')
    if search:
        patients = patients.filter(
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(email__icontains=search) |
            Q(phone__icontains=search)
        )

    return render(request, 'appointments/patient_list.html', {
        'patients': patients,
        'search': search
    })


@login_required
def patient_detail(request, pk):
    """View patient details and their appointments."""
    patient = get_object_or_404(Patient, pk=pk)
    appointments = patient.appointments.select_related('doctor', 'department')
    return render(request, 'appointments/patient_detail.html', {
        'patient': patient,
        'appointments': appointments
    })


@login_required
def patient_create(request):
    """Create a new patient."""
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Patient registered successfully!')
            return redirect('patient_list')
    else:
        form = PatientForm()
    return render(request, 'appointments/patient_form.html', {
        'form': form,
        'title': 'Register New Patient',
        'button_text': 'Register Patient'
    })


@login_required
def patient_update(request, pk):
    """Update patient information."""
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, 'Patient information updated!')
            return redirect('patient_detail', pk=pk)
    else:
        form = PatientForm(instance=patient)
    return render(request, 'appointments/patient_form.html', {
        'form': form,
        'title': 'Update Patient Info',
        'button_text': 'Update Patient',
        'patient': patient
    })


@login_required
def patient_delete(request, pk):
    """Delete a patient."""
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        patient.delete()
        messages.success(request, 'Patient record deleted.')
        return redirect('patient_list')
    return render(request, 'appointments/patient_confirm_delete.html', {
        'patient': patient
    })


# ─── Doctor CRUD ────────────────────────────────────────────────────────────────

@login_required
def doctor_list(request):
    """List all doctors."""
    doctors = Doctor.objects.select_related('department')

    search = request.GET.get('search', '')
    if search:
        doctors = doctors.filter(
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(specialization__icontains=search) |
            Q(department__name__icontains=search)
        )

    return render(request, 'appointments/doctor_list.html', {
        'doctors': doctors,
        'search': search
    })


@login_required
def doctor_detail(request, pk):
    """View doctor details and their appointments."""
    doctor = get_object_or_404(Doctor.objects.select_related('department'), pk=pk)
    appointments = doctor.appointments.select_related('patient', 'department')
    return render(request, 'appointments/doctor_detail.html', {
        'doctor': doctor,
        'appointments': appointments
    })


@login_required
def doctor_create(request):
    """Add a new doctor."""
    if request.method == 'POST':
        form = DoctorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Doctor added successfully!')
            return redirect('doctor_list')
    else:
        form = DoctorForm()
    return render(request, 'appointments/doctor_form.html', {
        'form': form,
        'title': 'Add New Doctor',
        'button_text': 'Add Doctor'
    })


@login_required
def doctor_update(request, pk):
    """Update doctor information."""
    doctor = get_object_or_404(Doctor, pk=pk)
    if request.method == 'POST':
        form = DoctorForm(request.POST, instance=doctor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Doctor information updated!')
            return redirect('doctor_detail', pk=pk)
    else:
        form = DoctorForm(instance=doctor)
    return render(request, 'appointments/doctor_form.html', {
        'form': form,
        'title': 'Update Doctor Info',
        'button_text': 'Update Doctor',
        'doctor': doctor
    })


@login_required
def doctor_delete(request, pk):
    """Delete a doctor."""
    doctor = get_object_or_404(Doctor, pk=pk)
    if request.method == 'POST':
        doctor.delete()
        messages.success(request, 'Doctor record deleted.')
        return redirect('doctor_list')
    return render(request, 'appointments/doctor_confirm_delete.html', {
        'doctor': doctor
    })


# ─── Department CRUD ───────────────────────────────────────────────────────────

@login_required
def department_list(request):
    """List all departments."""
    departments = Department.objects.annotate(
        doctor_count=Count('doctors'),
        appointment_count=Count('appointments')
    )
    return render(request, 'appointments/department_list.html', {
        'departments': departments
    })


@login_required
def department_create(request):
    """Create a new department."""
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department created successfully!')
            return redirect('department_list')
    else:
        form = DepartmentForm()
    return render(request, 'appointments/department_form.html', {
        'form': form,
        'title': 'Add New Department',
        'button_text': 'Create Department'
    })


@login_required
def department_update(request, pk):
    """Update a department."""
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department updated!')
            return redirect('department_list')
    else:
        form = DepartmentForm(instance=department)
    return render(request, 'appointments/department_form.html', {
        'form': form,
        'title': 'Update Department',
        'button_text': 'Update Department',
        'department': department
    })


@login_required
def department_delete(request, pk):
    """Delete a department."""
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        department.delete()
        messages.success(request, 'Department deleted.')
        return redirect('department_list')
    return render(request, 'appointments/department_confirm_delete.html', {
        'department': department
    })
