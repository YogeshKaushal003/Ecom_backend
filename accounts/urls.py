from django.urls import path
from .views import *

urlpatterns = [
    path("register/", RegisterAPIView.as_view(), name="register"),
    path("login/", LoginAPIView.as_view()),
    path("profile/", ProfileAPIView.as_view()),
    path("refresh/", RefreshTokenAPIView.as_view()), 
     

]