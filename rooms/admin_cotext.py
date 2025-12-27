from .models import Booking, Room, Review

def admin_stats(request):
    if request.path.startswith('/admin/'):
        return {
            'pending_count': Booking.objects.filter(status='pending').count(),
            'confirmed_count': Booking.objects.filter(status='confirmed').count(),
            'available_rooms': Room.objects.filter(is_available=True).count(),
            'pending_reviews': Review.objects.filter(is_approved=False).count(),
        }
    return {}