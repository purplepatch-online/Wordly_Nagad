import urllib
from datetime import date

from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db import connection
from django.views.generic import ListView, CreateView
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.reverse import reverse_lazy
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status
import pandas as pd
import requests
import os
from django.conf import settings
from apps.cms.decorators import AllowedUsersMixin
from apps.report.models import InsertEventDailyWinner


class SendSMSAPIView(APIView):
    # authentication_classes = (SessionAuthentication,)
    # permission_classes = (IsAuthenticated,)

    def post(self, request):
        excel_file = request.FILES.get('file')
        message_template = request.data.get('content')

        if not excel_file or not message_template:
            return Response({"error": "Excel file and content are required."}, status=status.HTTP_400_BAD_REQUEST)

        # Set the path for temporary file storage within your project directory
        temp_file_path = os.path.join(settings.BASE_DIR, 'tmp', excel_file.name)

        # Create a temporary directory if it doesn't exist
        if not os.path.exists(os.path.dirname(temp_file_path)):
            os.makedirs(os.path.dirname(temp_file_path))

        # Save the file temporarily
        with open(temp_file_path, 'wb+') as temp_file:
            for chunk in excel_file.chunks():
                temp_file.write(chunk)

        try:
            # Load the Excel file into a DataFrame
            data = pd.read_excel(temp_file_path)
        except Exception as e:
            return Response({"error": f"Error reading Excel file: {e}"}, status=status.HTTP_400_BAD_REQUEST)
        finally:
            # Remove the temp file after reading
            os.remove(temp_file_path)

        # Ensure required columns are present
        required_columns = ['msisdn', 'winAmount']
        for col in required_columns:
            if col not in data.columns:
                return Response({"error": f"Excel file must contain '{col}' column."}, status=status.HTTP_400_BAD_REQUEST)

        # Send SMS to each user
        results = []
        for index, row in data.iterrows():
            msisdn = str(row['msisdn'])
            win_amount = row['winAmount']
            payer = row['payer']  # This is an optional field that can be included in the message

            # Add '0' prefix to MSISDN if not present
            if not msisdn.startswith('0'):
                msisdn = '0' + msisdn

            # Format the message content
            message_content = message_template.replace("{WinAmount}", str(win_amount))

            # SMS API URL
            sms_url = (
                f"http://103.177.125.106:7788/sendtext?"
                f"apikey=79031fb5722d792f&secretkey=60b4e309&callerID=SENDER_ID&toUser={msisdn}"
                f"&messageContent={message_content}"
            )

            # Send the SMS
            try:
                response = requests.get(sms_url)
                if response.status_code == 200:
                    results.append({"MSISDN": msisdn, "status": "Success"})
                else:
                    results.append({"MSISDN": msisdn, "status": "Failed", "details": response.text})
            except Exception as e:
                results.append({"MSISDN": msisdn, "status": "Error", "details": str(e)})

        return Response({"results": results}, status=status.HTTP_200_OK)


class SendSMSView(LoginRequiredMixin, AllowedUsersMixin, CreateView):
    model = InsertEventDailyWinner
    template_name = 'report/pushText.html'
    context_object_name = 'push'
    fields = []

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = "Push SMS"
        return context


class SendTestRenewFailedSMSAPIView(APIView):
    def post(self, request):
            results = []
            msisdn = '1719287725'
            # msisdn = '1962401320'


            # Add '0' prefix to MSISDN if not present
            if not msisdn.startswith('0'):
                msisdn = '0' + msisdn

            # Format the message content
            wordly_message_content = (
                "Wordly খেলায় আপনার স্কোর দুর্দান্ত! আবার খেলুন, "
                "প্রাইজ জেতার সুযোগ হারাবেন না!\n"
                "Play now: https://wordly.quizard.live/"
            )

            message_content = "Memory Match-এ ফিরে আসুন! পাচ্ছেন বিশেষ পুরস্কার!\nPlay now: https://wordly.quizard.live/"

            # SMS API URL
            # sms_url = (
            #     f"http://103.177.125.106:7788/sendtext?"
            #     f"apikey=79031fb5722d792f&secretkey=60b4e309&callerID=SENDER_ID&toUser={msisdn}"
            #     f"&messageContent={message_content}"
            # )

            sms_old_url = (
                f"http://103.177.125.106:7788/sendtext?apikey=79031fb5722d792f"
                f"&secretkey=60b4e309&callerID=SENDER_ID&toUser={msisdn}"
                f"&messageContent=Wordly খেলায় আপনার স্কোর দুর্দান্ত! আবার খেলুন, প্রাইজ জেতার সুযোগ হারাবেন না!\nPlay now: https://wordly.quizard.live/"
            )

            sms_url = (
                f"http://103.177.125.106:7788/sendtext?apikey=79031fb5722d792f"
                f"&secretkey=60b4e309&callerID=SENDER_ID&toUser={msisdn}"
                f"&messageContent=Memory Match-এ ফিরে আসুন! পাচ্ছেন বিশেষ পুরস্কার!\nPlay now: https://wordly.quizard.live/"
            )

            # Send the SMS
            try:
                response = requests.get(sms_old_url)
                if response.status_code == 200:
                    results.append({"MSISDN": msisdn, "status": "Success"})
                else:
                    results.append({"MSISDN": msisdn, "status": "Failed", "details": response.text})
            except Exception as e:
                results.append({"MSISDN": msisdn, "status": "Error", "details": str(e)})

            return Response({"results": results}, status=status.HTTP_200_OK)


