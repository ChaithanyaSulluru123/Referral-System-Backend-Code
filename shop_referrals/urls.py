from django.urls import path
from .views import (
    ShopReferralDetailView,
    ShopReferralListCreateView,
    ReferralDashboardView,
    AdminReferralListView,
    AdminReferralReviewView,
    ConvertReferralView
    )

urlpatterns = [
    path('',ShopReferralListCreateView.as_view(), name='shop-referral-list-create'),
    path('dashboard/',ReferralDashboardView.as_view(),name='referral-dashboard'),
    path('<int:pk>',ShopReferralDetailView.as_view(),name='shop-referral-detail'),
    path('admin/',AdminReferralListView.as_view(),name='admin-referral-list'),
    path('admin/<int:pk>/review/',AdminReferralReviewView.as_view(),name='admin-referral-review'),
    path('admin/<int:pk>/convert/',ConvertReferralView.as_view(),name='admin-referral-convert'),
]