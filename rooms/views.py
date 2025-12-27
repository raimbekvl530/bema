from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from datetime import datetime
from .models import RoomType, Room, Booking
from .forms import ReviewForm, Review

def room_list(request):
    room_types = RoomType.objects.all()
    rooms = Room.objects.filter(is_available=True)
    
    check_in = request.GET.get('check_in', '')
    check_out = request.GET.get('check_out', '')
    guests = request.GET.get('guests', '1')
    
    if check_in and check_out:
        try:
            check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
            check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
            
            booked_room_ids = Booking.objects.filter(
                Q(check_in_date__lt=check_out_date) & Q(check_out_date__gt=check_in_date),
                status__in=['pending', 'confirmed']
            ).values_list('room_id', flat=True)
            
            rooms = rooms.exclude(id__in=booked_room_ids)
            
        except Exception as e:
            messages.error(request, f"Ошибка: {str(e)}")
    
    context = {
        'room_types': room_types,
        'rooms': rooms,
        'check_in': check_in,
        'check_out': check_out,
        'guests': guests,
    }
    
    return render(request, 'rooms/room_list.html', context)

def room_detail(request, room_id):
    room = get_object_or_404(Room, id=room_id, is_available=True)
    
    check_in = request.GET.get('check_in', '')
    check_out = request.GET.get('check_out', '')
    guests = request.GET.get('guests', '1')
    
    is_available = True
    total_price = 0
    
    if check_in and check_out:
        try:
            check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
            check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
            
            is_booked = Booking.objects.filter(
                room=room,
                check_in_date__lt=check_out_date,
                check_out_date__gt=check_in_date,
                status__in=['pending', 'confirmed']
            ).exists()
            
            is_available = not is_booked
            
            if is_available:
                nights = (check_out_date - check_in_date).days
                if nights <= 0:
                    nights = 1
                total_price = room.room_type.price_per_night * nights
                
        except Exception as e:
            messages.error(request, f"Ошибка: {str(e)}")
    
    context = {
        'room': room,
        'check_in': check_in,
        'check_out': check_out,
        'guests': guests,
        'is_available': is_available,
        'total_price': total_price,
    }
    
    return render(request, 'rooms/room_detail.html', context)

@login_required
def book_room(request, room_id):
    room = get_object_or_404(Room, id=room_id, is_available=True)
    
    check_in = request.GET.get('check_in', '')
    check_out = request.GET.get('check_out', '')
    guests = request.GET.get('guests', '1')
    
    if not check_in or not check_out:
        messages.error(request, "Укажите даты заезда и выезда")
        return redirect('room_detail', room_id=room_id)
    
    try:
        check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
        check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
        
        if check_in_date >= check_out_date:
            messages.error(request, "Дата выезда должна быть позже даты заезда")
            return redirect('room_detail', room_id=room_id)
        
        if check_in_date < datetime.now().date():
            messages.error(request, "Дата заезда не может быть в прошлом")
            return redirect('room_detail', room_id=room_id)
        
        is_booked = Booking.objects.filter(
            room=room,
            check_in_date__lt=check_out_date,
            check_out_date__gt=check_in_date,
            status__in=['pending', 'confirmed']
        ).exists()
        
        if is_booked:
            messages.error(request, "Номер уже забронирован на эти даты")
            return redirect('room_detail', room_id=room_id)
        
        if request.method == 'POST':
            nights = (check_out_date - check_in_date).days
            if nights <= 0:
                nights = 1
            
            total_price = room.room_type.price_per_night * nights
            
            if request.POST.get('breakfast'):
                total_price += 500 * int(guests)
            
            if request.POST.get('transfer'):
                total_price += 1000
            
            booking = Booking.objects.create(
                user=request.user,
                room=room,
                room_type=room.room_type,
                check_in_date=check_in_date,
                check_out_date=check_out_date,
                guests=int(guests),
                total_price=total_price,
                breakfast_included=bool(request.POST.get('breakfast')),
                transfer_included=bool(request.POST.get('transfer')),
                special_requests=request.POST.get('special_requests', ''),
                status='pending'
            )
            
            messages.success(request, "Бронирование создано! Ожидайте подтверждения.")
            return redirect('booking_success', booking_id=booking.id)
    
    except Exception as e:
        messages.error(request, f"Ошибка: {str(e)}")
        return redirect('room_detail', room_id=room_id)
    
    nights = (check_out_date - check_in_date).days
    if nights <= 0:
        nights = 1
    base_price = room.room_type.price_per_night * nights
    
    context = {
        'room': room,
        'check_in': check_in,
        'check_out': check_out,
        'guests': guests,
        'nights': nights,
        'base_price': base_price,
    }
    
    return render(request, 'rooms/book_room.html', context)



@login_required
def add_review(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    if not booking.can_add_review():
        messages.error(request, "Вы не можете оставить отзыв для этого бронирования")
        return redirect('my_bookings')
    
    if Review.objects.filter(booking=booking, user=request.user).exists():
        messages.error(request, "Вы уже оставили отзыв для этого бронирования")
        return redirect('my_bookings')
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.room_type = booking.room_type
            review.booking = booking
            review.save()
            messages.success(request, "Отзыв успешно добавлен")
            return redirect('my_bookings')
    else:
        form = ReviewForm()
    
    context = {
        'form': form,
        'booking': booking,
    }
    
    return render(request, 'rooms/add_review.html', context)

def room_reviews(request, room_type_id):
    room_type = get_object_or_404(RoomType, id=room_type_id)
    reviews = Review.objects.filter(room_type=room_type, is_approved=True).order_by('-created_at')
    
    context = {
        'room_type': room_type,
        'reviews': reviews,
    }
    
    return render(request, 'rooms/room_reviews.html', context)