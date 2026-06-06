# MediCare Clinic Management System
## CSC 1202 — Makerere University

### Local Setup
```
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

### PythonAnywhere Deployment
1. Upload zip to PythonAnywhere Files tab
2. Open a Bash console and run:
   ```
   cd ~
   unzip clinic_project.zip
   mkvirtualenv --python=python3.10 clinicenv
   pip install -r clinic_project/requirements.txt
   cd clinic_project
   python manage.py migrate
   python manage.py seed_data
   python manage.py collectstatic --noinput
   ```
3. Go to Web tab → Add new web app → Manual config → Python 3.10
4. Set Source code: /home/yourusername/clinic_project
5. Set Virtualenv: /home/yourusername/.virtualenvs/clinicenv
6. Edit WSGI file — replace contents with:
   ```python
   import os, sys
   sys.path.insert(0, '/home/yourusername/clinic_project')
   os.environ['DJANGO_SETTINGS_MODULE'] = 'clinic.settings'
   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```
7. Set Static files: URL=/static/ → Path=/home/yourusername/clinic_project/staticfiles
8. Reload web app

### Demo Accounts (after seed_data)
| Role    | Username  | Password    |
|---------|-----------|-------------|
| Admin   | admin     | admin1234   |
| Doctor  | dr_okello | doctor1234  |
| Patient | patient1  | patient1234 |
