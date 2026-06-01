"""
Management command to seed the database with sample data for demonstration.
"""
from datetime import date, time, timedelta
from django.core.management.base import BaseCommand
from appointments.models import Department, Doctor, Patient, Appointment


class Command(BaseCommand):
    help = 'Seeds the database with sample departments, doctors, patients, and appointments.'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...\n')

        # ── Departments ─────────────────────────────────────────────────
        departments_data = [
            {'name': 'Cardiology', 'description': 'Heart and cardiovascular system care', 'icon': 'bi-heart-pulse'},
            {'name': 'Dermatology', 'description': 'Skin, hair, and nail treatment', 'icon': 'bi-bandaid'},
            {'name': 'Neurology', 'description': 'Brain and nervous system disorders', 'icon': 'bi-lightning'},
            {'name': 'Orthopedics', 'description': 'Bones, joints, and muscle care', 'icon': 'bi-activity'},
            {'name': 'Pediatrics', 'description': 'Healthcare for infants and children', 'icon': 'bi-emoji-smile'},
            {'name': 'General Medicine', 'description': 'Primary healthcare and diagnostics', 'icon': 'bi-hospital'},
        ]

        departments = []
        for d in departments_data:
            dept, created = Department.objects.get_or_create(
                name=d['name'],
                defaults=d
            )
            departments.append(dept)
            if created:
                self.stdout.write(f'  Created department: {dept.name}')

        # ── Doctors ─────────────────────────────────────────────────────
        doctors_data = [
            {'first_name': 'Sarah', 'last_name': 'Johnson', 'email': 'sarah.j@clinic.com', 'phone': '+1234567890', 'department': departments[0], 'specialization': 'Interventional Cardiology'},
            {'first_name': 'James', 'last_name': 'Williams', 'email': 'james.w@clinic.com', 'phone': '+1234567891', 'department': departments[1], 'specialization': 'Cosmetic Dermatology'},
            {'first_name': 'Emily', 'last_name': 'Brown', 'email': 'emily.b@clinic.com', 'phone': '+1234567892', 'department': departments[2], 'specialization': 'Epilepsy & Seizure Disorders'},
            {'first_name': 'Michael', 'last_name': 'Davis', 'email': 'michael.d@clinic.com', 'phone': '+1234567893', 'department': departments[3], 'specialization': 'Sports Medicine'},
            {'first_name': 'Lisa', 'last_name': 'Martinez', 'email': 'lisa.m@clinic.com', 'phone': '+1234567894', 'department': departments[4], 'specialization': 'Neonatal Care'},
            {'first_name': 'Robert', 'last_name': 'Taylor', 'email': 'robert.t@clinic.com', 'phone': '+1234567895', 'department': departments[5], 'specialization': 'Internal Medicine'},
        ]

        doctors = []
        for d in doctors_data:
            doc, created = Doctor.objects.get_or_create(
                email=d['email'],
                defaults=d
            )
            doctors.append(doc)
            if created:
                self.stdout.write(f'  Created doctor: Dr. {doc.first_name} {doc.last_name}')

        # ── Patients ────────────────────────────────────────────────────
        patients_data = [
            {'first_name': 'Alice', 'last_name': 'Cooper', 'email': 'alice.c@email.com', 'phone': '+1987654321', 'gender': 'F', 'date_of_birth': date(1990, 5, 15), 'address': '123 Oak Street, Springfield'},
            {'first_name': 'Bob', 'last_name': 'Henderson', 'email': 'bob.h@email.com', 'phone': '+1987654322', 'gender': 'M', 'date_of_birth': date(1985, 8, 22), 'address': '456 Maple Avenue, Riverside'},
            {'first_name': 'Carol', 'last_name': 'White', 'email': 'carol.w@email.com', 'phone': '+1987654323', 'gender': 'F', 'date_of_birth': date(1978, 12, 3), 'address': '789 Pine Road, Lakewood'},
            {'first_name': 'David', 'last_name': 'King', 'email': 'david.k@email.com', 'phone': '+1987654324', 'gender': 'M', 'date_of_birth': date(2000, 3, 10), 'address': '321 Elm Boulevard, Fairview'},
            {'first_name': 'Emma', 'last_name': 'Garcia', 'email': 'emma.g@email.com', 'phone': '+1987654325', 'gender': 'F', 'date_of_birth': date(1995, 7, 28), 'address': '654 Birch Lane, Greenville'},
        ]

        patients = []
        for p in patients_data:
            pat, created = Patient.objects.get_or_create(
                email=p['email'],
                defaults=p
            )
            patients.append(pat)
            if created:
                self.stdout.write(f'  Created patient: {pat.first_name} {pat.last_name}')

        # ── Appointments ────────────────────────────────────────────────
        today = date.today()
        appointments_data = [
            {'patient': patients[0], 'doctor': doctors[0], 'department': departments[0], 'appointment_date': today + timedelta(days=1), 'appointment_time': time(9, 0), 'status': 'CONFIRMED', 'reason': 'Routine cardiac check-up'},
            {'patient': patients[1], 'doctor': doctors[1], 'department': departments[1], 'appointment_date': today + timedelta(days=1), 'appointment_time': time(10, 30), 'status': 'PENDING', 'reason': 'Skin rash examination'},
            {'patient': patients[2], 'doctor': doctors[2], 'department': departments[2], 'appointment_date': today + timedelta(days=2), 'appointment_time': time(11, 0), 'status': 'CONFIRMED', 'reason': 'Migraine follow-up'},
            {'patient': patients[3], 'doctor': doctors[3], 'department': departments[3], 'appointment_date': today + timedelta(days=3), 'appointment_time': time(14, 0), 'status': 'PENDING', 'reason': 'Knee injury assessment'},
            {'patient': patients[4], 'doctor': doctors[4], 'department': departments[4], 'appointment_date': today, 'appointment_time': time(9, 30), 'status': 'COMPLETED', 'reason': 'Annual wellness exam'},
            {'patient': patients[0], 'doctor': doctors[5], 'department': departments[5], 'appointment_date': today - timedelta(days=2), 'appointment_time': time(15, 0), 'status': 'COMPLETED', 'reason': 'General health check-up'},
            {'patient': patients[1], 'doctor': doctors[0], 'department': departments[0], 'appointment_date': today + timedelta(days=5), 'appointment_time': time(16, 0), 'status': 'PENDING', 'reason': 'Blood pressure monitoring'},
            {'patient': patients[2], 'doctor': doctors[5], 'department': departments[5], 'appointment_date': today - timedelta(days=5), 'appointment_time': time(10, 0), 'status': 'CANCELLED', 'reason': 'Flu symptoms'},
        ]

        for a in appointments_data:
            apt, created = Appointment.objects.get_or_create(
                doctor=a['doctor'],
                appointment_date=a['appointment_date'],
                appointment_time=a['appointment_time'],
                defaults=a
            )
            if created:
                self.stdout.write(f'  Created appointment: {apt.patient} with {apt.doctor} on {apt.appointment_date}')

        self.stdout.write(self.style.SUCCESS('\nDatabase seeded successfully!'))
