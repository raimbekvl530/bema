from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from datetime import date

class RoomType(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    capacity = models.PositiveIntegerField()
    has_wifi = models.BooleanField(default=True)
    has_tv = models.BooleanField(default=True)
    has_shower = models.BooleanField(default=True)
    has_breakfast = models.BooleanField(default=False)
    image = models.ImageField(upload_to='room_types/', default='room_types/default.jpg')
    
    def __str__(self):
        return f"{self.name} - {self.price_per_night} руб."

class Room(models.Model):
    room_number = models.CharField(max_length=10, unique=True)
    room_type = models.ForeignKey(RoomType, on_delete=models.CASCADE)
    floor = models.PositiveIntegerField()
    is_available = models.BooleanField(default=True)
    
    def __str__(self):
        return f"Номер {self.room_number} ({self.room_type.name})"
    
class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('confirmed', 'Подтверждено'),
        ('cancelled', 'Отменено'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    room_type = models.ForeignKey(RoomType, on_delete=models.CASCADE)
    check_in_date = models.DateField()
    check_out_date = models.DateField()
    nights = models.PositiveIntegerField(default=1)
    guests = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(10)])
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    breakfast_included = models.BooleanField(default=False)
    transfer_included = models.BooleanField(default=False)
    special_requests = models.TextField(blank=True)
    
    def __str__(self):
        return f"Бронирование #{self.id} - {self.user.username}"
    
    def can_add_review(self):
        from datetime import date
        return self.check_out_date < date.today() and self.status == 'confirmed'
    
    def save(self, *args, **kwargs):
        if self.check_in_date and self.check_out_date:
            delta = self.check_out_date - self.check_in_date
            self.nights = delta.days
            if self.nights <= 0:
                self.nights = 1
        
        if self.room and not self.room_type:
            self.room_type = self.room.room_type
        
        if not self.total_price and self.room_type:
            self.total_price = self.room_type.price_per_night * self.nights
        
        super().save(*args, **kwargs)

class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    room_type = models.ForeignKey(RoomType, on_delete=models.CASCADE)
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, null=True, blank=True)
    rating = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Отзыв {self.user.username} - {self.rating}/5"
    


