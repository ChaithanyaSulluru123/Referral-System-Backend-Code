from rest_framework import serializers
from .models import ShopReferral

class ShopReferralSerializer(serializers.ModelSerializer):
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
        ]
        read_only_fields = [
            'id',
            'status',
            'created_at',
        ]

    def validate_shop_phone(self, value):
        if not value or not value.strip().isdigit():
            raise serializers.ValidationError("Valid shop phone number is required.")

        if not 10 <= len(value.strip()) <= 15:
            raise serializers.ValidationError("Phone number must contain 10 to 15 digits.")

        return value.strip()

    def validate_shop_photo(self, value):
        if not value:
            raise serializers.ValidationError("Shop photo is required.")

        return value

    def validate_latitude(self, value):
        if value is None:
            raise serializers.ValidationError("Latitude is required.")

        return value

    def validate_longitude(self, value):
        if value is None:
            raise serializers.ValidationError("Longitude is required.")

        return value
