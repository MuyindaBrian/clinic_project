from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from appointments.models import DoctorProfile, DoctorSchedule

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed initial data for the clinic system'

    def handle(self, *args, **kwargs):
        # Create admin
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser('admin', 'admin@medicare.ug', 'admin1234')
            admin.role = 'admin'
            admin.first_name = 'System'
            admin.last_name = 'Admin'
            admin.save()
            self.stdout.write(self.style.SUCCESS('Admin created: admin / admin1234'))

        # Create doctors
        doctors_data = [
            {'username': 'dr_okello', 'first_name': 'James', 'last_name': 'Okello', 'specialization': 'general', 'qualification': 'MBChB, Makerere University', 'experience_years': 8, 'consultation_fee': 50000},
            {'username': 'dr_nakato', 'first_name': 'Sarah', 'last_name': 'Nakato', 'specialization': 'pediatrics', 'qualification': 'MBChB, MMed Pediatrics', 'experience_years': 5, 'consultation_fee': 60000},
            {'username': 'dr_mugisha', 'first_name': 'Robert', 'last_name': 'Mugisha', 'specialization': 'cardiology', 'qualification': 'MBChB, MMed Internal Medicine', 'experience_years': 12, 'consultation_fee': 80000},
        ]
        for d in doctors_data:
            if not User.objects.filter(username=d['username']).exists():
                user = User.objects.create_user(d['username'], f"{d['username']}@medicare.ug", 'doctor1234')
                user.role = 'doctor'
                user.first_name = d['first_name']
                user.last_name = d['last_name']
                user.save()
                profile = DoctorProfile.objects.create(
                    user=user,
                    specialization=d['specialization'],
                    qualification=d['qualification'],
                    experience_years=d['experience_years'],
                    consultation_fee=d['consultation_fee'],
                    bio=f"Dr. {d['first_name']} {d['last_name']} is a dedicated specialist at MediCare Clinic.",
                )
                for day in [0, 1, 2, 3, 4]:
                    DoctorSchedule.objects.get_or_create(
                        doctor=profile, day_of_week=day,
                        defaults={'start_time': '08:00', 'end_time': '17:00', 'max_appointments': 15}
                    )
                self.stdout.write(self.style.SUCCESS(f"Doctor created: {d['username']} / doctor1234"))

        # Create sample patient
        if not User.objects.filter(username='patient1').exists():
            patient = User.objects.create_user('patient1', 'patient1@gmail.com', 'patient1234')
            patient.role = 'patient'
            patient.first_name = 'John'
            patient.last_name = 'Doe'
            patient.phone = '+256 700 111 222'
            patient.save()
            self.stdout.write(self.style.SUCCESS('Patient created: patient1 / patient1234'))

        self.stdout.write(self.style.SUCCESS('Data seeding complete!'))
