import logging
import statistics



from django.db.models import Q, Sum
import requests
from apps.quizapp.models import *
from .serializers import *
from datetime import date
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import *
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from api.participantProfile.serializers import QuizPlaySummerySerializer, QuizPlayRecordSerializer
from rest_framework import generics
from helpers.crypto import decrypt_payload
import time, datetime

logger = logging.getLogger(__name__)


class ParticipantAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)
    def post(self,request):
        print(self.request.data)
        data = self.request.data.copy()
        data['msisdn'] = self.request.user.username
        try:
            data['useragent'] = request.META.get('HTTP_USER_AGENT', '')
        except:
            data['useragent'] = ''

        try:
            data['domain'] = self.request.META.get('HTTP_REFERER', '')
        except:
            data['domain'] = ''
        try:
            data['origin'] = self.request.META.get('HTTP_ORIGIN', '')
        except:
            data['origin'] = ''
        today = datetime.datetime.now().strftime('%Y-%m-%d')

        # Check if the portal is 15
        portal = data.get('portal')

        # Prevent duplicate entries for the same question on the same day
        question_id = data.get('question')
        # if portal == '15':
        #     if Participant.objects.filter(
        #             msisdn=data['msisdn'],
        #             question_id=question_id,
        #             time_taken__date=today
        #     ).exists():
        #         return Response(
        #             {"detail": "This question has already been answered today."},
        #             status=400
        #         )
        serializer = ParticipantSerializer(data=data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
        return Response(serializer.data)


    def get(self,request):
        company = request.GET.get('portal')
        if company:
            queryset = Participant.objects.filter(company=company)
        else:
            queryset = Participant.objects.all()

        serializer = ParticipantSerializer(queryset,many=True)
        return Response(serializer.data)


class ParticipantAPINewView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)
    def post(self,request):
        print(self.request.data)
        data = self.request.data.copy()
        data['msisdn'] = self.request.user.username
        question_id = data.get('question')
        selected_answer = data.get('selected_answer')
        question = Questions.objects.filter(id=question_id).first()
        answer = question.ans.replace(' ','')
        response = False
        if selected_answer==answer:
            data['is_right']=1
            response=True
        else:
            data['is_right'] = 0
        serializer = ParticipantSerializer(data = data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()
        return Response(response)

    def get(self,request):
        company = request.GET.get('portal')
        if company:
            queryset = Participant.objects.filter(company=company)
        else:
            queryset = Participant.objects.all()
        # queryset = Participant.objects.all()
        serializer = ParticipantSerializer(queryset,many=True)
        return Response(serializer.data)


class MemoryMatchParticipantCreateView(ListCreateAPIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)
    queryset = MemoryMatchParticipant.objects.all()
    serializer_class = MemoryMatchParticipantSerializer

    def get_queryset(self):
        company = self.request.query_params.get('portal')
        msisdn = self.request.query_params.get('msisdn')
        if company:
            queryset = MemoryMatchParticipant.objects.filter(portal=company)
        else:
            queryset = MemoryMatchParticipant.objects.all()
        if msisdn:
            queryset = queryset.filter(msisdn=msisdn)
        return queryset

    def create(self, request, *args, **kwargs):
        # Step 1: Extract the encrypted payload field from the request body
        encrypted_data = request.data.get("data")
        now = timezone.now()

        if not encrypted_data:
            logger.warning("memorymatch called without encrypted 'data' field")
            return Response(
                {"detail": "Missing required field: 'data'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Step 2: Decrypt the AES-256-CBC payload using the shared helper
        try:
            data = decrypt_payload(encrypted_data)
            logger.info("memorymatch payload decrypted for msisdn=%s", data.get("msisdn"))
        except ValueError as exc:
            logger.error("Decryption failed for memorymatch: %s", exc)
            return Response(
                {"detail": "Payload decryption failed. Invalid or tampered data."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Step 3: Inject server-authoritative fields — client values are intentionally ignored
        # msisdn is taken from the authenticated token, not from the decrypted payload,
        # to prevent MSISDN spoofing by a malicious client.
        data["msisdn"] = request.user.username
        data["useragent"] = request.META.get("HTTP_USER_AGENT", "")
        data["domain"] = request.META.get("HTTP_REFERER", "")
        data["origin"] = request.META.get("HTTP_ORIGIN", "")

        logger.debug("memorymatch decrypted payload: %s", data)

        # Step 4: Validate and persist the MemoryMatch participant record
        serializer = MemoryMatchParticipantSerializer(data=data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()

        msisdn = data.get("msisdn")
        user = request.user
        event = data.get("event")
        portal = data.get("portal")
        round_number = data.get("round_number")
        category = data.get("category")

        # CALL SERVICE (clean + reusable)
        is_valid, message = AntiCheatService.validate(
            msisdn, user, event, portal, round_number, category, now
        )


        # Step 5: Create the linked QuizPlaySummery record
        summery = QuizPlaySummery.objects.create(
            msisdn=data["msisdn"],
            category=data["difficulty_level"],
            round_number=data["round_number"],
            event=Rules.objects.filter(pk=data["event"]).first(),
            date=date.today(),
            serviceType="MemoryMatch",
            portal=Company.objects.filter(pk=data["portal"]).first(),

            status = "VALID" if is_valid else "SUSPICIOUS",
            is_valid = is_valid,
            reason_msg = message,
        )
        if summery:
            logger.info("memorymatch QuizPlaySummery created for msisdn=%s", data["msisdn"])
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        logger.error("memorymatch QuizPlaySummery creation failed for msisdn=%s", data["msisdn"])
        return Response("Quiz play summery could not be created", status=status.HTTP_400_BAD_REQUEST)

class QuizSummerySync(APIView):
    def get(self,request):
        this_time = datetime.datetime.now()-datetime.timedelta(minutes=5)
        from_date = datetime.datetime.now()-datetime.timedelta(days=2)
        quizplaysummery = QuizPlaySummery.objects.filter(sync=0,created_at__lt=this_time,created_at__gte=from_date).order_by('-id')
        print(quizplaysummery.count())
        for item in quizplaysummery:
            print(item)
            self.update_player_quiz_summery(instance=item)

        return Response('OK')

    def update_player_quiz_summery(self,instance):
        try:
            data = Participant.objects.filter(msisdn=instance.msisdn, time_taken__icontains=instance.date.strftime('%Y-%m-%d'),
                                          event=instance.event, round_number=instance.round_number)
            print('data',data)
            question_count = data.count()
            if data:
                first_time = data.first().time_taken
                last_time = data.last().time_taken
                difference = (last_time - first_time).total_seconds()
                data = data.values('user', 'msisdn',  'round_number', 'event').annotate(
                    right_count=Sum('is_right'))

                print(data)

                instance.right_count = data[0].get('right_count')
                instance.time_taken = difference
                instance.question_count = question_count
                instance.sync=1
                print(instance.msisdn,data[0].get('right_count'))
                instance.save()
        except:
            pass




class QuizSummerySyncNew(APIView):
    def get(self,request):
        this_time = datetime.datetime.now()-datetime.timedelta(minutes=2)
        from_date = datetime.datetime.now()-datetime.timedelta(minutes=6)
        quizplaysummery = QuizPlaySummery.objects.filter(created_at__lt=this_time,created_at__gte=from_date).order_by('-id')
        print(quizplaysummery.count())
        for item in quizplaysummery:
            print(item)
            self.update_player_quiz_summery(instance=item)

        return Response('OK')

    def update_player_quiz_summery(self,instance):
        try:
            data = Participant.objects.filter(msisdn=instance.msisdn, time_taken__icontains=instance.date.strftime('%Y-%m-%d'),
                                          event=instance.event, round_number=instance.round_number)
            print('data',data)
            question_count = data.count()
            if data:
                first_time = data.first().time_taken
                last_time = data.last().time_taken
                difference = (last_time - first_time).total_seconds()
                data = data.values('user', 'msisdn',  'round_number', 'event').annotate(
                    right_count=Sum('is_right'))

                print(data)

                instance.right_count = data[0].get('right_count')
                instance.time_taken = difference
                instance.question_count = question_count
                # instance.sync=1
                print(instance.msisdn,data[0].get('right_count'))
                instance.save()
        except:
            pass

class QuizSummerySyncByDate(APIView):
    def get(self,request):
        yestarday = (datetime.datetime.now()-datetime.timedelta(days=1)).strftime('%Y-%m-%d')
        date = self.request.query_params.get('date',yestarday)
        this_time = datetime.datetime.strptime(date,'%Y-%m-%d')+datetime.timedelta(days=1)
        from_date = datetime.datetime.strptime(date,'%Y-%m-%d')
        quizplaysummery = QuizPlaySummery.objects.filter(created_at__lt=this_time,created_at__gte=from_date,sync=0).order_by('-id')
        print(quizplaysummery.count())
        for item in quizplaysummery:
            print(item)
            self.update_player_quiz_summery(instance=item)

        return Response('OK')

    def update_player_quiz_summery(self,instance):
        try:
            data = Participant.objects.filter(msisdn=instance.msisdn, time_taken__icontains=instance.date.strftime('%Y-%m-%d'),
                                          event=instance.event, round_number=instance.round_number)
            print('data',data)
            print('instance',instance.msisdn,instance.date,instance.event.id,instance.round_number)
            question_count = data.count()
            if data:
                first_time = data.first().time_taken
                last_time = data.last().time_taken
                difference = (last_time - first_time).total_seconds()
                data = data.values('user', 'msisdn',  'round_number', 'event').annotate(
                    right_count=Sum('is_right'))

                print(data)

                instance.right_count = data[0].get('right_count')
                instance.time_taken = difference
                instance.question_count = question_count
                instance.sync=1
                print(instance.msisdn,data[0].get('right_count'))
                instance.save()
        except:
            pass


class QuizSummerySyncByFiveMinute(APIView):
    def get(self, request):
        while True:
            try:
                now = datetime.datetime.now()
                five_minutes_ago = now - datetime.timedelta(minutes=5)

                today = datetime.date.today()
                hardcoded_date = datetime.datetime.combine(today, datetime.time.min)

                quizplaysummery = QuizPlaySummery.objects.filter(
                    sync=0,
                    created_at__gte=five_minutes_ago,
                    created_at__lt=now
                ).order_by('-id')

                print(f"[{now.strftime('%H:%M:%S')}] Syncing {quizplaysummery.count()} records between {five_minutes_ago} and {now}")

                for item in quizplaysummery:
                    print(item)
                    self.update_player_quiz_summery(instance=item)

            except Exception as e:
                print("Error during sync:", e)

            time.sleep(300)  # প্রতি ৫ মিনিটে চেক করবে (300 সেকেন্ড)

        return Response('OK')  # realistically এখানে পৌঁছাবে না

    def update_player_quiz_summery(self, instance):
        try:
            data = Participant.objects.filter(
                msisdn=instance.msisdn,
                time_taken__icontains=instance.date.strftime('%Y-%m-%d'),
                event=instance.event,
                round_number=instance.round_number
            )

            print('data', data)
            question_count = data.count()

            if data:
                first_time = data.first().time_taken
                last_time = data.last().time_taken
                difference = (last_time - first_time).total_seconds()

                data = data.values('user', 'msisdn', 'round_number', 'event').annotate(
                    right_count=Sum('is_right'))

                instance.right_count = data[0].get('right_count')
                instance.time_taken = difference
                instance.question_count = question_count
                instance.sync = 1
                print(instance.msisdn, data[0].get('right_count'))
                instance.save()
        except Exception as e:
            print("Error in update_player_quiz_summery:", e)


class QuizSummeryScoreFixSync(APIView):
    def get(self,request):
        return Response("OK")
        this_time = datetime.datetime.now()-datetime.timedelta(minutes=5)
        from_date = (datetime.datetime.now()-datetime.timedelta(days=1)).date()
        quizplaysummery = QuizPlaySummery.objects.filter(created_at__lt=this_time,date__gte=from_date).filter(Q(right_count__gt=30)|Q(question_count__gt=30))
        for item in quizplaysummery:
            self.update_player_quiz_summery(quizplay=item)

        return Response('OK')

    def update_player_quiz_summery(self,quizplay):
        try:
            data = Participant.objects.filter(msisdn=quizplay.msisdn, time_taken__icontains=quizplay.date,
                                          event_id=quizplay.event_id, round_number=int(quizplay.round_number)).order_by('id')
            if data:
                data=data[:int(quizplay.event.question_set)]
                first_time = data[0].time_taken
                last_time = data[-1].time_taken
                difference = (last_time - first_time).total_seconds()
                # data = data.values('user', 'msisdn', 'category', 'round_number', 'event').annotate(
                #     right_count=Sum('is_right'))
                right_count = 0
                for d in data:
                    if d.is_right:
                        right_count+=1


                quizplay.right_count = right_count
                quizplay.time_taken = difference
                quizplay.question_count=len(data)
                quizplay.sync=1
                quizplay.save()
        except:
            pass

from datetime import timedelta
from django.utils import timezone


class AntiCheatService:

    MAX_ATTEMPTS_PER_DAY = 100
    MIN_REQUEST_GAP = 1
    MAX_TIME_MISMATCH = 20
    MAX_IDLE_GAP = 300  # 5 minutes

    # allow small rollback because of:
    # retry request / stale frontend state
    MAX_ALLOWED_TIME_ROLLBACK = 10

    @staticmethod
    def parse_seconds(value):

        if value is None:
            return 0

        if isinstance(value, (int, float)):
            return int(value)

        value = str(value).lower().replace("s", "").strip()

        try:
            return int(float(value))
        except:
            return 0

    @staticmethod
    def validate(
        msisdn,
        user,
        event,
        portal,
        round_number,
        category,
        now
    ):

        SCORE_GAMES = {
            "daily",
            "sports",
            "tournament",
            "wordly",
            "bcs",
            "spellingbee"
        }

        TIME_ONLY_GAMES = {
            "memorymatch",
            "sudokueasy",
            "sudokumedium",
            "sudokuhard",
            "sudokuexpert"
        }

        SUDOKU_GAMES = {
            "sudokumedium",
            "sudokuhard",
            "sudokuexpert"
        }

        start = timezone.now().replace(
            hour=0,
            minute=0,
            second=0,
            microsecond=0
        )

        end = start + timedelta(days=1)

        records = QuizPlayRecords.objects.filter(
            event=event,
            portal=portal,
            category=category,
            round_number=round_number,
            created_at__gte=start,
            created_at__lt=end
        ).filter(
            Q(msisdn=msisdn) | Q(user=user)
        ).order_by("created_at")

        records = list(records)

        # -----------------------------------
        # FIRST SUBMISSION
        # -----------------------------------
        if len(records) == 0:
            return False, "first submission"

        consecutive_zero_count = 0
        last_reset_index = -1

        for i, record in enumerate(records):

            tt = AntiCheatService.parse_seconds(record.time_taken)

            # -----------------------------------
            # DETECT RESET ROW (0,0)
            # -----------------------------------

            if tt == 0:
                consecutive_zero_count += 1
                last_reset_index = i

                # ANTI-CHEAT: RESET FLOODING DETECTION
                if consecutive_zero_count > 10:
                    return False, "Suspicious reset flooding"

                continue
            else:
                consecutive_zero_count = 0

        # -----------------------------------
        # START VALIDATION AFTER LAST RESET
        # -----------------------------------
        if last_reset_index >= 0:
            records = records[last_reset_index + 1:]

        # -----------------------------------
        # MAX DAILY LIMIT
        # -----------------------------------
        if len(records) >= AntiCheatService.MAX_ATTEMPTS_PER_DAY:
            return False, "Too many attempts"

        previous = None

        for current in records:

            # -----------------------------------
            # GAME TYPE BASED LOGIC
            # -----------------------------------
            service_type = str(
                current.serviceType or ""
            ).lower()

            current_tt = AntiCheatService.parse_seconds(
                current.time_taken
            )

            current_rc = int(current.right_count or 0)

            # -----------------------------------
            # IGNORE EMPTY START RECORD
            # Example:
            # 0 / 0
            # -----------------------------------
            if current_tt == 0:

                # reset comparison chain
                previous = None
                continue

            # -----------------------------------
            # FIRST VALID GAMEPLAY RECORD
            # -----------------------------------
            if previous is None:
                previous = current
                continue

            previous_tt = AntiCheatService.parse_seconds(
                previous.time_taken
            )

            previous_rc = int(previous.right_count or 0)

            # -----------------------------------
            # COMMON CHECKS
            # -----------------------------------
            creation_gap = (
                current.created_at - previous.created_at
            ).total_seconds()

            # Too fast request
            if (
                    service_type not in SUDOKU_GAMES
                    and creation_gap < AntiCheatService.MIN_REQUEST_GAP
            ):
                return False, "Too fast request"

            # Long idle gap
            if creation_gap > AntiCheatService.MAX_IDLE_GAP:
                previous = current
                continue

            tt_gap = current_tt - previous_tt

            # -----------------------------------
            # TIMER ROLLBACK HANDLING
            # -----------------------------------

            # HARD FAIL
            # Example:
            # 120 -> 20
            if tt_gap < -AntiCheatService.MAX_ALLOWED_TIME_ROLLBACK:
                return False, "Invalid timer rollback"

            # SOFT IGNORE
            # Example:
            # 52 -> 46
            if tt_gap < 0:
                previous = current
                continue

            # -----------------------------------
            # TIMER MANIPULATION CHECK
            # -----------------------------------
            # mismatch = abs(
            #     creation_gap - tt_gap
            # )
            #
            # if mismatch > AntiCheatService.MAX_TIME_MISMATCH:
            #     return False, "Timer manipulation detected"


            if tt_gap > creation_gap * 10:
                return False, "Timer manipulation detected"



            # -----------------------------------
            # SCORE BASED GAMES
            # -----------------------------------
            if service_type in SCORE_GAMES:

                score_gap = (
                    current_rc - previous_rc
                )

                # invalid score rollback
                if score_gap < 0:
                    return False, "Invalid score progression"

                # impossible answer speed
                if tt_gap > 0 and score_gap > 0:

                    speed = score_gap / tt_gap

                    # Example:
                    # 10 answers in 2 seconds
                    if speed > 1.5:
                        return False, "Impossible answer speed"

            # -----------------------------------
            # TIME ONLY GAMES
            # -----------------------------------
            elif service_type in TIME_ONLY_GAMES:

                # already validated above
                pass

            # -----------------------------------
            # UNKNOWN TYPE SAFETY
            # -----------------------------------
            else:

                if creation_gap < 1:
                    return False, "Suspicious fast activity"

            # -----------------------------------
            # UPDATE PREVIOUS
            # -----------------------------------
            previous = current

        return True, "valid"

class QuizPlaySummerSubmissionView(generics.CreateAPIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)
    queryset = QuizPlaySummery.objects.all()
    serializer_class = QuizPlaySummerySerializer


    def create(self, request, *args, **kwargs):
        encrypted_data = request.data.get("data")
        now = timezone.now()

        if not encrypted_data:
            print("quizplay_result_submit called without encrypted 'data' field")
            return Response(
                {"detail": "Missing required field: 'data'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            data = decrypt_payload(encrypted_data)
            print("original payload", data)
        except ValueError as exc:
            print("Decryption failed for quizplay_result_submit: %s", exc)
            return Response(
                {"detail": "Payload decryption failed. Invalid or tampered data."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        data["date"] = datetime.datetime.now().date()

        print("Decrypted quizplay result payload for msisdn=%s", data.get("msisdn"))

        time_taken = data.get("time_taken")

        # validate time_taken first
        # if not time_taken or int(time_taken) <= 0:
        #     return Response(
        #         {
        #             "status": "INVALID",
        #             "message": "Invalid time_taken value"
        #         },
        #         status=status.HTTP_400_BAD_REQUEST
        #     )

        if not time_taken or int(time_taken) <= 0:
            is_valid, message = True, "0s"

        else:
            msisdn = data.get("msisdn")
            user = request.user
            event = data.get("event")
            portal = data.get("portal")
            round_number = data.get("round_number")
            category = data.get("category")
            # CALL SERVICE (clean + reusable)
            is_valid, message = AntiCheatService.validate(
                msisdn, user, event, portal, round_number, category, now
            )

        data["status"] = "VALID" if is_valid else "SUSPICIOUS"
        data["is_valid"] = is_valid
        data["reason_msg"] = message

        serializer = QuizPlaySummerySerializer(data=data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()

        return Response(serializer.data, status=status.HTTP_201_CREATED)

class QuizPlayResultView(generics.CreateAPIView):
        authentication_classes = (TokenAuthentication,)
        permission_classes = (IsAuthenticated,)
        queryset = QuizPlaySummery.objects.all()
        serializer_class = QuizPlaySummerySerializer

        def create(self, request, *args, **kwargs):
            data = self.request.data
            # data["user"] = int(data["user"])
            data["date"] = datetime.datetime.now().date()
            # data["sync"] = 1
            # data["payer"] = request.user.username
            serializer = QuizPlaySummerySerializer(data=data)
            if serializer.is_valid(raise_exception=True):
                serializer.save()

            return Response(serializer.data, status=status.HTTP_201_CREATED)


class QuizPlayRecordView(generics.CreateAPIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)
    queryset = QuizPlayRecords.objects.all()
    serializer_class = QuizPlayRecordSerializer

    # def create(self, request, *args, **kwargs):
    #     encrypted_data = request.data.get("data")
    #
    #     if not encrypted_data:
    #         print("quizplay_result_submit called without encrypted 'data' field")
    #         return Response(
    #             {"detail": "Missing required field: 'data'."},
    #             status=status.HTTP_400_BAD_REQUEST,
    #         )
    #
    #     try:
    #         data = decrypt_payload(encrypted_data)
    #         print("original payload", data)
    #     except ValueError as exc:
    #         print("Decryption failed for quizplay_result_submit: %s", exc)
    #         return Response(
    #             {"detail": "Payload decryption failed. Invalid or tampered data."},
    #             status=status.HTTP_400_BAD_REQUEST,
    #         )
    #
    #     data["date"] = datetime.datetime.now().date()
    #
    #     print("Decrypted quizplay result payload for msisdn=%s", data.get("msisdn"))
    #
    #     serializer = QuizPlayRecordSerializer(data=data)
    #     if serializer.is_valid(raise_exception=True):
    #         serializer.save()
    #
    #     return Response(serializer.data, status=status.HTTP_201_CREATED)

    def create(self, request, *args, **kwargs):
        data = self.request.data
        data["date"] = datetime.datetime.now().date()
        serializer = QuizPlayRecordSerializer(data=data)
        if serializer.is_valid(raise_exception=True):
            serializer.save()

        return Response(serializer.data, status=status.HTTP_201_CREATED)


