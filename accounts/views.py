from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from rooms.models import Booking, Review

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Регистрация прошла успешно! Теперь вы можете войти.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def profile(request):
    user_booking_count = Booking.objects.filter(user=request.user).count()
    user_review_count = Review.objects.filter(user=request.user).count()
    confirmed_bookings = Booking.objects.filter(user=request.user, status='confirmed').count()
    
    context = {
        'user_booking_count': user_booking_count,
        'user_review_count': user_review_count,
        'confirmed_bookings': confirmed_bookings,
    }
    
    return render(request, 'accounts/profile.html', context)