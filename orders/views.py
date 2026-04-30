from django.db import transaction
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from cart.models import Cart, CartItem
from .models import Order, OrderItem
from .serializers import OrderSerializer
from common.utils import success_response, error_response

class CreateOrderAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user

        try:
            cart = Cart.objects.get(user=user)
            cart_items = cart.items.select_related("product")

            if not cart_items.exists():
                return error_response("Cart is empty")

            with transaction.atomic():

                total_amount = 0
                order = Order.objects.create(user=user, total_amount=0)

                for item in cart_items:
                    product = item.product

                    # 🔴 STOCK VALIDATION (CRITICAL)
                    if item.quantity > product.stock:
                        raise Exception(f"{product.name} out of stock")

                    # 🔻 Deduct stock
                    product.stock -= item.quantity
                    product.save()

                    # 💰 Calculate total
                    subtotal = product.price * item.quantity
                    total_amount += subtotal

                    # 🧾 Create order item (snapshot)
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        price=product.price,
                        quantity=item.quantity
                    )

                # Update total
                order.total_amount = total_amount
                order.save()

                # 🧹 Clear cart
                cart_items.delete()

            return success_response(
                message="Order placed successfully",
                data={"order_id": order.id},
                status_code=status.HTTP_201_CREATED
            )

        except Cart.DoesNotExist:
            return error_response("Cart not found")

        except Exception as e:
            return error_response(str(e))
        
class OrderListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        orders = request.user.orders.prefetch_related("items").all()

        serializer = OrderSerializer(orders, many=True)

        return success_response(
            message="Orders fetched successfully",
            data=serializer.data
        )
    
class OrderDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):
        try:
            order = request.user.orders.prefetch_related("items").get(id=order_id)
        except Order.DoesNotExist:
            return error_response("Order not found", status_code=404)

        serializer = OrderSerializer(order)

        return success_response(
            message="Order fetched successfully",
            data=serializer.data
        )