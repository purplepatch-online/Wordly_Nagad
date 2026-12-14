import datetime
import random
from django.db.models import Count, Max
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from apps.cms.models import Questions, Rules, Company
from apps.cms.serializers import QuestionSerializer
from apps.quizapp.models import Participant, QuizPlaySummery
from .serializers import QuestionsSerializer

from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

from quiz_project.authentication import ExpiringTokenAuthentication as TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from datetime import datetime, timedelta
from django.db.models import Max, Q
from django.utils.timezone import now
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
import random
import time
from collections import defaultdict
from itertools import chain

from ..constants import SUB_TOPIC_CATEGORY_ID_LIST


# class QuestionsAPIView(APIView):
#     authentication_classes = (TokenAuthentication,)
#     permission_classes = (IsAuthenticated,)
#
#     def get_excluded_questions(self, msisdn, rules, company, today):
#         if company == '15':
#             three_days_ago = datetime.now() - timedelta(days=3)
#             return Participant.objects.filter(
#                 msisdn=msisdn, time_taken__gte=three_days_ago, event=rules
#             ).values_list('question_id', flat=True)
#         else:
#             return Participant.objects.filter(
#                 msisdn=msisdn, time_taken__gte=today, event=rules
#             ).values_list('question_id', flat=True)
#
#     def get_weighted_questions(self, questions, question_count, company):
#         selected_questions = []
#         for weight in [1, 2, 3, 4, 5, 6]:
#             weightage_questions = list(questions.filter(weightage=weight))
#             if weightage_questions:
#                 if company == '18':
#                     selected_questions.extend(
#                         random.sample(weightage_questions, min(20, len(weightage_questions)))
#                     )
#                 else:
#                     selected_questions.extend(weightage_questions)
#
#                 if len(selected_questions) >= question_count:
#                     break
#         return selected_questions[:question_count]
#
#     def get(self, request):
#         rules = request.GET.get('rules')
#         company = request.GET.get('portal')
#         msisdn = self.request.user.username
#         today = datetime.now().strftime('%Y-%m-%d')
#
#         round_number = Participant.objects.filter(
#             msisdn=msisdn, time_taken__icontains=today, event=rules
#         ).aggregate(Max('round_number'))['round_number__max'] or 0
#         round_number += 1
#
#         # Get company-specific rules
#         company_rules = Rules.objects.filter(company_id=company, status='active').first()
#         specific_rule = Rules.objects.filter(id=rules, status='active', company_id=company).first()
#
#         if not company_rules or not specific_rule:
#             return Response({"error": "Invalid rules or company."}, status=status.HTTP_400_BAD_REQUEST)
#
#         # Fetch questions based on company rules
#         category = specific_rule.category if isinstance(specific_rule.category, list) else [specific_rule.category]
#         question_count = int(specific_rule.question_set)
#         questions = Questions.objects.filter(company_id=company, category_id__in=category, status='approved')
#
#         # Exclude already answered questions
#         excluded_questions = self.get_excluded_questions(msisdn, rules, company, today)
#         if len(excluded_questions) + question_count <= questions.count():
#             questions = questions.exclude(id__in=excluded_questions)
#
#         # Select questions based on weightage
#         selected_questions = self.get_weighted_questions(questions, question_count, company)
#
#         participant_instances = [
#             {
#                 "msisdn": msisdn,
#                 "question": question.id,
#                 "selected_answer": 'N/A',
#                 "is_right": 0,
#                 "round_number": round_number,
#                 "user": self.request.user.id,
#                 "event": specific_rule.id,
#             }
#             for question in selected_questions
#         ]
#
#         # Serialize and respond
#         serializer = QuestionsSerializer(selected_questions, many=True)
#         QuizPlaySummery.objects.create(
#             round_number=round_number,
#             msisdn=msisdn,
#             event=specific_rule,
#             date=datetime.now().date(),
#         )
#
#         return Response(serializer.data, content_type='application/json', status=status.HTTP_200_OK)


class QuestionsAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get_excluded_questions(self, msisdn, rules, company, today):
        if company == '15':
            three_days_ago = datetime.now() - timedelta(days=3)
            return Participant.objects.filter(
                msisdn=msisdn, time_taken__gte=three_days_ago, event=rules
            ).values_list('question_id', flat=True)
        else:
            return Participant.objects.filter(
                msisdn=msisdn, time_taken__gte=today, event=rules
            ).values_list('question_id', flat=True)

    def get_weighted_questions(self, questions, question_count, company, rules):
        from time import time
        t0 = time()

        # New length-based grouping for event/rules 67 (English) / 79 (Bangla)
        if str(rules) in ('67', '79'):
            group_specs = [
                (10, 3),      # 1-10  -> exactly 3 letters
                (15, 4),      # 11-25 -> exactly 4 letters
                (20, 5),      # 26-45 -> exactly 5 letters
                (15, 6),   # 46-60 -> 6+ letters (None = gte)
            ]

            selected_ids = []
            for count, weightage in group_specs:
                if weightage is None:
                    group_qs = list(questions.filter(weightage__gte=6).values_list('id', flat=True))
                else:
                    group_qs = list(questions.filter(weightage=weightage).values_list('id', flat=True))

                selected_ids.extend(
                    random.sample(group_qs, min(count, len(group_qs)))
                )

            question_map = Questions.objects.in_bulk(selected_ids)
            selected_questions = [question_map[question_id] for question_id in selected_ids]
            print(f"[Length Grouped] Selected {len(selected_questions)} in {time() - t0:.3f}s")
            return selected_questions

        # Existing logic for all other rules — unchanged
        all_ids = list(questions.values_list('id', flat=True))

        if not all_ids:
            return []

        total_question_count = question_count

        if company in ('15', '20', '21'):
            easy_count = question_count
            hard_count = question_count // 3
            medium_count = hard_count * 2
            total_question_count = easy_count + medium_count + hard_count

        selected_ids = random.sample(all_ids, min(question_count, len(all_ids)))
        selected_questions = list(Questions.objects.filter(id__in=selected_ids))

        if company == '15':
            selected_questions.sort(key=lambda q: q.weightage)

        print(f"[Random Fast] Selected {len(selected_questions)} in {time() - t0:.3f}s")
        return selected_questions

    def get_weighted_questions_by_level(self, questions, question_count, company):
        from time import time
        t0 = time()

        # Apply weighted logic only for company = 15
        if company != 15 or question_count <= 0:
            return []

        # Calculate counts
        easy_count = question_count
        hard_count = question_count // 3
        medium_count = hard_count * 2

        # Filter company
        questions = questions.filter(company=15)

        # Weightage-based difficulty
        easy_qs = list(questions.filter(weightage__gte=2))
        medium_qs = list(questions.filter(weightage__gte=3))
        hard_qs = list(questions.filter(weightage__gte=4))

        selected_questions = []

        # Random sampling
        selected_questions.extend(
            random.sample(easy_qs, min(easy_count, len(easy_qs)))
        )
        selected_questions.extend(
            random.sample(medium_qs, min(medium_count, len(medium_qs)))
        )
        selected_questions.extend(
            random.sample(hard_qs, min(hard_count, len(hard_qs)))
        )

        print(
            f"[Weighted Random] Selected level 2 {len(selected_questions)} questions "
            f"in {time() - t0:.3f}s"
        )

        return selected_questions

    def get(self, request):
        rules = request.GET.get('rules')
        company = request.GET.get('portal')
        child_company = request.GET.get('child_portal')
        sub_topic = request.GET.get('sub_topic')
        ondemand = request.GET.get('ondemand',0)
        msisdn = self.request.user.username
        today = datetime.now().strftime('%Y-%m-%d')

        round_number = Participant.objects.filter(
            msisdn=msisdn, time_taken__gte=datetime.strptime(today, '%Y-%m-%d'),
            time_taken__lt=datetime.strptime(today, '%Y-%m-%d') + timedelta(days=1), event=rules
        ).aggregate(Max('round_number'))['round_number__max'] or 0
        round_number += 1


        # Get company-specific rules
        company_rules = Rules.objects.filter(company_id=company, status='active').first()
        specific_rule = Rules.objects.filter(id=rules, status='active', company_id=company).first()
        # specific_rule = Rules.objects.filter(events='BCS প্রস্তুতি').first()

        if not company_rules or not specific_rule:
            return Response({"error": "Invalid rules or company."}, status=status.HTTP_400_BAD_REQUEST)

        # Fetch questions based on company rules
        category = specific_rule.category if isinstance(specific_rule.category, list) else [specific_rule.category]
        question_count = int(specific_rule.question_set)
        # Special category override for child portal 21
        # if (
        #         specific_rule
        #         and specific_rule.events == 'রামাদান কুইজ'
        #         and str(child_company) == '21'
        # ):
        #     category = [1, 4, 5, 6, 7, 8, 9, 10, 11, 21]

        if (
                specific_rule
                and specific_rule.events == 'BCS প্রস্তুতি'
                # and (specific_rule.events == 'BCS প্রস্তুতি' or specific_rule.events ==  'স্পোর্টস কুইজ' )
                and sub_topic
        ):
            category = SUB_TOPIC_CATEGORY_ID_LIST.get(sub_topic, [])

        questions = Questions.objects.filter(company_id=company, category_id__in=category, status='approved')


        # print("specific_rule",specific_rule.events)
        #
        # categories = questions.values_list(
        #     'category_id',
        #     flat=True
        # ).distinct()
        #
        # print(list(categories))


        # Exclude already answered questions (before slicing)
        # excluded_questions = self.get_excluded_questions(msisdn, rules, company, today)
        # questions = questions.exclude(id__in=excluded_questions)

        # Select questions based on weightage (after excluding)
        selected_questions = self.get_weighted_questions(questions, question_count, company, rules)

        if company == '18':
            for question in selected_questions:
                question.question = "".join(question.question.split())

        participant_instances = [
            {
                "msisdn": msisdn,
                "question": question.id,
                "selected_answer": 'N/A',
                "is_right": 0,
                "round_number": round_number,
                "user": self.request.user.id,
                "event": specific_rule.id,
            }
            for question in selected_questions
        ]

        # Serialize and respond
        serializer = QuestionsSerializer(selected_questions, many=True)
        QuizPlaySummery.objects.create(
            round_number=round_number,
            msisdn=msisdn,
            event=specific_rule,
            date=datetime.now().date(),
            portal_id=company,
            ondemand=ondemand,
        )

        return Response(serializer.data, content_type='application/json', status=status.HTTP_200_OK)



