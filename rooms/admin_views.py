from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Booking, Room, Review

def staff_required(view_func):
    decorated_view_func = login_required(user_passes_test(
        lambda u: u.is_staff,
        login_url='/accounts/login/'
    )(view_func))
    return decorated_view_func

@staff_required
def booking_dashboard(request):
    today = timezone.now().date()
    
    stats = {
        'pending': Booking.objects.filter(status='pending').count(),
        'confirmed': Booking.objects.filter(status='confirmed').count(),
        'cancelled': Booking.objects.filter(status='cancelled').count(),
        'today_checkin': Booking.objects.filter(check_in_date=today, status='confirmed').count(),
        'today_checkout': Booking.objects.filter(check_out_date=today, status='confirmed').count(),
        'total_rooms': Room.objects.count(),
        'available_rooms': Room.objects.filter(is_available=True).count(),
        'pending_reviews': Review.objects.filter(is_approved=False).count(),
    }
    
    recent_bookings = Booking.objects.all().order_by('-created_at')[:10]
    
    context = {
        'stats': stats,
        'recent_bookings': recent_bookings,
        'today': today,
    }
    
    return render(request, 'admin/booking_dashboard.html', context)

@staff_required
def confirm_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    booking.status = 'confirmed'
    booking.save()
    
    messages.success(request, f'Бронирование #{booking_id} подтверждено')
    return redirect('booking_dashboard')