
from rest_framework import serializers
from .models import UserWallet, CashbackTransaction

class UserWalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserWallet
        fields = [
            'id',
            'user_id',
            'available_balance',
            'total_cashback_earned',
        ]

class CashbackTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CashbackTransaction
        fields = [
            'id',
            'user_id',
            'referral',
            'transaction_type',
            'amount',
            'description',
            'subscription_reference',
            'created_at',
        ]
