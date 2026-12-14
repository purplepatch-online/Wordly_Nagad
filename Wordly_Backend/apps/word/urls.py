from django.urls import path
from apps.word.views import *
from quiz_project.urls import router

router.register(r'word',WordViewSet)



urlpatterns = [
    path('word_list/', WordListView.as_view(), name='word_list'),

]