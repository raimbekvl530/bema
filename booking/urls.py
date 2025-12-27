from django.urls import path
from . import views

urlpatterns = [
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('booking-success/<int:booking_id>/', views.booking_success, name='booking_success'),
]