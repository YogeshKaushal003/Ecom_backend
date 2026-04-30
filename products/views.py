from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework import status
from django.db.models import Q

from .models import Product
from .serializers import ProductSerializer
from common.utils import success_response, error_response



class ProductListAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        queryset = Product.objects.filter(is_active=True).select_related("category")

        # 🔍 Search
        search = request.GET.get("search")
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(description__icontains=search)
            )

        # 🏷️ Filter by category
        category = request.GET.get("category")
        if category:
            queryset = queryset.filter(category__slug=category)

        # 💰 Sort
        sort = request.GET.get("sort")
        if sort == "price_asc":
            queryset = queryset.order_by("price")
        elif sort == "price_desc":
            queryset = queryset.order_by("-price")

        # 📄 Pagination (manual)
        page = int(request.GET.get("page", 1))
        limit = int(request.GET.get("limit", 10))

        start = (page - 1) * limit
        end = start + limit

        total = queryset.count()
        products = queryset[start:end]

        serializer = ProductSerializer(products, many=True)

        return success_response(
            message="Products fetched successfully",
            data={
                "total": total,
                "page": page,
                "limit": limit,
                "results": serializer.data
            }
        )
    

class ProductDetailAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, product_id):
        try:
            product = Product.objects.select_related("category").get(
                id=product_id,
                is_active=True
            )
        except Product.DoesNotExist:
            return error_response(
                message="Product not found",
                status_code=status.HTTP_404_NOT_FOUND
            )

        serializer = ProductSerializer(product)

        return success_response(
            message="Product fetched successfully",
            data=serializer.data
        )