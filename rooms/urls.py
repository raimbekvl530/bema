from django.urls import path
from . import views
from . import admin_views

urlpatterns = [
    path('', views.room_list, name='room_list'),
    path('<int:room_id>/', views.room_detail, name='room_detail'),
    path('<int:room_id>/book/', views.book_room, name='book_room'),
    path('booking/<int:booking_id>/review/', views.add_review, name='add_review'),
    path('reviews/<int:room_type_id>/', views.room_reviews, name='room_reviews'),
    path('admin/dashboard/', admin_views.booking_dashboard, name='booking_dashboard'),
    path('admin/booking/<int:booking_id>/confirm/', admin_views.confirm_booking, name='confirm_booking'),
]