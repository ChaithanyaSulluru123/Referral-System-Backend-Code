
from django.contrib import admin
from django import forms
from django.core.exceptions import ValidationError
from django.utils.html import format_html

from .models import ShopReferral
from wallet.models import CashbackTransaction
from wallet.services import credit_cashback



class ShopReferralAdminForm(forms.ModelForm):

    class Meta:
        model = ShopReferral
        fields = '__all__'

    def clean(self):
        cleaned_data = super().clean()

        status = cleaned_data.get('status')
        amount = cleaned_data.get('cashback_amount')
        reference = cleaned_data.get('subscription_reference')

        photo_verified = cleaned_data.get('photo_verified')
        phone_verified = cleaned_data.get('phone_verified')
        location_verified = cleaned_data.get('location_verified')

        # Prevent changing status after cashback is credited
        if self.instance.pk:
            existing_transaction = CashbackTransaction.objects.filter(
                referral=self.instance
            ).first()

            if existing_transaction and status != 'CONVERTED':
                raise ValidationError(
                    'A referral with credited cashback cannot be changed '
                    'to another status.'
                )

        # Verify all details before approval
        if status == 'APPROVED':

            if not photo_verified:
                self.add_error(
                    'photo_verified',
                    'Please verify the shop photo before approval.'
                )

            if not phone_verified:
                self.add_error(
                    'phone_verified',
                    'Please verify the shop phone number before approval.'
                )

            if not location_verified:
                self.add_error(
                    'location_verified',
                    'Please verify the shop location before approval.'
                )

        # Validate cashback before conversion
        if status == 'CONVERTED':

            if not amount or amount <= 0:
                self.add_error(
                    'cashback_amount',
                    'Enter a cashback amount greater than zero.'
                )

            if not reference:
                self.add_error(
                    'subscription_reference',
                    'Subscription reference is required.'
                )

            if reference:
                duplicate = CashbackTransaction.objects.filter(
                    subscription_reference=reference
                )

                if self.instance.pk:
                    duplicate = duplicate.exclude(
                        referral_id=self.instance.pk
                    )

                if duplicate.exists():
                    self.add_error(
                        'subscription_reference',
                        'This subscription reference has already been used.'
                    )

        return cleaned_data


@admin.register(ShopReferral)
class ShopReferralAdmin(admin.ModelAdmin):

    form = ShopReferralAdminForm

    list_display = [
    'id',
    'shop_name',
    'user_id',
    'shop_phone',
    'shop_photo_preview',
    'google_maps_link',
    'photo_verified',
    'phone_verified',
    'location_verified',
    'status',
    'cashback_amount',
    'subscription_reference',
    'created_at',
]

    list_filter = ['status', 'created_at']

    search_fields = [
        'shop_name',
        'shop_address',
        'shop_phone',
        'user_id',
        'subscription_reference',
    ]

    readonly_fields = [
        'created_at',
        'updated_at',
        'shop_photo_preview',
        'google_maps_link',
    ]

    list_per_page = 20
    ordering = ['-created_at']

    def shop_photo_preview(self, obj):
        if obj.shop_photo:
            return format_html(
                '<img src="{}" width="100" height="80" '
                'style="object-fit:cover; border-radius:8px;" />',
                obj.shop_photo.url
            )
        return "No Photo"

    shop_photo_preview.short_description = "Shop Photo"

    def google_maps_link(self, obj):
        if obj.latitude is not None and obj.longitude is not None:
            url = (
                f"https://www.google.com/maps?q="
                f"{obj.latitude},{obj.longitude}"
            )
            return format_html(
                '<a href="{}" target="_blank">View Location</a>',
                url
            )
        return "No Location"

    google_maps_link.short_description = "GPS Location"

    def get_readonly_fields(self, request, obj=None):
        readonly = list(super().get_readonly_fields(request, obj))

        if obj and CashbackTransaction.objects.filter(
            referral=obj
        ).exists():
            readonly.extend([
                'status',
                'cashback_amount',
                'subscription_reference',
            ])

        return readonly

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

        if obj.status == 'CONVERTED':
            already_credited = CashbackTransaction.objects.filter(
                referral=obj
            ).exists()

            if not already_credited:
                credit_cashback(
                    referral_id=obj.id,
                    amount=obj.cashback_amount,
                    subscription_reference=obj.subscription_reference
                )
