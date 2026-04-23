from django.urls import path

from . import views

app_name = 'marketplace'

urlpatterns = [
    path('', views.skill_list, name='skill_list'),
    path('skills/<int:skill_id>/', views.skill_detail, name='skill_detail'),
    path('skills/create/', views.skill_create, name='skill_create'),
    path('skills/<int:skill_id>/edit/', views.skill_update, name='skill_update'),
    path('skills/<int:skill_id>/delete/', views.skill_delete, name='skill_delete'),
    path('skills/<int:skill_id>/review/', views.add_review, name='add_review'),
    path('skills/<int:skill_id>/book/', views.add_booking_request, name='add_booking_request'),
    path(
        'booking-requests/<int:booking_request_id>/<str:status>/',
        views.update_booking_request_status,
        name='update_booking_request_status',
    ),
    path('dashboard/', views.dashboard, name='dashboard'),
]
