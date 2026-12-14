from api.constants import DOMAIN
import requests
from datetime import datetime, timedelta
from django.core.mail import EmailMultiAlternatives
from django.db import connection
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from quiz_project.settings import EMAIL_RECIPIENTS_TEST, EMAIL_RECIPIENTS_PRODUCTION


class CampaignReportMailWordly(APIView):
    template_name = 'mails/campaignReportMailWordly.html'

    def get(self, request):
        previous_date = (datetime.today() - timedelta(days=1)).strftime('%Y-%m-%d')

        # Fetch data from API
        api_url = f"{DOMAIN}/api/postback/new/?sdate={previous_date}&edate={previous_date}&portal=18"
        try:
            response = requests.get(api_url)
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as e:
            return Response({"error": str(e)}, status=500)

        # Render email template
        context = {"data": data, "date": previous_date}
        html_content = render_to_string(self.template_name, context)
        text_content = strip_tags(html_content)
        text_content = f"Campaign Report - {previous_date}\n\n" + text_content

        # Send email
        subject = f"Campaign Report - {previous_date} | Wordly"
        from_email = settings.EMAIL_HOST_USER

        email = EmailMultiAlternatives(subject, text_content, from_email, EMAIL_RECIPIENTS_PRODUCTION)
        email.attach_alternative(html_content, "text/html")
        email.send()

        return Response({"message": "Email sent successfully!"})


class WeeklyRevenueGrowthAPIView(APIView):
    def get(self, request, *args, **kwargs):
        portal_id = request.query_params.get('portal', None)

        if not portal_id:
            return Response({"error": "Portal ID is required."}, status=status.HTTP_400_BAD_REQUEST)

        query = """
        SELECT *
        FROM `report_weeklyrevenuedata`
        WHERE portal = %s
        ORDER BY id DESC
        LIMIT 4;
        """

        # Execute the query
        with connection.cursor() as cursor:
            cursor.execute(query, [portal_id])

            # Fetch the results and column names
            result = cursor.fetchall()
            column_names = [desc[0] for desc in cursor.description]  # Now it works, as we're fetching first

        # Check if result is empty
        if not result:
            return Response({"error": "No data found for the given portal."}, status=status.HTTP_404_NOT_FOUND)

        # Convert result into a dictionary (or list of dicts)
        result_dict = [dict(zip(column_names, row)) for row in result]

        return Response(result_dict, status=status.HTTP_200_OK)


class RevenueGrowthMail(APIView):
    template_name = 'mails/revenueGrowth.html'

    def get(self, request):
        api_base_url = f"{DOMAIN}/mails/weeklyRevenueGrowth/"
        portals = [15, 18]
        all_data = {}


        for portal in portals:
            try:
                response = requests.get(f"{api_base_url}?portal={portal}")
                response.raise_for_status()
                all_data[portal] = response.json()
            except requests.RequestException as e:
                return Response({"error": f"Failed to fetch data for portal {portal}: {str(e)}"}, status=500)


        context = {"data": all_data}
        html_content = render_to_string(self.template_name, context)
        text_content = strip_tags(html_content)


        subject = "Weekly Revenue Growth Report"
        from_email = settings.EMAIL_HOST_USER

        email = EmailMultiAlternatives(subject, text_content, from_email, EMAIL_RECIPIENTS_TEST)
        # email = EmailMultiAlternatives(subject, text_content, from_email, EMAIL_RECIPIENTS_PRODUCTION)
        email.attach_alternative(html_content, "text/html")
        email.send()
        return Response({"message": "Email sent successfully!"})
