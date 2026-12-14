import datetime

from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from rest_framework.views import APIView
from rest_framework.response import Response

from apps.allReportGraph.serializers import RevenueReportGraphSerializer
from apps.campaign.models import PORTAL_LIST
from apps.cms.decorators import AllowedUsersMixin
from apps.report.models import WeeklyRevenueData




class RevenueGraphs(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/allRevenueGraph.html'
    context_object_name = 'revenue'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        s_date = self.request.GET.get('s_date')
        e_date = self.request.GET.get('e_date')
        portals = PORTAL_LIST
        context['portals'] = portals


        return context


class RevenueGraphAPI(APIView):
    def get(self, request):
        portal = request.GET.get('portal', None)

        if not portal:
            return Response({'error': 'Portal ID is required'}, status=400)

        try:
            portal = int(portal)
        except ValueError:
            return Response({'error': 'Invalid portal ID'}, status=400)

        data = WeeklyRevenueData.objects.filter(portal=portal)
        serializer = RevenueReportGraphSerializer(data, many=True)

        return Response(serializer.data, status=200)
