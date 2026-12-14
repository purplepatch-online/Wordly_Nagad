from django.http import HttpResponse
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth.models import User
from apps.quizapp.models import ParticipantDetail, RedeemDetails
from apps.subscription.models import Subscriptions
from .serializers import RedeemedCodeSerializer, RedeemDetailsSerializer

from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import render

# class RedeemCodeAPIView(APIView):
#     authentication_classes = [TokenAuthentication]
#     permission_classes = [IsAuthenticated]
#
#     def put(self, request, format=None):
#         code_to_redeem = request.data.get('code')
#         portal = request.data.get('portal')
#
#         if not code_to_redeem:
#             return Response({"error": "Code is required"}, status=status.HTTP_400_BAD_REQUEST)
#
#         try:
#             # Get the participant detail associated with the provided code and portal
#             participant_detail = ParticipantDetail.objects.get(code=code_to_redeem, company_id=portal)
#
#             # Check if the user redeeming the code has a 'SUCCEEDED' subscription
#             # if not Subscriptions.objects.filter(user=request.user, status='SUCCEEDED').exists():
#             #     return Response({"error": "Your subscription status is not 'SUCCEEDED'"}, status=status.HTTP_400_BAD_REQUEST)
#
#             # Check if the code owner has a 'SUCCEEDED' subscription
#             if not Subscriptions.objects.filter(user=participant_detail.user, status='SUCCEEDED').exists():
#                 return Response({"error": "The code's owner does not have a 'SUCCEEDED' subscription"}, status=status.HTTP_400_BAD_REQUEST)
#
#             # Check if the user is trying to redeem their own code
#             if participant_detail.user == request.user:
#                 return Response({"error": "You cannot redeem your own code"}, status=status.HTTP_400_BAD_REQUEST)
#
#             # Get the redeemer's participant detail
#             redeemer_participant = ParticipantDetail.objects.get(user=request.user, company_id=portal)
#
#             # Check if the user has already redeemed a code
#             if redeemer_participant.redeemed_code:
#                 return Response({"error": "You have already redeemed another code"}, status=status.HTTP_400_BAD_REQUEST)
#
#             # Update points for both the redeemer and the code owner
#             redeemer_participant.redeemed_code = code_to_redeem  # Redeemer's code is updated
#             redeemer_participant.point = (redeemer_participant.point or 0) + 1  # Increment points for redeemer
#             participant_detail.point = (participant_detail.point or 0) + 1  # Increment points for code owner
#
#             # Save the updated participant details for both redeemer and code owner
#             redeemer_participant.save(update_fields=['redeemed_code', 'point'])
#             participant_detail.save(update_fields=['point'])
#
#             # Return the user_id and the redeemed code after successful redemption
#             return Response({
#                 'user_id': redeemer_participant.user.id,
#                 'redeemed_code': redeemer_participant.redeemed_code,
#                 'redeemer_points': redeemer_participant.point,
#                 'code_owner_points': participant_detail.point
#             }, status=status.HTTP_200_OK)
#
#         except ParticipantDetail.DoesNotExist:
#             return Response({"error": "Participant not found"}, status=status.HTTP_404_NOT_FOUND)
#
#         except Exception as e:
#             return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class RedeemCodeAPIView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def put(self, request, format=None):
        code_to_redeem = request.data.get('code')
        portal = request.data.get('portal')

        if not code_to_redeem:
            return Response({"error": "Code is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Validate code existence and ownership
            participant_detail = ParticipantDetail.objects.get(code=code_to_redeem, company_id=portal)
            print(participant_detail)

            # Check if user is trying to redeem their own code
            if participant_detail.user == request.user:
                return Response({"error": "You cannot redeem your own code"}, status=status.HTTP_400_BAD_REQUEST)

            # Get the redeemer's participant detail
            redeemer_participant = ParticipantDetail.objects.get(user=request.user, company_id=portal)

            # Check if the user has already redeemed a code
            if redeemer_participant.redeemed_code:
                return Response({"error": "You have already redeemed another code"}, status=status.HTTP_400_BAD_REQUEST)

            # Mark intent to redeem (but don't award points yet)
            redeemer_participant.redeemed_code = code_to_redeem
            redeemer_participant.save(update_fields=['redeemed_code'])

            return Response({
                'message': 'Code is valid. Proceed to complete subscription.',
                'redeemed_code': code_to_redeem
            }, status=status.HTTP_200_OK)

        except ParticipantDetail.DoesNotExist:
            return Response({"error": "Participant not found"}, status=status.HTTP_404_NOT_FOUND)

def award_points_on_subscription_success(user, portal):
    try:
        # Check if user has redeemed a code and subscription succeeded
        redeemer_participant = ParticipantDetail.objects.get(user=user, company_id=portal)

        if redeemer_participant.redeemed_code and Subscriptions.objects.filter(user=user, status='SUCCEEDED').exists():
            # Get the code owner (the user whose code was redeemed)
            participant_detail = ParticipantDetail.objects.get(code=redeemer_participant.redeemed_code, company_id=portal)

            # Award points to both redeemer and code owner
            redeemer_participant.point = (redeemer_participant.point or 0) + 1
            participant_detail.point = (participant_detail.point or 0) + 1

            # Save the points for both users
            redeemer_participant.save(update_fields=['point'])
            participant_detail.save(update_fields=['point'])

            return {
                'user_id': redeemer_participant.user.id,
                'redeemed_code': redeemer_participant.redeemed_code,
                'redeemer_points': redeemer_participant.point,
                'code_owner_points': participant_detail.point
            }
        else:
            return {"error": "Subscription has not succeeded or no code was redeemed"}

    except ParticipantDetail.DoesNotExist:
        return {"error": "Participant not found"}


class RedeemDetailsAPIView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        logged_in_user = request.user

        response_data = {
            'redeemed_by_others': [],
            'redeemed_by_me': {
                'redeemed_by': [],
                # 'my_redeemed_point': 0
            },
            # 'total_point': 0
        }

        total_redeemed_count = 0

        # Find all codes issued by the logged-in user
        user_codes = ParticipantDetail.objects.filter(user=logged_in_user, code__isnull=False)

        for participant in user_codes:
            # Find users who have redeemed this user's code
            redeemers = ParticipantDetail.objects.filter(redeemed_code=participant.code)
            redeemer_data = [{
                'username': redeemer.user.username,
                'redeemed_at': redeemer.updated_at,
            } for redeemer in redeemers]

            count_redeemed = len(redeemer_data)
            # total_redeemed_count += count_redeemed

            if redeemer_data:
                response_data['redeemed_by_others'].append({
                    'redeemed_by': redeemer_data,
                    # 'total_redeemed_count': count_redeemed
                })

        # Find codes redeemed by the logged-in user
        my_redeemed_codes = ParticipantDetail.objects.filter(user=logged_in_user, redeemed_code__isnull=False)

        for my_code in my_redeemed_codes:
            code_owner = ParticipantDetail.objects.get(code=my_code.redeemed_code)

            response_data['redeemed_by_me']['redeemed_by'].append({
                'username': logged_in_user.username,
                'redeemed_at': my_code.updated_at,
            })

        # response_data['redeemed_by_me']['my_redeemed_point'] = my_redeemed_codes.count()

        # Calculate the total point
        # response_data['total_point'] = total_redeemed_count + response_data['redeemed_by_me']['my_redeemed_point']

        return Response(response_data, status=status.HTTP_200_OK)



# class RedeemDetailsAPIView(APIView):
#     authentication_classes = [TokenAuthentication]
#     permission_classes = [IsAuthenticated]
#     def get(self, request):
#         redeem_details = RedeemDetails.objects.filter(referee=self.request.user)
#         serializer = RedeemDetailsSerializer(redeem_details, many=True)
#         return Response(serializer.data)
#
#     def post(self, request):
#         # Get the logged-in user from the request
#         logged_in_user = request.user
#
#         # Set the user before saving
#         request.data['user'] = logged_in_user.id
#         serializer = RedeemDetailsSerializer(data=request.data)
#
#         # serializer = RedeemDetailsSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class RedeemedByView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Get the current logged-in user from the request
        current_user = request.user

        try:
            # Query the RedeemDetails model to find users who redeemed the current user's code and have point > 0
            redeemed_by_users = (
                RedeemDetails.objects.filter(referee=current_user, point__gt=0)
                .select_related('referral_user')
                .values('referral_user__username', 'created_at')
            )

            # Check if any redeems are found
            if not redeemed_by_users:
                return Response(
                    {'message': 'No users have redeemed your code.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            # Format the response to include usernames and formatted creation dates
            redeemed_by_data = [
                {
                    'username': item['referral_user__username'],
                    'created_at': format(item['created_at'])  # Customize the format as needed
                }
                for item in redeemed_by_users
            ]

            # Return the list of usernames and their redemption times
            return Response(
                redeemed_by_data,  # Returning directly as a list
                status=status.HTTP_200_OK
            )

        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )