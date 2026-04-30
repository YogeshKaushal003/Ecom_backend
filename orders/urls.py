from django.urls import path
from .views import CreateOrderAPIView, OrderListAPIView, OrderDetailAPIView

urlpatterns = [
    path("", OrderListAPIView.as_view()),
    path("create/", CreateOrderAPIView.as_view()),
    path("<uuid:order_id>/", OrderDetailAPIView.as_view()),
]