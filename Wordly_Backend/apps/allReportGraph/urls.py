from django.urls import path

from apps.allReportGraph.views import RevenueGraphAPI, RevenueGraphs
from quiz_project.urls import router


urlpatterns = [
    path('revenueGraphs/', RevenueGraphs.as_view(), name='revenueGraphs'),
    path('revenueGraphAPI/', RevenueGraphAPI.as_view(), name='revenueGraphAPI'),

]
