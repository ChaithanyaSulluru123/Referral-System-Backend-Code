
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import UserWallet, CashbackTransaction
from .serializers import UserWalletSerializer,CashbackTransactionSerializer

class UserWalletView(APIView):
    def get(self, request):
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response(
                {'error': 'user_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        wallet, created = UserWallet.objects.get_or_create(user_id=user_id)
        serializer = UserWalletSerializer(wallet)
        return Response(serializer.data,status=status.HTTP_200_OK)

class CashbackTransactionView(APIView):
    def get(self, request):
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response(
                {'error': 'user_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        transactions = CashbackTransaction.objects.filter(user_id=user_id).order_by('-created_at')
        serializer = CashbackTransactionSerializer(transactions,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)
