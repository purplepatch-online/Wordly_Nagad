from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view
from apps.quizapp.models import ParticipantDetail
from .serializers import ParticipantProfileSerializer

from apps.cms.models import *
from apps.quizapp.models import *

from quiz_project.authentication import ExpiringTokenAuthentication as TokenAuthentication
from rest_framework.permissions import IsAuthenticated


@api_view(['POST', 'GET', 'PUT'])
def edit_participant_profile(request):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)
    print(request.user)

    try:
        user = request.user
        company_id = request.query_params.get('portal')
        if not company_id:
            return Response({"error": "portal is required"}, status=status.HTTP_400_BAD_REQUEST)
        print(user,request.user.id, company_id)
        participant_profile = ParticipantDetail.objects.filter(user=user, company_id=company_id).first()
        if not participant_profile:
            participant_profile = ParticipantDetail.objects.create(user=user, company_id=company_id)
    except ParticipantDetail.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    print(participant_profile.user,participant_profile.company)
    serializer = ParticipantProfileSerializer(participant_profile, data=request.data,partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)