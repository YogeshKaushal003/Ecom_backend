from django.urls import path
from .views import ProductListAPIView, ProductDetailAPIView

urlpatterns = [
    path("", ProductListAPIView.as_view()),
    path("<uuid:product_id>/", ProductDetailAPIView.as_view()),
]