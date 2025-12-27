from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from rooms.models import Booking, Review

@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    
    for booking in bookings:
        booking.has_review = Review.objects.filter(booking=booking, user=request.user).exists()
        booking.can_review = booking.can_add_review() and not booking.has_review
    
    return render(request, 'booking/my_bookings.html', {'bookings': bookings})

@login_required
def booking_success(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    return render(request, 'booking/booking_success.html', {'booking': booking})