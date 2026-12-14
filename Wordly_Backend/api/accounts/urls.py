from django.urls import path

from .views import ParticipantLogoutView

# api/login/ is answered by apps.nagad (code-by-SMS login); see api.accounts.views.
urlpatterns = [
    path('logout/', ParticipantLogoutView.as_view(), name='logout'),
]
