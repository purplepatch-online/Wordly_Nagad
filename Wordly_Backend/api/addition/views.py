import datetime
from django.http import JsonResponse
from django.db import connection
from django.utils import timezone
from rest_framework.views import APIView


class AdnetImpressionTrackerAPIView(APIView):
    def get(self, request):

        s_date = request.GET.get('s_date')
        e_date = request.GET.get('e_date')
        c_id = request.GET.get('c_id')

        # Validate and parse dates
        try:
            if not s_date:
                s_date = timezone.now().strftime('%Y-%m-%d')
            else:
                s_date = datetime.datetime.strptime(s_date, '%Y-%m-%d').strftime('%Y-%m-%d')

            if not e_date:
                e_date = timezone.now().strftime('%Y-%m-%d')
            else:
                e_date = datetime.datetime.strptime(e_date, '%Y-%m-%d').strftime('%Y-%m-%d')
        except ValueError:
            return JsonResponse({'error': 'Invalid date format. Use YYYY-MM-DD.'}, status=400)

        # Validate c_id
        if not c_id:
            return JsonResponse({'error': 'c_id parameter is required.'}, status=400)

        # Call the stored procedure with the provided parameters
        try:
            with connection.cursor() as cursor:
                cursor.callproc('adnet_impression_tracker', [s_date, e_date, c_id])
                results = cursor.fetchall()

                # Convert results to JSON format
                data = []
                columns = [col[0] for col in cursor.description]
                for row in results:
                    data.append(dict(zip(columns, row)))

        except Exception as e:
            return JsonResponse({'error': f'Error executing stored procedure: {str(e)}'}, status=500)

        return JsonResponse(data, safe=False)
