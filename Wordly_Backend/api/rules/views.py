from rest_framework.views import APIView
from rest_framework.response import Response
from apps.cms.models import Rules
from quiz_project.settings import UNLIMITED
from .serializers import RulesSerializer


from quiz_project.authentication import ExpiringTokenAuthentication as TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
# class RulesAPIView(APIView):
#     def post(self, request):
#         serializer = RulesSerializer(data=request.data)
#         if serializer.is_valid(raise_exception=True):
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors, status=400)
#
#     def get(self, request):
#         queryset = Rules.objects.filter(status='active')
#         serializer = RulesSerializer(queryset, many=True)
#         return Response(serializer.data)


class RulesAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = ()
    def post(self, request):
        event_id = request.data.get('id')
        serializer = RulesSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save(event_id=event_id)
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

    def get(self, request):
        if self.request.user.username in UNLIMITED:
            print('OK')
        company_id = request.GET.get('portal')
        is_event = request.GET.get('is_event')
        event_id = request.GET.get('event_id')
        if is_event is None or is_event == 'True':
            is_event_filter = True
        else:
            is_event_filter = is_event.lower() == 'False'

        queryset = Rules.objects.filter(status='active', is_event=is_event_filter, company_id=company_id)

        if event_id:
            queryset = queryset.filter(id=event_id)

        serializer = RulesSerializer(queryset, many=True)

        data = serializer.data.copy()
        if self.request.user.username in UNLIMITED:
            for item in data:
                item['round'] = 100
        return Response(data)

class CategoryRulesAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = ()

    def post(self, request):
        serializer = RulesSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

    def get(self, request):
        if self.request.user.username in UNLIMITED:
            print('OK')
        company_id = request.GET.get('portal')
        queryset = Rules.objects.filter(status='active', is_event='False', company_id=company_id)

        serializer = RulesSerializer(queryset, many=True)

        data = serializer.data.copy()
        if self.request.user.username in UNLIMITED:
            for item in data:
                item['round'] = 100
        return Response(data)