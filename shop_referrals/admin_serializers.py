
from rest_framework import serializers
from .models import ShopReferral


class AdminShopReferralSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShopReferral
        fields = [
            'id',
            'user_id',
            'shop_name',
            'shop_address',
            'shop_phone',
            'shop_photo',
            'latitude',
            'longitude',
            'status',
            'created_at',
            'updated_at',
        ]

class ReferralReviewSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=['APPROVED', 'REJECTED']
    )
