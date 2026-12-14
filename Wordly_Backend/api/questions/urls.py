from django.urls import path
from .views import QuestionsAPIView, QuestionsMapAPIView

urlpatterns = [
    path('', QuestionsAPIView.as_view(), name='questions-api'),
    path('questions-map/', QuestionsMapAPIView.as_view(), name='questions-map'),

]
