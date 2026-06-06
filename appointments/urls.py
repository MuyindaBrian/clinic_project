from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/doctor/', views.doctor_dashboard, name='doctor_dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('doctors/', views.doctors_list, name='doctors_list'),
    path('appointments/book/', views.book_appointment, name='book_appointment'),
    path('appointments/', views.my_appointments, name='my_appointments'),
    path('appointments/<int:pk>/', views.appointment_detail, name='appointment_detail'),
    path('appointments/<int:pk>/update/', views.update_appointment_status, name='update_appointment'),
    path('appointments/<int:pk>/cancel/', views.cancel_appointment, name='cancel_appointment'),
    path('appointments/<int:appointment_id>/record/add/', views.add_medical_record, name='add_medical_record'),
    path('schedule/', views.doctor_schedule, name='doctor_schedule'),
    path('medical-history/', views.medical_history, name='medical_history'),
    path('contact/', views.contact, name='contact'),
    path('profile/', views.profile, name='profile'),
    path('admin-panel/messages/', views.manage_messages, name='manage_messages'),
    path('admin-panel/messages/<int:pk>/read/', views.mark_message_read, name='mark_message_read'),
    path('admin-panel/users/', views.manage_users, name='manage_users'),
    path('admin-panel/appointments/', views.all_appointments_admin, name='all_appointments'),
]
