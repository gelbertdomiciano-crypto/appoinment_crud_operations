from django.contrib import admin
from .models import Department, Doctor, Patient, Appointment


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name',)


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'department', 'specialization', 'is_available')
    list_filter = ('department', 'is_available')
    search_fields = ('first_name', 'last_name', 'email', 'specialization')


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'phone', 'gender', 'date_of_birth')
    list_filter = ('gender',)
    search_fields = ('first_name', 'last_name', 'email', 'phone')


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        'patient', 'doctor', 'department',
        'appointment_date', 'appointment_time', 'status'
    )
    list_filter = ('status', 'department', 'appointment_date')
    search_fields = (
        'patient__first_name', 'patient__last_name',
        'doctor__first_name', 'doctor__last_name',
        'reason'
    )
    date_hierarchy = 'appointment_date'
