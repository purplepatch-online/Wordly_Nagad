from django.urls import path
from .views import RulesAPIView, CategoryRulesAPIView

urlpatterns = [
    path('category/', CategoryRulesAPIView.as_view(), name='cat_rules-api'),
    path('', RulesAPIView.as_view(), name='rules-api'),
]
