from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.exceptions import ValidationError
from datetime import date, time, timedelta

from .models import Department, Doctor, Patient, Appointment


# ─── Helper: create test data ──────────────────────────────────────────────────

def create_department(name='Cardiology'):
    return Department.objects.create(name=name, description='Heart specialists')


def create_doctor(department, first='John', last='Smith', email='john.smith@medibook.com'):
    return Doctor.objects.create(
        first_name=first,
        last_name=last,
        email=email,
        department=department,
        specialization='Cardiology',
        is_available=True
    )


def create_patient(first='Alice', last='Cooper', email='alice.cooper@email.com'):
    return Patient.objects.create(
        first_name=first,
        last_name=last,
        email=email,
        phone='+447123456789',
        date_of_birth=date(1990, 5, 15),
        gender='F'
    )


def create_appointment(patient, doctor, department,
                       appt_date=None, appt_time=None, status='PENDING'):
    if appt_date is None:
        appt_date = date.today() + timedelta(days=1)
    if appt_time is None:
        appt_time = time(10, 0)
    return Appointment.objects.create(
        patient=patient,
        doctor=doctor,
        department=department,
        appointment_date=appt_date,
        appointment_time=appt_time,
        status=status,
        reason='Routine check-up'
    )


# ─── Department Model Tests ────────────────────────────────────────────────────

class DepartmentModelTest(TestCase):

    def test_department_creation(self):
        dept = create_department('Neurology')
        self.assertEqual(dept.name, 'Neurology')
        self.assertTrue(dept.is_active)

    def test_department_str(self):
        dept = create_department('Paediatrics')
        self.assertEqual(str(dept), 'Paediatrics')

    def test_department_default_icon(self):
        dept = create_department('Orthopaedics')
        self.assertEqual(dept.icon, 'bi-building')

    def test_department_ordering(self):
        create_department('Neurology')
        create_department('Cardiology')
        create_department('Dermatology')
        names = list(Department.objects.values_list('name', flat=True))
        self.assertEqual(names, sorted(names))

    def test_department_name_unique(self):
        create_department('Cardiology')
        with self.assertRaises(Exception):
            create_department('Cardiology')


# ─── Doctor Model Tests ────────────────────────────────────────────────────────

class DoctorModelTest(TestCase):

    def setUp(self):
        self.dept = create_department()

    def test_doctor_creation(self):
        doctor = create_doctor(self.dept)
        self.assertEqual(doctor.first_name, 'John')
        self.assertEqual(doctor.last_name, 'Smith')
        self.assertTrue(doctor.is_available)

    def test_doctor_str(self):
        doctor = create_doctor(self.dept, first='Jane', last='Doe',
                               email='jane.doe@medibook.com')
        self.assertEqual(str(doctor), 'Dr. Jane Doe')

    def test_doctor_full_name_property(self):
        doctor = create_doctor(self.dept, first='Robert', last='Taylor',
                               email='r.taylor@medibook.com')
        self.assertEqual(doctor.full_name, 'Dr. Robert Taylor')

    def test_doctor_department_relationship(self):
        doctor = create_doctor(self.dept)
        self.assertEqual(doctor.department.name, 'Cardiology')

    def test_doctor_email_unique(self):
        create_doctor(self.dept, email='unique@medibook.com')
        with self.assertRaises(Exception):
            create_doctor(self.dept, first='Other', last='Person',
                          email='unique@medibook.com')


# ─── Patient Model Tests ───────────────────────────────────────────────────────

class PatientModelTest(TestCase):

    def test_patient_creation(self):
        patient = create_patient()
        self.assertEqual(patient.first_name, 'Alice')
        self.assertEqual(patient.gender, 'F')

    def test_patient_str(self):
        patient = create_patient(first='Bob', last='Henderson',
                                 email='bob@email.com')
        self.assertEqual(str(patient), 'Bob Henderson')

    def test_patient_full_name_property(self):
        patient = create_patient(first='Carol', last='White',
                                 email='carol@email.com')
        self.assertEqual(patient.full_name, 'Carol White')

    def test_patient_email_unique(self):
        create_patient(email='same@email.com')
        with self.assertRaises(Exception):
            create_patient(first='Other', last='Person', email='same@email.com')

    def test_patient_gender_choices(self):
        patient_m = create_patient(first='David', last='King',
                                   email='david@email.com')
        patient_m.gender = 'M'
        patient_m.save()
        self.assertEqual(patient_m.gender, 'M')


