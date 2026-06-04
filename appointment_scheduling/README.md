# MediBook — Appointment Scheduling System

A cloud-native appointment scheduling web application built with **Django** and **MySQL**, designed as part of a cloud computing coursework project.

## Features

- **User Authentication**: Signup, Login, Logout with session management
- **Dashboard**: Real-time statistics and upcoming/recent appointment views
- **Appointment CRUD**: Create, Read, Update, Delete appointments with conflict detection
- **Patient Management**: Full CRUD for patient records
- **Doctor Management**: Full CRUD for doctor profiles with department assignment
- **Department Management**: Organize doctors and appointments by department
- **Search & Filtering**: Filter appointments by status, date, or search terms
- **Responsive Design**: Modern UI with Bootstrap 5.3, works on all screen sizes

## Tech Stack

| Component   | Technology            |
|-------------|----------------------|
| Backend     | Django 5.2 (Python)  |
| Database    | MySQL 8.0            |
| Frontend    | HTML5, CSS3, JS      |
| UI Framework| Bootstrap 5.3        |
| Icons       | Bootstrap Icons      |
| Fonts       | Google Fonts (Inter) |

## Prerequisites

- Python 3.10+
- MySQL Server 8.0+
- pip (Python package manager)

## Installation & Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd appointment_scheduling
```

### 2. Install Python dependencies

```bash
pip install django mysqlclient
```

### 3. Create MySQL database

```sql
CREATE DATABASE appointment_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 4. Configure database credentials

Edit `appointment_project/settings.py` and update the `DATABASES` section:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'appointment_db',
        'USER': 'root',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### 5. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create a superuser

```bash
python manage.py createsuperuser
```

### 7. Seed sample data (optional)

```bash
python manage.py seed_data
```

### 8. Run the development server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` in your browser.

## Default Login Credentials

| Username | Password   |
|----------|------------|
| admin    | admin123   |

## Project Structure

```
appointment_scheduling/
├── appointment_project/     # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── appointments/            # Main application
│   ├── management/          # Custom management commands
│   │   └── commands/
│   │       └── seed_data.py
│   ├── migrations/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── templates/               # HTML templates
│   ├── base.html
│   └── appointments/
│       ├── login.html
│       ├── signup.html
│       ├── dashboard.html
│       ├── appointment_*.html
│       ├── patient_*.html
│       ├── doctor_*.html
│       └── department_*.html
├── static/                  # Static assets
│   ├── css/style.css
│   └── js/app.js
├── manage.py
└── README.md
```

## Data Models

- **Department**: name, description, icon, is_active
- **Doctor**: name, email, phone, department, specialization, availability
- **Patient**: name, email, phone, DOB, gender, address
- **Appointment**: patient, doctor, department, date, time, status, reason, notes

## License

This project is developed for academic purposes as part of a Cloud Computing module.
