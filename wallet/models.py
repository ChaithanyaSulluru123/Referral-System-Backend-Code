from django.db import models
from shop_referrals.models import ShopReferral

class UserWallet(models.Model):
    user_id = models.CharField(max_length=100, unique=True)
    available_balance = models.DecimalField(max_digits=10,decimal_places=2,default=0)
    total_cashback_earned = models.DecimalField(max_digits=10,decimal_places=2,default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user_id

class CashbackTransaction(models.Model):
    TRANSACTION_CHOICES = [
        ('CREDIT', 'Credit'),
        ('DEBIT', 'Debit'),
    ]

    user_id = models.CharField(max_length=100)
    referral = models.OneToOneField(ShopReferral,
        on_delete=models.PROTECT,
        related_name='cashback_transaction'
    )
    transaction_type = models.CharField(max_length=10,choices=TRANSACTION_CHOICES)
    amount = models.DecimalField(max_digits=10,decimal_places=2)
    description = models.CharField(max_length=255)
    subscription_reference = models.CharField(max_length=100,unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user_id} - {self.transaction_type} - {self.amount}"