# ─── Appointment Model Tests ───────────────────────────────────────────────────

class AppointmentModelTest(TestCase):

    def setUp(self):
        self.dept = create_department()
        self.doctor = create_doctor(self.dept)
        self.patient = create_patient()

    def test_appointment_creation(self):
        appt = create_appointment(self.patient, self.doctor, self.dept)
        self.assertEqual(appt.status, 'PENDING')
        self.assertEqual(appt.patient.first_name, 'Alice')
        self.assertEqual(appt.doctor.first_name, 'John')

    def test_appointment_str(self):
        appt = create_appointment(self.patient, self.doctor, self.dept,
                                  appt_date=date(2026, 6, 10),
                                  appt_time=time(14, 30))
        self.assertIn('Alice Cooper', str(appt))
        self.assertIn('Dr. John Smith', str(appt))

    def test_appointment_status_badge_pending(self):
        appt = create_appointment(self.patient, self.doctor, self.dept,
                                  status='PENDING')
        self.assertIn('warning', appt.status_badge_class)

    def test_appointment_status_badge_confirmed(self):
        appt = create_appointment(self.patient, self.doctor, self.dept,
                                  status='CONFIRMED')
        self.assertIn('primary', appt.status_badge_class)

    def test_appointment_status_badge_completed(self):
        appt = create_appointment(self.patient, self.doctor, self.dept,
                                  status='COMPLETED')
        self.assertIn('success', appt.status_badge_class)

    def test_appointment_status_badge_cancelled(self):
        appt = create_appointment(self.patient, self.doctor, self.dept,
                                  status='CANCELLED')
        self.assertIn('danger', appt.status_badge_class)

    def test_appointment_conflict_unique_together(self):
        """Same doctor cannot have two appointments at the same date and time."""
        appt_date = date.today() + timedelta(days=2)
        appt_time = time(11, 0)
        create_appointment(self.patient, self.doctor, self.dept,
                           appt_date=appt_date, appt_time=appt_time)
        patient2 = create_patient(first='Bob', last='Henderson',
                                  email='bob@email.com')
        with self.assertRaises(Exception):
            create_appointment(patient2, self.doctor, self.dept,
                               appt_date=appt_date, appt_time=appt_time)

    def test_appointment_different_times_same_doctor(self):
        """Same doctor can have appointments at different times on the same day."""
        appt_date = date.today() + timedelta(days=3)
        patient2 = create_patient(first='Bob', last='Henderson',
                                  email='bob@email.com')
        a1 = create_appointment(self.patient, self.doctor, self.dept,
                                appt_date=appt_date, appt_time=time(9, 0))
        a2 = create_appointment(patient2, self.doctor, self.dept,
                                appt_date=appt_date, appt_time=time(10, 0))
        self.assertNotEqual(a1.appointment_time, a2.appointment_time)


# ─── Authentication View Tests ─────────────────────────────────────────────────

class AuthViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='teststaff',
            password='TestPass123!',
            first_name='Test',
            last_name='Staff'
        )

    def test_login_page_loads(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)

    def test_login_with_valid_credentials(self):
        response = self.client.post(reverse('login'), {
            'username': 'teststaff',
            'password': 'TestPass123!'
        })
        self.assertRedirects(response, reverse('dashboard'))

    def test_login_with_invalid_credentials(self):
        response = self.client.post(reverse('login'), {
            'username': 'teststaff',
            'password': 'wrongpassword'
        })
        self.assertEqual(response.status_code, 200)

    def test_logout_redirects_to_login(self):
        self.client.login(username='teststaff', password='TestPass123!')
        response = self.client.get(reverse('logout'))
        self.assertRedirects(response, reverse('login'))

    def test_signup_page_loads(self):
        response = self.client.get(reverse('signup'))
        self.assertEqual(response.status_code, 200)


