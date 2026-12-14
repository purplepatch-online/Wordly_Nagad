from django.urls import path
from . import views

urlpatterns = [
    # other paths
    path('', views.edit_participant_profile, name='edit_participant_profile'),
]