####### renew failed ###################
class SendRenewFailedSMSAPIView(APIView):
    def post(self, request):
        sdate = date(2025, 10, 1)
        portal_id = 18
        service_types = ['Wordly', 'SpellingBee', 'MemoryMatch']
        service_types = ['MemoryMatch']
        final_result = []
        results_summary = []

        try:
            with connection.cursor() as cursor:
                for service_type in service_types:
                    print(f"🔹 Processing service type: {service_type}")
                    cursor.callproc('getm_renew_failed_by_date_service', [sdate, portal_id, service_type])

                    # Fetch the first result set
                    query_results = cursor.fetchall()
                    if cursor.description:
                        columns = [col[0] for col in cursor.description]
                        data = [dict(zip(columns, row)) for row in query_results]
                        final_result.extend(data)
                        # print(data)

                    # ⚡ VERY IMPORTANT: advance through any remaining result sets
                    while cursor.nextset():
                        pass

        except Exception as e:
            print(f"❌ Database error: {e}")
            import traceback
            traceback.print_exc()
            return Response({"error": str(e)}, status=500)

        print(f"✅ Total records fetched: {len(final_result)}")

        # If nothing returned, show info
        if not final_result:
            return Response({"message": "No data found from any service."}, status=200)

        messages = {
            "MemoryMatch": [
                (7, "Memory Match-এর নতুন গেম মোড ট্রাই করেছেন? খেলুন, প্রাইজ জিতুন"),
                (3, "আপনার মেমোরি-স্কোর কি এখনও সেরা? ট্রাই করুন! প্রাইজ জিতুন !"),
                (0, "Memory Match-এ ফিরে আসুন! পাচ্ছেন বিশেষ পুরস্কার!")
            ],
            "SpellingBee": [
                (7, "Spelling Bee-তে আপনার জন্য অপেক্ষা করছে পুরস্কার!"),
                (3, "নতুন শব্দ আর চ্যালেঞ্জ এসেছে Spelling Bee-তে! খেলুন, প্রাইজ জিতুন"),
                (0, "স্পেলিং চ্যাম্প হতে পারবেন? খেলুন এখনই সাথে প্রাইজ জিতুন")
            ],
            "Wordly": [
                (7, "ফিরে আসুন Wordly-তে, নতুন রিওয়ার্ড মিস করবেন না!"),
                (3, "আপনার ব্রেন-গেমিং স্কিল পরীক্ষা দিন আবার! প্রাইজ জিতুন Wordly-তে!"),
                (0, "Wordly খেলায় আপনার স্কোর দুর্দান্ত! আবার খেলুন, প্রাইজ জেতার সুযোগ হারাবেন না!")
            ]
        }

        for row in final_result:
            try:
                msisdn = str(row.get('username', ''))
                total_failed_count = row.get('total_failed_count', 0)
                service_type = str(row.get('serviceType', ''))

                if not msisdn.startswith('0'):
                    msisdn = '0' + msisdn

                # pick message
                message_content = ""
                if service_type in messages:
                    for threshold, msg in messages[service_type]:
                        if total_failed_count > threshold:
                            message_content = msg
                            break
                    else:
                        message_content = messages[service_type][-1][1]

                message_content += " Play now: https://wordly.quizard.live/"

                sms_test_url = (
                    f"http://103.177.125.106:7788/sendtext?"
                    f"apikey=222279031fb5722d792f&secretkey=222260b4e309&callerID=SENDER_ID&toUser={msisdn}"
                    f"&messageContent={message_content}"
                )
                sms_url = (
                    f"http://103.177.125.106:7788/sendtext?"
                    f"apikey=79031fb5722d792f&secretkey=60b4e309&callerID=SENDER_ID&toUser={msisdn}"
                    f"&messageContent={message_content}"
                )

                response = requests.get(sms_url)
                results_summary.append({
                    "MSISDN": msisdn,
                    "service": service_type,
                    "status": "Success" if response.status_code == 200 else "Failed",
                    "message": message_content,
                    "http_code": response.status_code
                })
                # print(results_summary)
            except Exception as e:
                print(f"❌ SMS send error for {msisdn}: {e}")
                import traceback
                traceback.print_exc()
                results_summary.append({"MSISDN": msisdn, "status": "Error", "details": str(e)})

        return Response({"results": results_summary}, status=200)


class SendRenewFailedSMSView(LoginRequiredMixin, AllowedUsersMixin, CreateView):
    model = InsertEventDailyWinner
    template_name = 'report/pushRenewFailedText.html'
    context_object_name = 'pushRenewFailed'
    fields = []

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = "Push SMS"
        return context