# ─── Dashboard View Tests ──────────────────────────────────────────────────────

class DashboardViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='staffuser',
            password='StaffPass123!'
        )
        self.client.login(username='staffuser', password='StaffPass123!')

    def test_dashboard_loads_for_authenticated_user(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_redirects_unauthenticated(self):
        self.client.logout()
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_dashboard_contains_stats(self):
        response = self.client.get(reverse('dashboard'))
        self.assertIn('total_appointments', response.context)
        self.assertIn('total_patients', response.context)
        self.assertIn('total_doctors', response.context)
        self.assertIn('total_departments', response.context)


# ─── Patient CRUD View Tests ───────────────────────────────────────────────────

class PatientViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='staffuser',
            password='StaffPass123!'
        )
        self.client.login(username='staffuser', password='StaffPass123!')
        self.patient = create_patient()

    def test_patient_list_loads(self):
        response = self.client.get(reverse('patient_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Alice Cooper')

    def test_patient_detail_loads(self):
        response = self.client.get(
            reverse('patient_detail', kwargs={'pk': self.patient.pk})
        )
        self.assertEqual(response.status_code, 200)

    def test_patient_create(self):
        response = self.client.post(reverse('patient_create'), {
            'first_name': 'Emma',
            'last_name': 'Garcia',
            'email': 'emma.garcia@email.com',
            'phone': '+447987654321',
            'date_of_birth': '1995-07-28',
            'gender': 'F',
            'address': '10 Example Street, London'
        })
        self.assertRedirects(response, reverse('patient_list'))
        self.assertTrue(Patient.objects.filter(email='emma.garcia@email.com').exists())

    def test_patient_update(self):
        response = self.client.post(
            reverse('patient_update', kwargs={'pk': self.patient.pk}),
            {
                'first_name': 'Alice',
                'last_name': 'Cooper-Updated',
                'email': 'alice.cooper@email.com',
                'phone': '+447123456789',
                'date_of_birth': '1990-05-15',
                'gender': 'F',
                'address': 'Updated Address'
            }
        )
        self.patient.refresh_from_db()
        self.assertEqual(self.patient.last_name, 'Cooper-Updated')

    def test_patient_delete(self):
        response = self.client.post(
            reverse('patient_delete', kwargs={'pk': self.patient.pk})
        )
        self.assertRedirects(response, reverse('patient_list'))
        self.assertFalse(Patient.objects.filter(pk=self.patient.pk).exists())

    def test_patient_search(self):
        create_patient(first='Bob', last='Henderson', email='bob@email.com')
        response = self.client.get(reverse('patient_list'), {'search': 'Bob'})
        self.assertContains(response, 'Bob Henderson')
        self.assertNotContains(response, 'Alice Cooper')


# ─── Appointment CRUD View Tests ───────────────────────────────────────────────

class AppointmentViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='staffuser',
            password='StaffPass123!'
        )
        self.client.login(username='staffuser', password='StaffPass123!')
        self.dept = create_department()
        self.doctor = create_doctor(self.dept)
        self.patient = create_patient()
        self.appointment = create_appointment(
            self.patient, self.doctor, self.dept,
            appt_date=date.today() + timedelta(days=5),
            appt_time=time(9, 0)
        )

    def test_appointment_list_loads(self):
        response = self.client.get(reverse('appointment_list'))
        self.assertEqual(response.status_code, 200)

    def test_appointment_detail_loads(self):
        response = self.client.get(
            reverse('appointment_detail', kwargs={'pk': self.appointment.pk})
        )
        self.assertEqual(response.status_code, 200)

    def test_appointment_create(self):
        new_date = date.today() + timedelta(days=10)
        response = self.client.post(reverse('appointment_create'), {
            'patient': self.patient.pk,
            'doctor': self.doctor.pk,
            'department': self.dept.pk,
            'appointment_date': new_date.strftime('%Y-%m-%d'),
            'appointment_time': '14:00',
            'status': 'PENDING',
            'reason': 'Follow-up consultation',
            'notes': ''
        })
        self.assertRedirects(response, reverse('appointment_list'))
        self.assertTrue(
            Appointment.objects.filter(
                appointment_date=new_date,
                appointment_time=time(14, 0)
            ).exists()
        )

    def test_appointment_update_status(self):
        self.client.post(
            reverse('appointment_update', kwargs={'pk': self.appointment.pk}),
            {
                'patient': self.patient.pk,
                'doctor': self.doctor.pk,
                'department': self.dept.pk,
                'appointment_date': self.appointment.appointment_date.strftime('%Y-%m-%d'),
                'appointment_time': '09:00',
                'status': 'CONFIRMED',
                'reason': 'Routine check-up',
                'notes': ''
            }
        )
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.status, 'CONFIRMED')

    def test_appointment_delete(self):
        response = self.client.post(
            reverse('appointment_delete', kwargs={'pk': self.appointment.pk})
        )
        self.assertRedirects(response, reverse('appointment_list'))
        self.assertFalse(
            Appointment.objects.filter(pk=self.appointment.pk).exists()
        )

    def test_appointment_conflict_rejected_by_form(self):
        """Form should reject booking same doctor at same date and time."""
        response = self.client.post(reverse('appointment_create'), {
            'patient': self.patient.pk,
            'doctor': self.doctor.pk,
            'department': self.dept.pk,
            'appointment_date': self.appointment.appointment_date.strftime('%Y-%m-%d'),
            'appointment_time': '09:00',
            'status': 'PENDING',
            'reason': 'Conflicting appointment',
            'notes': ''
        })
        # Should not redirect — form validation fails
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 1)

    def test_appointment_list_filter_by_status(self):
        response = self.client.get(
            reverse('appointment_list'), {'status': 'PENDING'}
        )
        self.assertEqual(response.status_code, 200)


# ─── Doctor View Tests ─────────────────────────────────────────────────────────

class DoctorViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='staffuser',
            password='StaffPass123!'
        )
        self.client.login(username='staffuser', password='StaffPass123!')
        self.dept = create_department()
        self.doctor = create_doctor(self.dept)

    def test_doctor_list_loads(self):
        response = self.client.get(reverse('doctor_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dr. John Smith')

    def test_doctor_create(self):
        response = self.client.post(reverse('doctor_create'), {
            'first_name': 'Sarah',
            'last_name': 'Johnson',
            'email': 'sarah.johnson@medibook.com',
            'phone': '+447555123456',
            'department': self.dept.pk,
            'specialization': 'Interventional Cardiology',
            'is_available': True
        })
        self.assertRedirects(response, reverse('doctor_list'))
        self.assertTrue(
            Doctor.objects.filter(email='sarah.johnson@medibook.com').exists()
        )

    def test_doctor_detail_loads(self):
        response = self.client.get(
            reverse('doctor_detail', kwargs={'pk': self.doctor.pk})
        )
        self.assertEqual(response.status_code, 200)


# ─── Department View Tests ─────────────────────────────────────────────────────

class DepartmentViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='staffuser',
            password='StaffPass123!'
        )
        self.client.login(username='staffuser', password='StaffPass123!')
        self.dept = create_department()

    def test_department_list_loads(self):
        response = self.client.get(reverse('department_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Cardiology')

    def test_department_create(self):
        response = self.client.post(reverse('department_create'), {
            'name': 'Radiology',
            'description': 'Medical imaging services',
            'icon': 'bi-eye',
            'is_active': True
        })
        self.assertRedirects(response, reverse('department_list'))
        self.assertTrue(Department.objects.filter(name='Radiology').exists())

    def test_department_update(self):
        response = self.client.post(
            reverse('department_update', kwargs={'pk': self.dept.pk}),
            {
                'name': 'Cardiology Updated',
                'description': 'Updated description',
                'icon': 'bi-heart',
                'is_active': True
            }
        )
        self.dept.refresh_from_db()
        self.assertEqual(self.dept.name, 'Cardiology Updated')

    def test_department_delete(self):
        response = self.client.post(
            reverse('department_delete', kwargs={'pk': self.dept.pk})
        )
        self.assertRedirects(response, reverse('department_list'))
        self.assertFalse(Department.objects.filter(pk=self.dept.pk).exists())
