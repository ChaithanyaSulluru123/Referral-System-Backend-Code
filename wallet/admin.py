
from django.contrib import admin
from .models import UserWallet, CashbackTransaction

@admin.register(UserWallet)
class UserWalletAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'user_id',
        'available_balance',
        'total_cashback_earned',
        'created_at',
    ]

    search_fields = ['user_id']

@admin.register(CashbackTransaction)
class CashbackTransactionAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'user_id',
        'referral',
        'transaction_type',
        'amount',
        'subscription_reference',
        'created_at',
    ]

    list_filter = [
        'transaction_type',
        'created_at',
    ]

    search_fields = [
        'user_id',
        'subscription_reference',
    ]
