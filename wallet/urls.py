
from django.urls import path
from .views import UserWalletView,CashbackTransactionView

urlpatterns = [
    path('', UserWalletView.as_view(), name='user-wallet'),
    path('transactions/',CashbackTransactionView.as_view(),name='wallet-transactions'),
]