###### latest api required #########
class QuestionsMapAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    # def get_excluded_questions(self, msisdn, rules, company, today):
    #     if company == '15':
    #         three_days_ago = datetime.now() - timedelta(days=3)
    #         return Participant.objects.filter(
    #             msisdn=msisdn, time_taken__gte=three_days_ago, event=rules
    #         ).values_list('question_id', flat=True)
    #     else:
    #         return Participant.objects.filter(
    #             msisdn=msisdn, time_taken__gte=today, event=rules
    #         ).values_list('question_id', flat=True)

    def get_excluded_questions(self, msisdn, rules, company, today):

        if company == '15':
            # Last 3 days including today
            start_date = (datetime.now() - timedelta(days=2)).date()

            question_sets = QuizPlaySummery.objects.filter(
                msisdn=msisdn,
                event_id=rules,
                date__gte=start_date
            ).values_list('round_questions', flat=True)

        else:
            question_sets = QuizPlaySummery.objects.filter(
                msisdn=msisdn,
                event_id=rules,
                date=today
            ).values_list('round_questions', flat=True)

        # Remove empty arrays and flatten all question lists
        excluded_questions = list(
            set(
                int(q)
                for q in chain.from_iterable(
                    qs for qs in question_sets if qs
                )
                if '_' not in str(q)
            )
        )

        return excluded_questions

    def get_weighted_questions(self, questions, question_count, company):
        from time import time
        t0 = time()

        # Step 1: Get all matching IDs (this is fast)
        all_ids = list(questions.values_list('id', flat=True))

        if not all_ids:
            return []

        total_question_count = question_count

        if company == '15':
            # Calculate counts
            easy_count = question_count
            hard_count = question_count // 3
            medium_count = hard_count * 2
            total_question_count = easy_count + medium_count + hard_count


        # Step 2: Pick random IDs
        selected_ids = random.sample(all_ids, min(total_question_count, len(all_ids)))

        # Step 3: Fetch only the selected ones
        selected_questions = list(Questions.objects.filter(id__in=selected_ids))

        if company == '15':
            selected_questions.sort(key=lambda q: q.weightage)

        print(f"[Random Fast] Selected {len(selected_questions)} in {time() - t0:.3f}s")
        return selected_questions


    def get(self, request):
        rules = request.GET.get('rules')
        company = request.GET.get('portal')
        child_company = request.GET.get('child_portal')
        sub_topic = request.GET.get('sub_topic')
        ondemand = request.GET.get('ondemand',0)
        msisdn = self.request.user.username
        today = datetime.now().strftime('%Y-%m-%d')

        round_number = Participant.objects.filter(
            msisdn=msisdn, time_taken__icontains=today, event=rules
        ).aggregate(Max('round_number'))['round_number__max'] or 0
        round_number += 1

        # Get company-specific rules
        company_rules = Rules.objects.filter(company_id=company, status='active').first()
        specific_rule = Rules.objects.filter(id=rules, status='active', company_id=company).first()

        if not company_rules or not specific_rule:
            return Response({"error": "Invalid rules or company."}, status=status.HTTP_400_BAD_REQUEST)

        # Fetch questions based on company rules
        category = specific_rule.category if isinstance(specific_rule.category, list) else [specific_rule.category]
        question_count = int(specific_rule.question_set)

        # Special category override for child portal 21
        if (
                specific_rule
                and specific_rule.events == 'রামাদান কুইজ'
                and str(child_company) == '21'
        ):
            category = [1, 4, 5, 6, 7, 8, 9, 10, 11, 21]

        if (
                specific_rule
                and specific_rule.events == 'BCS প্রস্তুতি'
                # and (specific_rule.events == 'BCS প্রস্তুতি' or specific_rule.events ==  'স্পোর্টস কুইজ' )
                and sub_topic
        ):
            category = SUB_TOPIC_CATEGORY_ID_LIST.get(sub_topic, [])

        questions = Questions.objects.filter(company_id=company, category_id__in=category, status='approved')


        # Exclude already answered questions (before slicing)
        excluded_questions = self.get_excluded_questions(msisdn, rules, company, today)
        questions = questions.exclude(id__in=excluded_questions)

        # Select questions based on weightage (after excluding)
        selected_questions = self.get_weighted_questions(questions, question_count, company)

        if company == '18':
            for question in selected_questions:
                question.question = "".join(question.question.split())

        participant_instances = [
            {
                "msisdn": msisdn,
                "question": question.id,
                "selected_answer": 'N/A',
                "is_right": 0,
                "round_number": round_number,
                "user": self.request.user.id,
                "event": specific_rule.id,
            }
            for question in selected_questions
        ]

        # Serialize and respond
        serializer = QuestionsSerializer(selected_questions, many=True)
        QuizPlaySummery.objects.create(
            round_number=round_number,
            msisdn=msisdn,
            event=specific_rule,
            date=datetime.now().date(),
            portal_id=company,
            ondemand=ondemand,
        )

        return Response(serializer.data, content_type='application/json', status=status.HTTP_200_OK)









