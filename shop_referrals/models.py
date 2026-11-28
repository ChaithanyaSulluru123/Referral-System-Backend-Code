from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class ShopReferral(models.Model):
    STATUS_CHOICES=[
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('CONVERTED','Converted'),
    ]

    user_id = models.CharField(max_length=100)
    shop_name = models.CharField(max_length=200)
    shop_address = models.TextField()
    shop_phone = models.CharField(max_length=15,null=True,blank=True)
    shop_photo = models.ImageField(upload_to='shop_photos',blank=True,null=True)
    latitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        null=True,
        blank=True,
        validators=[
            MinValueValidator(-90),
            MaxValueValidator(90)
        ]
    )
    longitude = models.DecimalField(
        max_digits=10,
        decimal_places=7,
        null=True,
        blank=True,
        validators=[
            MinValueValidator(-180),
            MaxValueValidator(180)
        ]
    )
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    subscription_reference = models.CharField(
    max_length=100,
    null=True,
    blank=True
)

    cashback_amount = models.DecimalField(
    max_digits=10,
    decimal_places=2,
    null=True,
    blank=True
)
    photo_verified = models.BooleanField(default=False)

    phone_verified = models.BooleanField(default=False)

    location_verified = models.BooleanField(default=False)

    def __str__(self):
        return self.shop_name