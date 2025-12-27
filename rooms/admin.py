from django.contrib import admin, redirects
from .models import RoomType, Room, Booking, Review
from django.urls import path, reverse
from django.shortcuts import redirect
from django.utils.html import format_html

@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'price_per_night', 'capacity']
    list_filter = ['has_wifi', 'has_tv', 'has_breakfast']
    search_fields = ['name', 'description']

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['room_number', 'room_type', 'floor', 'is_available']
    list_filter = ['room_type', 'floor', 'is_available']
    search_fields = ['room_number']
    list_editable = ['is_available']

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'room', 'check_in_date', 'check_out_date', 'status', 'total_price', 'quick_actions']
    list_filter = ['status', 'check_in_date', 'check_out_date']
    search_fields = ['user__username', 'room__room_number']
    readonly_fields = ['created_at', 'updated_at']
    list_editable = ['status']
    actions = ['confirm_bookings', 'cancel_bookings']
    
    def quick_actions(self, obj):
        if obj.status == 'pending':
            return format_html(
                '<a class="button" href="{}">Подтвердить</a>',
                reverse('admin:rooms_booking_confirm', args=[obj.pk])
            )
        return '-'
    quick_actions.short_description = 'Действия'
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('<int:pk>/confirm/',
                 self.admin_site.admin_view(self.confirm_view),
                 name='rooms_booking_confirm'),
        ]
        return custom_urls + urls
    
    def confirm_view(self, request, pk):
        booking = Booking.objects.get(pk=pk)
        booking.status = 'confirmed'
        booking.save()
        self.message_user(request, f"Бронирование #{pk} подтверждено")
        return redirect('admin:rooms_booking_changelist')
    
    def confirm_bookings(self, request, queryset):
        updated = queryset.update(status='confirmed')
        self.message_user(request, f"Подтверждено {updated} бронирований")
    confirm_bookings.short_description = "Подтвердить выбранные бронирования"
    
    def cancel_bookings(self, request, queryset):
        updated = queryset.update(status='cancelled')
        self.message_user(request, f"Отменено {updated} бронирований")
    cancel_bookings.short_description = "Отменить выбранные бронирования"

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'room_type', 'rating', 'created_at', 'is_approved']
    list_filter = ['rating', 'is_approved', 'created_at']
    search_fields = ['user__username', 'comment']
    list_editable = ['is_approved']
    actions = ['approve_reviews']
    
    def approve_reviews(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f"Одобрено {updated} отзывов")
    approve_reviews.short_description = "Одобрить выбранные отзывы"