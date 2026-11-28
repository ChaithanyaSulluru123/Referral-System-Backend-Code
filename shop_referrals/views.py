
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from .models import ShopReferral
from .serializers import ShopReferralSerializer

from django.utils import timezone
from django.db import transaction, IntegrityError
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.permissions import IsAdminUser
from rest_framework.exceptions import ValidationError as DRFValidationError
from .admin_serializers import AdminShopReferralSerializer,ReferralReviewSerializer
from wallet.services import credit_cashback


class ShopReferralListCreateView(generics.ListCreateAPIView):
    serializer_class = ShopReferralSerializer
    def get_queryset(self):
        queryset = ShopReferral.objects.none()
        user_id = self.request.query_params.get('user_id')
        if not user_id:
            return queryset
        queryset = ShopReferral.objects.filter(user_id=user_id).order_by('-created_at')

        selected_status = self.request.query_params.get('status')
        search = self.request.query_params.get('search')

        if selected_status and selected_status.upper() != 'ALL':
            queryset = queryset.filter(status=selected_status.upper())

        if search:
            queryset = queryset.filter(shop_name__icontains=search)
        return queryset
    
    def create(self, request, *args, **kwargs):
        user_id = request.data.get('user_id')
        if not user_id:
            return Response(
                {'error': 'user_id is required'},status=status.HTTP_400_BAD_REQUEST)

        return super().create(request, *args, **kwargs)


class ShopReferralDetailView(generics.RetrieveAPIView):
    serializer_class = ShopReferralSerializer
    def get_queryset(self):
        user_id = self.request.query_params.get('user_id')
        if not user_id:
            return ShopReferral.objects.none()
        return ShopReferral.objects.filter(user_id=user_id)


class ReferralDashboardView(APIView):
    def get(self, request):
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response(
                {'error': 'user_id is required'},status=status.HTTP_400_BAD_REQUEST)

        referrals = ShopReferral.objects.filter(user_id=user_id)

        return Response({
            'total_shops': referrals.count(),
            'pending': referrals.filter(status='PENDING').count(),
            'approved': referrals.filter(status='APPROVED').count(),
            'rejected': referrals.filter(status='REJECTED').count(),
            'converted': referrals.filter(status='CONVERTED').count(),
        }, status=status.HTTP_200_OK)




class AdminReferralListView(generics.ListAPIView):

    serializer_class = AdminShopReferralSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = ShopReferral.objects.all().order_by('-created_at')
        selected_status = self.request.query_params.get('status')

        if selected_status:
            queryset = queryset.filter(status=selected_status.upper())

        return queryset

class AdminReferralReviewView(APIView):
    permission_classes = [IsAdminUser]
    def patch(self, request, pk):
        try:
            referral = ShopReferral.objects.get(id=pk)
        except ShopReferral.DoesNotExist:
            return Response(
                {'error': 'Referral not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if referral.status != 'PENDING':
            return Response(
                {'error': 'Only pending referrals can be reviewed.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = ReferralReviewSerializer(data=request.data)

        if serializer.is_valid():
            referral.status = serializer.validated_data['status']
            referral.save(update_fields=['status', 'updated_at'])

            return Response(
                {
                    'message': 'Referral reviewed successfully.',
                    'referral_id': referral.id,
                    'status': referral.status
                },
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class ConvertReferralView(APIView):
    permission_classes = [IsAdminUser]
    def post(self, request, pk):
        amount = request.data.get('amount')
        subscription_reference = request.data.get('subscription_reference')

        if amount is None or not subscription_reference:
            return Response(
                {
                    'error': 'Amount and subscription_reference are required.'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            with transaction.atomic():

                referral = ShopReferral.objects.select_for_update().get(
                    id=pk
                )

                if referral.status != 'APPROVED':
                    return Response(
                        {
                            'error': 'Only approved referrals can be converted.'
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

                referral.status = 'CONVERTED'
                referral.save(
                    update_fields=['status', 'updated_at']
                )

                cashback = credit_cashback(
                    referral_id=referral.id,
                    amount=amount,
                    subscription_reference=subscription_reference
                )

                return Response(
                    {
                        'message': 'Referral converted and cashback credited.',
                        'referral_id': referral.id,
                        'status': referral.status,
                        'cashback_amount': str(cashback.amount),
                        'subscription_reference': cashback.subscription_reference
                    },
                    status=status.HTTP_200_OK
                )

        except ShopReferral.DoesNotExist:
            return Response(
                {'error': 'Referral not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        except DjangoValidationError as error:
            return Response(
                {'error': error.messages},
                status=status.HTTP_400_BAD_REQUEST
            )

        except IntegrityError:
            return Response(
                {
                    'error': 'Cashback already exists or subscription reference is already used.'
                },
                status=status.HTTP_400_BAD_REQUEST
            )
