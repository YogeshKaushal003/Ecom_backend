from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .models import Cart, CartItem
from products.models import Product
from .serializers import CartSerializer
from common.utils import success_response, error_response

def get_or_create_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart

class CartAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cart = get_or_create_cart(request.user)

        serializer = CartSerializer(cart)

        return success_response(
            message="Cart fetched successfully",
            data=serializer.data
        )
    
class AddToCartAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        product_id = request.data.get("product_id")
        quantity = int(request.data.get("quantity", 1))

        if quantity <= 0:
            return error_response("Quantity must be greater than 0")

        try:
            product = Product.objects.get(id=product_id, is_active=True)
        except Product.DoesNotExist:
            return error_response("Product not found")

        if quantity > product.stock:
            return error_response("Quantity exceeds available stock")

        cart = get_or_create_cart(request.user)

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={"quantity": quantity}
        )

        if not created:
            cart_item.quantity += quantity

            if cart_item.quantity > product.stock:
                return error_response("Total quantity exceeds stock")

            cart_item.save()

        return success_response("Item added to cart")

class UpdateCartItemAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, item_id):
        quantity = int(request.data.get("quantity", 1))

        if quantity <= 0:
            return error_response("Quantity must be greater than 0")

        try:
            item = CartItem.objects.get(
                id=item_id,
                cart__user=request.user
            )
        except CartItem.DoesNotExist:
            return error_response("Cart item not found")

        if quantity > item.product.stock:
            return error_response("Quantity exceeds stock")

        item.quantity = quantity
        item.save()

        return success_response("Cart item updated")

class RemoveCartItemAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, item_id):
        try:
            item = CartItem.objects.get(
                id=item_id,
                cart__user=request.user
            )
        except CartItem.DoesNotExist:
            return error_response("Cart item not found")

        item.delete()

        return success_response("Item removed from cart")