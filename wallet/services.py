
from decimal import Decimal, InvalidOperation
from django.db import transaction
from django.core.exceptions import ValidationError
from shop_referrals.models import ShopReferral
from .models import UserWallet, CashbackTransaction


@transaction.atomic
def credit_cashback(referral_id, amount, subscription_reference):
    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, TypeError, ValueError):
        raise ValidationError("Invalid cashback amount.")

    if not amount.is_finite() or amount <= 0:
        raise ValidationError("Cashback amount must be greater than zero.")

    if not subscription_reference:
        raise ValidationError("Subscription reference is required.")

    referral = ShopReferral.objects.select_for_update().get(id=referral_id)

    if referral.status != 'CONVERTED':
        raise ValidationError("Cashback is allowed only for converted referrals.")

    if CashbackTransaction.objects.filter(referral=referral).exists():
        raise ValidationError("Cashback has already been credited for this referral.")

    wallet, created = UserWallet.objects.get_or_create(user_id=referral.user_id)

    wallet = UserWallet.objects.select_for_update().get(id=wallet.id)

    cashback = CashbackTransaction.objects.create(
        user_id=referral.user_id,
        referral=referral,
        transaction_type='CREDIT',
        amount=amount,
        description='Shop subscription cashback',
        subscription_reference=subscription_reference
    )

    wallet.available_balance += amount
    wallet.total_cashback_earned += amount

    wallet.save()

    return cashback
