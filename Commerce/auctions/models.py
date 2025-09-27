from django.contrib.auth.models import AbstractUser
from django.db import models

CATEGORY_CHOICES = [
    ('FASHION', 'Fashion'),
    ('ELECTRONICS', 'Electronics'),
    ('HOME', 'Home & Garden'),
    ('SPORTS', 'Sports & Outdoors'),
    ('BOOKS', 'Books'),
    ('TOYS', 'Toys & Hobbies'),
    ('VEHICLES', 'Vehicles'),
    ('ART', 'Art'),
    ('COLLECTIBLES', 'Collectibles'),
    ('OTHER', 'Other'),
]

class User(AbstractUser):
    pass

class Listing(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=64)
    description = models.TextField()
    image_url = models.URLField(blank=True)
    starting_bid = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    catagory = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default='OTHER',
        blank=True,
        null=True
    )

class Bid(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

class Comment(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    comment_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class Watchlist(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

