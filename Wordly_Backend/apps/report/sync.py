from datetime import datetime, timedelta

import requests
from django.db import connection
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.report.serializers import activitySerializer


class ActivityLogSync(APIView):
    def get(self,request):
        day = int(self.request.query_params.get('day',1))
        date = (datetime.now()-timedelta(days=day)).strftime('%Y-%m-%d')
        url = f'https://api.quizard.live/activity-logs/all_log?date={date}'
        response = requests.get(url)
        data = response.json()
        print(data)
        # aaa = self.data_insert(data)
        # print(aaa)
        # return Response(data)
        serializer = activitySerializer(data=data,many=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def data_insert(self,data):
        data=self.data_sql_serialize(data)
        print(data)
        # try:
        with connection.cursor() as cursor:
            # cursor.executemany("""INSERT INTO report_activitylog VALUES (`msisdn`,`date`,`source_url`,`page_name`,`cid`,`useragent`,`count`,`ip`,`company`) (%s,%s,%s,%s,%s,%s,%s,%s,%s)""", data)
            cursor.execute("""INSERT INTO report_activitylog VALUES (`msisdn`,`date`,`source_url`,`page_name`,`cid`,`useragent`,`count`,`ip`,`company`) (%s,%s,%s,%s,%s,%s,%s,%s,%s)""", data[0])
        # except:
        #     pass

    def data_sql_serialize(self,data):
        tuple_list = [(item['msisdn'], item['date'], item['source_url'], item['page_name'], item['cid'],
                       item['useragent'], item['count'], item['ip'], item['company']) for item in data]

        return tuple_list

