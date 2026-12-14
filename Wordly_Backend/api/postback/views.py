import datetime

from django.http import JsonResponse
from django.db import connection
from rest_framework.views import APIView

class PostbackAPIView(APIView):
    def get(self, request):
        # Get parameters from the GET request
        sDate = request.GET.get('sDate')
        eDate = request.GET.get('eDate')
        vendorId = request.GET.get('vendorId',0)
        portalId = request.GET.get('portalId',15)
        # c_id = request.GET.get('c_id',0)
        if not sDate:
            sDate = datetime.datetime.today().strftime('%Y-%m-%d')
        if not eDate:
            eDate = datetime.datetime.today().strftime('%Y-%m-%d')


        with connection.cursor() as cursor:
            # cursor.callproc('Campaign_breakdown', [s_date, e_date, vendor_id])
            cursor.callproc('PostbackSP', [sDate, eDate, vendorId, portalId])
            results = cursor.fetchall()

            # Convert results to JSON format
            data = []
            columns = [col[0] for col in cursor.description]
            for row in results:
                data.append(dict(zip(columns, row)))


        return JsonResponse(data, safe=False)



class NewPostbackAPIView(APIView):
    def get(self, request):
        sdate = request.GET.get('sdate')
        edate = request.GET.get('edate')
        portal = request.GET.get('portal', 15)
        if not sdate:
            sdate = datetime.datetime.today().strftime('%Y-%m-%d')
        if not edate:
            edate = datetime.datetime.today().strftime('%Y-%m-%d')


        with connection.cursor() as cursor:
            cursor.callproc('postbacksp_new', [sdate, edate, portal])
            results = cursor.fetchall()

            # Convert results to JSON format
            data = []
            columns = [col[0] for col in cursor.description]
            for row in results:
                data.append(dict(zip(columns, row)))


        return JsonResponse(data, safe=False)