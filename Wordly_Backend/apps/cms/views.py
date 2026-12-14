from datetime import timezone
from io import BytesIO

from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.shortcuts import get_object_or_404

from django.contrib.auth.backends import BaseBackend
from django.contrib.auth import get_user_model
from django.views import View
import pandas as pd
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Count
from openpyxl import load_workbook
from rest_framework import viewsets, status
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.settings import api_settings
from rest_framework.views import APIView

from .resources import QuestionResource
from django.contrib import messages
from django.http import HttpResponse, HttpResponseForbidden, JsonResponse

from django.views.generic.list import ListView
from django.views.generic.detail import DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView, FormView
from django.urls import reverse_lazy

from django.contrib.auth.views import LoginView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, authenticate
from django.contrib.auth.mixins import UserPassesTestMixin

from .forms import QuestionForm, RuleForm, CompanyForm, CategoryForm, WeightageForm, CategoryRuleForm, QuizRuleForm
from .forms import RegistrationForm, LoginForm

from django.core.mail import send_mail
from django.views.generic import FormView

from .models import Questions, Rules, Company, APPROVE_STATUS, Category, Weightage, RULES_STATUS, ERulesDetails, \
    EVENT_TYPE
from .models import User
import random

from .serializers import UserSerializer, QuestionSerializer, RuleSerializer, CategorySerializer, WeightageSerializer, \
    QuizRulesSerializer

from .decorators import AllowedUsersMixin
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.decorators import login_required

from ..campaign.models import Adnetwork, Campaign, PORTAL_LIST
import datetime
from django.utils import timezone

from ..quizapp.models import QuizPlaySummery
from ..report.models import RevenueReport
from quiz_project.authentication import ExpiringTokenAuthentication as TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from quiz_project.settings import UNLIMITED
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from datetime import datetime
from django.db.models import Q
import datetime


class RegisterViewSet(viewsets.ModelViewSet):
    http_method_names = ['post']
    queryset = User.objects.none()
    serializer_class = UserSerializer

    authentication_classes = ()  # Add this line
    permission_classes = ()  # Add this line

    def create(self, request, *args, **kwargs):
        user_data = request.data
        data = {
            'username': user_data.get('username', None),
            'email': user_data.get('email', None),
            # 'first_name': user_data.get('name', None),
            'password': make_password(user_data.get('password', None)),
            # 'password2': user_data.get('password2', None),
        }
        # if user_data.get('mobile', None):
        #     if User.objects.filter(username=user_data.get('mobile', None)).exists():
        #         raise ValidationError({'error': 'This prone is already in use'})
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        # otp = OTPGenerate.token(self, user_data.get('mobile', None))
        return Response(serializer.data)

    def perform_create(self, serializer):
        serializer.save()


class CustomLoginView(FormView):
    template_name = 'registration/cms_login_new.html'
    form_class = LoginForm
    success_url = reverse_lazy('home_analytics')

    def form_valid(self, form):
        username = form.cleaned_data['username']
        password = form.cleaned_data['password']
        user = authenticate(username=username, password=password)

        if user is not None:
            login(self.request, user)
            return super().form_valid(form)
        else:
            form.add_error(None, 'Invalid username or password')
            return self.form_invalid(form)

    def get_success_url(self):
        return self.success_url


class RegisterPage(CreateView):
    template_name = 'registration/cms_register.html'
    form_class = RegistrationForm
    redirect_authenticated_user = True
    success_url = reverse_lazy('cms_login')
    model = User

    def form_valid(self, form):
        user = form.save()
        print(user)
        if user is not None:
            login(self.request, user)
        return super(RegisterPage, self).form_valid(form)

    def form_invalid(self, form):
        print(form)
        return super(RegisterPage, self).form_valid(form)

    def get(self, *args, **kwargs):
        if self.request.user.is_authenticated:
            return redirect('questions')
        return super(RegisterPage, self).get(*args, **kwargs)


class HomeAnalytics(LoginRequiredMixin, AllowedUsersMixin, ListView):
    template_name = 'cms/home_analytics.html'

    def get_queryset(self):
        return None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        company_count = Company.objects.count()
        admin_count = User.objects.filter(groups__name='admin').count()

        current_date = datetime.datetime.now().date()
        previous_date = current_date - datetime.timedelta(days=1)

        active_user_count = User.objects.filter(last_login__date=current_date).distinct().count()
        active_player_count = QuizPlaySummery.objects.filter(date=current_date).values('msisdn').distinct().count()

        active_campaign_count = Campaign.objects.filter(status='active').count()
        # total_churn = RevenueReport.objects.filter(date=current_date).first().Churn
        failed_attempt = RevenueReport.objects.filter(date=current_date)
        if failed_attempt.exists():
            failed_attempt = failed_attempt.first().FailedPayment
        else:
            failed_attempt = 0

        paid_activation_campaign = RevenueReport.objects.filter(date=current_date)
        if paid_activation_campaign.exists():
            paid_activation_campaign = paid_activation_campaign.first().PaidSubscription
        else:
            paid_activation_campaign = 0

        paid_activation_organic = RevenueReport.objects.filter(date=current_date)
        if paid_activation_organic.exists():
            paid_activation_organic = paid_activation_organic.first().OrganicSubscription
        else:
            paid_activation_organic = 0

        total_base = RevenueReport.objects.filter(date=current_date)
        if total_base.exists():
            total_base = total_base.first().ClosingBase
        else:
            total_base = 0

        subscription = RevenueReport.objects.filter(date=current_date)
        if subscription.exists():
            subscription = subscription.first().Subscription
        else:
            subscription = 0

        paid_subscription = RevenueReport.objects.filter(date=current_date)
        if paid_subscription.exists():
            paid_subscription = paid_subscription.first().PaidSubscription
        else:
            paid_subscription = 0

        unpaid_activation = subscription - paid_subscription
        total_renewPayment = RevenueReport.objects.filter(date=current_date)
        if total_renewPayment.exists():
            total_renewPayment = total_renewPayment.first().RenewPayment
        else:
            total_renewPayment = 0

        organic_renewPayment = RevenueReport.objects.filter(date=current_date)
        if organic_renewPayment.exists():
            organic_renewPayment = organic_renewPayment.first().OrganicRenewPayment
        else:
            organic_renewPayment = 0

        adnetwork_renewPayment = total_renewPayment - organic_renewPayment
        admin_users = User.objects.filter(groups__name='admin')
        admin_info = [{'name': user.get_full_name(), 'email': user.email} for user in admin_users]

        total_questions = Questions.objects.count()

        total_adnetwork = Adnetwork.objects.count()

        total_campaign = Campaign.objects.count()

        pending_count = Questions.objects.filter(status='pending').count()
        approved_count = Questions.objects.filter(status='approved').count()
        rejected_count = Questions.objects.filter(status='rejected').count()

        context['pending_count'] = pending_count
        context['approved_count'] = approved_count
        context['rejected_count'] = rejected_count

        context['company_count'] = company_count
        context['admin_count'] = admin_count
        context['admins'] = admin_info
        context['total_questions'] = total_questions
        context['total_adnetwork'] = total_adnetwork
        context['total_campaign'] = total_campaign
        context['active_campaign_count'] = active_campaign_count
        context['active_user_count'] = active_user_count
        # context['total_churn'] = total_churn
        context['failed_attempt'] = failed_attempt
        context['paid_activation_campaign'] = paid_activation_campaign
        context['paid_activation_organic'] = paid_activation_organic
        context['subscription'] = subscription
        context['paid_subscription'] = paid_subscription
        context['unpaid_activation'] = unpaid_activation
        context['organic_renewPayment'] = organic_renewPayment
        context['adnetwork_renewPayment'] = adnetwork_renewPayment
        context['active_player_count'] = active_player_count
        context['total_base'] = total_base
        return context


class Home(LoginRequiredMixin, AllowedUsersMixin, ListView):
    template_name = 'cms/home.html'

    def get_queryset(self):
        return None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        company_count = Company.objects.count()
        admin_count = User.objects.filter(groups__name='admin').count()

        current_date = datetime.datetime.now().date()
        active_user_count = User.objects.filter(last_login__date=current_date).count()

        active_campaign_count = Campaign.objects.filter(status='active').count()
        today_revenue = RevenueReport.objects.filter(date=current_date).first()

        total_churn = 0
        failed_attempt = 0
        paid_activation_campaign = 0
        paid_activation_organic = 0
        subscription = 0
        paid_subscription = 0
        total_renewPayment = 0
        organic_renewPayment = 0

        if today_revenue:
            total_churn = today_revenue.Churn
            failed_attempt = today_revenue.FailedPayment
            paid_activation_campaign = today_revenue.PaidSubscription
            paid_activation_organic = today_revenue.OrganicSubscription

            subscription = today_revenue.Subscription
            paid_subscription = today_revenue.PaidSubscription

            total_renewPayment = today_revenue.RenewPayment
            organic_renewPayment = today_revenue.OrganicRenewPayment

        unpaid_activation = subscription - paid_subscription

        adnetwork_renewPayment = total_renewPayment - organic_renewPayment
        admin_users = User.objects.filter(groups__name='admin')
        admin_info = [{'name': user.get_full_name(), 'email': user.email} for user in admin_users]

        total_questions = Questions.objects.count()

        total_adnetwork = Adnetwork.objects.count()

        total_campaign = Campaign.objects.count()

        pending_count = Questions.objects.filter(status='pending').count()
        approved_count = Questions.objects.filter(status='approved').count()
        rejected_count = Questions.objects.filter(status='rejected').count()

        context['pending_count'] = pending_count
        context['approved_count'] = approved_count
        context['rejected_count'] = rejected_count

        context['company_count'] = company_count
        context['admin_count'] = admin_count
        context['admins'] = admin_info
        context['total_questions'] = total_questions
        context['total_adnetwork'] = total_adnetwork
        context['total_campaign'] = total_campaign
        context['active_campaign_count'] = active_campaign_count
        context['active_user_count'] = active_user_count
        # context['total_churn'] = total_churn
        context['failed_attempt'] = failed_attempt
        context['paid_activation_campaign'] = paid_activation_campaign
        context['paid_activation_organic'] = paid_activation_organic
        context['subscription'] = subscription
        context['paid_subscription'] = paid_subscription
        context['unpaid_activation'] = unpaid_activation
        context['organic_renewPayment'] = organic_renewPayment
        context['adnetwork_renewPayment'] = adnetwork_renewPayment
        return context


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Questions.objects.all()
    serializer_class = QuestionSerializer

    authentication_classes = (SessionAuthentication,)
    permission_classes = ()

    def get_queryset(self):
        user = self.request.user

        if user.is_superuser:
            return Questions.objects.all()

        if user.groups.filter(name='admin').exists():
            if hasattr(user, 'profile') and user.profile.company:
                company = user.profile.company
                self.queryset = Questions.objects.filter(company=company)
            else:
                self.queryset = Questions.objects.none()
        else:
            self.queryset = Questions.objects.filter(user=user)

        return self.queryset

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user, company=self.request.user.profile.company)

    def get_success_headers(self, data):
        try:
            return {'Location': str(data[api_settings.URL_FIELD_NAME])}
        except (TypeError, KeyError):
            return {}

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', True)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        if getattr(instance, '_prefetched_objects_cache', None):
            instance._prefetched_objects_cache = {}

        return Response(serializer.data)


class QuestionList(LoginRequiredMixin, PermissionRequiredMixin, AllowedUsersMixin, ListView):
    # allowed_roles = ['admin', 'content writer']
    permission_required = 'cms.view_questions'
    model = Questions
    template_name = 'cms/questions_list.html'
    context_object_name = 'questions'
    queryset = Questions.objects.all()

    def get_queryset(self):
        user = self.request.user
        last_30_days = timezone.now() - timedelta(days=30)

        if user.is_superuser:
            return Questions.objects.filter(created_at__gte=last_30_days)

        if user.groups.filter(name='admin').exists():
            if hasattr(user, 'profile') and user.profile.company:
                company = user.profile.company
                self.queryset = Questions.objects.filter(company=company, created_at__gte=last_30_days)
            else:
                self.queryset = Questions.objects.none()
        else:
            company = user.profile.company
            self.queryset = Questions.objects.filter(company=company, created_at__gte=last_30_days)

        return self.queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['all_status'] = [status[0] for status in APPROVE_STATUS]
        all_categories = Category.objects.values_list('name', flat=True).distinct()
        context['all_categories'] = all_categories
        context['is_superuser'] = self.request.user.is_superuser
        context['is_admin'] = self.request.user.groups.filter(name='admin').exists()
        portals = PORTAL_LIST
        context['portals'] = portals

        return context

    # def handle_excel_upload(self, file):
    #     try:
    #         df = pd.read_excel(file)
    #         # print("categories",categories.encode("utf-8"))
    #         # print(df)
    #         print('OK')
    #         for index, row in df.iterrows():
    #             try:
    #                 category = Category.objects.filter(name=row['category']).first()
    #             except Category.DoesNotExist:
    #                 print(f"Category '{row['category']}' doesnot exist.")
    #
    #             question = row['question']
    #             category = category.id
    #             options_nub = row['options_nub']
    #             option1 = row['option1']
    #             option2 = row['option2']
    #             option3 = row['option3']
    #             option4 = row['option4']
    #             ans = row['ans']
    #             weightage = row['weightage']
    #             time_allocated = row['time_allocated']
    #
    #             try:
    #                 Questions.objects.create(
    #                     user=self.request.user,
    #                     question=question,
    #                     category_id=category,
    #                     options_nub=options_nub,
    #                     option1=option1,
    #                     option2=option2,
    #                     option3=option3,
    #                     option4=option4,
    #                     ans=ans,
    #                     weightage=weightage,
    #                     time_allocated=time_allocated,
    #                     company=self.request.user.profile.company,
    #                 )
    #             except:
    #                 pass
    #     except Exception as e:
    #         print(f"Error reading excel file: {e}")

    # def post(self, request, *args, **kwargs):
    #     if 'myfile' in request.FILES:
    #         myfile = request.FILES['myfile']
    #         self.handle_excel_upload(myfile)
    #         return redirect(reverse_lazy('questions'))
    #     return redirect(reverse_lazy('questions'))




# class QuestionFilterApiView(APIView):
#     # permission_classes = [IsAuthenticated]
#
#     def get(self, request):
#         sdate = request.GET.get('sdate')
#         edate = request.GET.get('edate')
#         portal = request.GET.get('portal')
#         status = request.GET.get('status', 'rejected')
#         category = request.GET.get('category')
#
#         # Validate and convert dates
#         try:
#             sdate = datetime.strptime(sdate, '%Y-%m-%d').date() if sdate else datetime.now().date()
#             edate = datetime.strptime(edate, '%Y-%m-%d').date() if edate else datetime.now().date()
#         except ValueError:
#             return Response({'error': 'Invalid date format. Use YYYY-MM-DD'}, status=400)
#
#         # Start filtering
#         filters = Q(created_at__date__range=(sdate, edate))
#
#         if portal:
#             filters &= Q(company_id=int(portal))
#         if status:
#             filters &= Q(status=status)
#         if category:
#             filters &= Q(category_id=int(category))
#
#         questions = Questions.objects.filter(filters)
#         serializer = QuestionSerializer(questions, many=True)
#
#         return Response(serializer.data)


class UploadQuestionsAPI(APIView):
    def post(self, request):
        file = request.FILES.get('file')
        if not file:
            return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Load the Excel file using pandas
            df = pd.read_excel(file)

            # Validate required columns
            required_columns = ['company_id', 'user_id', 'category_id', 'question', 'option1', 'option2', 'ans',
                                'time_allocated', 'status']
            if not all(col in df.columns for col in required_columns):
                return Response({"error": f"Missing columns in the file. Required columns are {required_columns}"},
                                status=status.HTTP_400_BAD_REQUEST)

            # Process each row and create Question instances in chunks
            questions = []
            with transaction.atomic():
                for index, row in df.iterrows():
                    company = Company.objects.get(id=row['company_id'])
                    user = User.objects.get(id=row['user_id'])
                    category = Category.objects.get(id=row['category_id'])

                    question = Questions(
                        company=company,
                        user=user,
                        category=category,
                        question=row['question'],
                        option1=row['option1'],
                        option2=row['option2'],
                        option3=row.get('option3', None),
                        option4=row.get('option4', None),
                        ans=row['ans'],
                        time_allocated=row['time_allocated'],
                        status=row['status'],
                        options_nub=row.get('options_nub', None),
                        weightage=row.get('weightage', [])
                    )
                    questions.append(question)

                # Bulk create to optimize database queries
                Questions.objects.bulk_create(questions, batch_size=100)

            return Response({"success": "Questions uploaded successfully"}, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class QuestionUploadAPI(APIView):
    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsAuthenticated,)

    def handle_excel_upload(self, file):
        print(self.request.user)
        faulty_questions = []
        try:
            df = pd.read_excel(file)
            print('OK')
            for index, row in df.iterrows():
                try:
                    category = Category.objects.filter(name=row['category']).first()
                    if not category:
                        raise ValueError(f"Category '{row['category']}' does not exist.")

                    question = row['question']
                    category_id = category.id
                    options_nub = row['options_nub']
                    option1 = row['option1']
                    option2 = row['option2']
                    option3 = row['option3']
                    option4 = row['option4']
                    ans = row['ans']
                    weightage = row['weightage']
                    time_allocated = row['time_allocated']

                    data = {
                        "user": self.request.user.id,
                        "question": question,
                        "category_id": category_id,
                        "options_nub": options_nub,
                        "option1": option1,
                        "option2": option2,
                        "option3": option3,
                        "option4": option4,
                        "ans": ans.capitalize(),
                        "weightage": weightage,
                        "time_allocated": time_allocated,
                        "company": self.request.user.profile.company.id,
                    }

                    serializer = QuestionSerializer(data=data)
                    serializer.is_valid(raise_exception=True)
                    serializer.save()
                    print('created')
                except Exception as error:
                    print('Unable to create', question, error)
                    faulty_questions.append({
                        "index": index,
                        "question": row.get('question'),
                        "error": str(error)
                    })
            return df.to_json(orient='records', force_ascii=False), faulty_questions
        except Exception as e:
            print(f"Error reading excel file: {e}")
            return f"Error reading excel file: {e}", []

    def post(self, request):
        excelfile = self.request.FILES['myfile']
        print(excelfile)
        data, faulty_questions = self.handle_excel_upload(excelfile)

        if faulty_questions:
            # Generate an Excel file with the faulty questions
            faulty_df = pd.DataFrame(faulty_questions)
            output = BytesIO()
            with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                faulty_df.to_excel(writer, index=False, sheet_name='Faulty Questions')
            output.seek(0)

            response = HttpResponse(output,
                                    content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            response['Content-Disposition'] = 'attachment; filename=faulty_questions.xlsx'
            return response

        return Response(data)


import pandas as pd
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from django.db import transaction
from .models import Questions, Category, Weightage  # Import your models


class FileUploadAPI(APIView):
    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        print("Files received:", request.FILES)
        file = request.FILES.get('myfile')
        if not file:
            return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Load the Excel file using pandas
            df = pd.read_excel(file)

            # Validate required columns for the Campaign model
            required_columns = ['category', 'weightage', 'question', 'options_nub', 'option1', 'option2', 'option3',
                                'option4', 'ans', 'time_allocated']
            if not all(col in df.columns for col in required_columns):
                return Response({"error": f"Missing columns in the file. Required columns are {required_columns}"},
                                status=status.HTTP_400_BAD_REQUEST)

            # Get the logged-in user from the request token
            user = request.user
            profile = getattr(user, 'profile', None)
            if not profile:
                return Response({"error": "User does not have an associated profile."},
                                status=status.HTTP_400_BAD_REQUEST)
            company = profile.company

            if not company:
                return Response({"error": "User does not have an associated company."},
                                status=status.HTTP_400_BAD_REQUEST)


            for index, row in df.iterrows():
                category = Category.objects.get(name=row['category']) if pd.notna(row['category']) else None
                weightage = {}
                if pd.notna(row['weightage']):
                    try:
                        weightage = pd.eval(row['weightage'])
                    except Exception as e:
                        return Response({"error": f"Invalid JSON format for weightage at row {index}: {str(e)}"},
                                        status=status.HTTP_400_BAD_REQUEST)


                _, created = Questions.objects.get_or_create(
                    company=company,
                    question=row['question'],
                    defaults={
                        'user': user,
                        'category': category,
                        'options_nub': row['options_nub'],
                        'option1': row['option1'],
                        'option2': row['option2'],
                        'option3': row['option3'],
                        'option4': row['option4'],
                        'ans': row['ans'],
                        'weightage': weightage,
                        'time_allocated': row['time_allocated'],
                    }
                )
                if not created:
                    print(f"Skipped duplicate question: {row['question']} at row {index}")

            return Response({"success": "Questions uploaded successfully, duplicates were skipped."},
                            status=status.HTTP_201_CREATED)

        except Category.DoesNotExist:
            return Response({"error": f"Category '{row['category']}' does not exist."},
                            status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


# class FileUploadAPI(APIView):
#     authentication_classes = (SessionAuthentication,)
#     permission_classes = (IsAuthenticated,)
#
#     def post(self, request):
#         print("Files received:", request.FILES)
#
#         file = request.FILES.get('myfile')
#         if not file:
#             return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)
#
#         try:
#             df = pd.read_excel(file)
#
#             required_columns = ['category', 'weightage', 'question', 'options_nub', 'option1', 'option2', 'option3',
#                                 'option4', 'ans', 'time_allocated']
#             if not all(col in df.columns for col in required_columns):
#                 return Response({"error": f"Missing columns in the file. Required columns are {required_columns}"},
#                                 status=status.HTTP_400_BAD_REQUEST)
#
#             user = request.user
#             profile = getattr(user, 'profile', None)
#             if not profile:
#                 return Response({"error": "User does not have an associated profile."},
#                                 status=status.HTTP_400_BAD_REQUEST)
#             company = profile.company
#
#             if not company:
#                 return Response({"error": "User does not have an associated company."},
#                                 status=status.HTTP_400_BAD_REQUEST)
#
#             for index, row in df.iterrows():
#                 # Ensure category exists
#                 category = None
#                 if pd.notna(row['category']):
#                     try:
#                         category = Category.objects.get(name=row['category'])
#                     except Category.DoesNotExist:
#                         return Response({"error": f"Category '{row['category']}' does not exist."},
#                                         status=status.HTTP_400_BAD_REQUEST)
#
#                 weightage = {}
#                 if pd.notna(row['weightage']):
#                     try:
#                         weightage = pd.eval(row['weightage'])  # Use eval to convert string to dictionary
#                     except Exception as e:
#                         return Response({"error": f"Invalid JSON format for weightage at row {index}: {str(e)}"},
#                                         status=status.HTTP_400_BAD_REQUEST)
#
#                 # Check for existing question first
#                 question_exists = Questions.objects.filter(company=company, question=row['question']).exists()
#
#                 if question_exists:
#                     print(f"Duplicate question skipped: {row['question']} at row {index}")
#                 else:
#                     # Create the new question object
#                     question = Questions.objects.create(
#                         company=company,
#                         question=row['question'],
#                         user=user,
#                         category=category,
#                         options_nub=row['options_nub'],
#                         option1=row['option1'],
#                         option2=row['option2'],
#                         option3=row['option3'],
#                         option4=row['option4'],
#                         ans=row['ans'],
#                         weightage=weightage,
#                         time_allocated=row['time_allocated'],
#                     )
#
#             return Response({"success": "Questions uploaded successfully, duplicates were skipped."},
#                             status=status.HTTP_201_CREATED)
#
#         except Category.DoesNotExist:
#             return Response({"error": f"Category '{row['category']}' does not exist."},
#                             status=status.HTTP_400_BAD_REQUEST)
#         except Exception as e:
#             return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class FileUploadAPI(APIView):
    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        print("Files received:", request.FILES)

        file = request.FILES.get('myfile')
        if not file:
            return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            df = pd.read_excel(file)

            required_columns = ['category', 'weightage', 'question', 'options_nub', 'option1', 'option2', 'option3',
                                'option4', 'ans', 'time_allocated']
            if not all(col in df.columns for col in required_columns):
                return Response({"error": f"Missing columns in the file. Required columns are {required_columns}"},
                                status=status.HTTP_400_BAD_REQUEST)

            user = request.user
            profile = getattr(user, 'profile', None)
            if not profile:
                return Response({"error": "User does not have an associated profile."},
                                status=status.HTTP_400_BAD_REQUEST)
            company = profile.company

            if not company:
                return Response({"error": "User does not have an associated company."},
                                status=status.HTTP_400_BAD_REQUEST)

            for index, row in df.iterrows():
                category = None
                if pd.notna(row['category']):
                    try:
                        category_name = row['category'].strip()
                        category = Category.objects.get(name=category_name)
                    except Category.DoesNotExist:
                        return Response({"error": f"Category '{row['category']}' does not exist."},
                                        status=status.HTTP_400_BAD_REQUEST)

                weightage = {}
                if pd.notna(row['weightage']):
                    try:
                        weightage = pd.eval(row['weightage'])
                    except Exception as e:
                        return Response({"error": f"Invalid JSON format for weightage at row {index}: {str(e)}"},
                                        status=status.HTTP_400_BAD_REQUEST)

                question_text = row['question']
                if company.id == 18:
                    question_text = "".join(question_text.split())

                question_exists = Questions.objects.filter(company=company, question=question_text).exists()

                if question_exists:
                    print(f"Duplicate question skipped: {question_text} at row {index}")
                else:
                    question = Questions.objects.create(
                        company=company,
                        question=question_text,
                        user=user,
                        category=category,
                        options_nub=row['options_nub'],
                        option1=row['option1'],
                        option2=row['option2'],
                        option3=row['option3'],
                        option4=row['option4'],
                        ans=row['ans'],
                        weightage=weightage,
                        time_allocated=row['time_allocated'],
                    )

            return Response({"success": "Questions uploaded successfully, duplicates were skipped."},
                            status=status.HTTP_201_CREATED)

        except Category.DoesNotExist:
            return Response({"error": f"Category '{row['category']}' does not exist."},
                            status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class QuestionCreate(LoginRequiredMixin, AllowedUsersMixin, CreateView):
    model = Questions
    template_name = 'cms/question_create.html'
    success_url = reverse_lazy('questions')
    form_class = QuestionForm

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['weightages'] = Weightage.objects.all()
        # Filter weightages by the company of the logged-in user
        # user = self.request.user
        # if hasattr(user, 'profile') and user.profile.company:
        #     company = user.profile.company
        #     context['weightages'] = Weightage.objects.filter(company=company)
        # else:
        #     context['weightages'] = Weightage.objects.all()
        return context

    def form_valid(self, form):
        # Check if the question already exists
        question_text = form.cleaned_data.get('question')
        existing_question = Questions.objects.filter(question__iexact=question_text).exists()

        if existing_question:
            messages.warning(self.request, 'A similar question already exists!')
            return self.form_invalid(form)

        form.instance.user = self.request.user
        return super(QuestionCreate, self).form_valid(form)


class QuestionUpdate(LoginRequiredMixin, AllowedUsersMixin, UpdateView):
    # allowed_roles = ['admin', 'content writer']
    model = Questions
    template_name = 'cms/question_update.html'
    form_class = QuestionForm
    success_url = reverse_lazy('questions')
    context_object_name = 'questions'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['questions'] = self.object
        context['categories'] = Category.objects.all()
        # Get all weightages for the specific company
        company_id = self.object.company.id if self.object.company else None
        context['weightages'] = Weightage.objects.filter(company=company_id)

        return context


class DeleteView(LoginRequiredMixin, AllowedUsersMixin, DeleteView):
    # allowed_roles = ['admin', 'content writer']
    model = Questions
    context_object_name = 'question'
    success_url = reverse_lazy('questions')


class CategoryRuleViewSet(viewsets.ModelViewSet):
    queryset = Rules.objects.all()
    serializer_class = RuleSerializer

    authentication_classes = (SessionAuthentication,)
    permission_classes = ()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user, company=self.request.user.profile.company)

    def get_success_headers(self, data):
        try:
            return {'Location': str(data[api_settings.URL_FIELD_NAME])}
        except (TypeError, KeyError):
            return {}



class RulesViewSet(viewsets.ModelViewSet):
    queryset = Rules.objects.all()
    serializer_class = RuleSerializer

    def get_queryset(self):
        company_id = self.request.query_params.get('portal')

        if not company_id:
            return Rules.objects.none()

        queryset = super().get_queryset().filter(status='active', company_id=company_id)

        return queryset

    def create(self, request, *args, **kwargs):
        event_id = self.request.query_params.get('event_id')
        portal_id = self.request.query_params.get('portal')

        # Fetch Company instance
        company_instance = get_object_or_404(Company, id=portal_id)

        # Determine the user to assign
        if portal_id == '19':
            user_instance = get_object_or_404(User, id=43441)
            weightage = ['12', '13', '14', '15', '16']
            banner_url = 'https://ms.quizard.live/bkash-quiz-banner/bpl.png'
            event_type = 'engageX'
            events = 'engageX'
            category = ['2']
        else:
            if not request.user.is_authenticated:
                return Response({"detail": "Authentication credentials were not provided."},
                                status=status.HTTP_403_FORBIDDEN)
            user_instance = request.user
            weightage = request.data.get('weightage', [])
            banner_url = request.data.get('banner_url')
            event_type = request.data.get('event_type')
            events = request.data.get('events')
            category = request.data.get('category', [])

        # Process Rules data
        if portal_id == '19':
            rules_data = {
                'company': company_instance,
                'user': user_instance,
                'category': category,
                'is_event': True,
                'weightage': weightage,
                'event_type': event_type,
                'events': events,
                'round': request.data.get('round'),
                'question_set': request.data.get('question_set'),
                'passing_score': request.data.get('passing_score', 0),
                'allocated_time': request.data.get('allocated_time', 0),
                'banner_url': banner_url,
                'status': 'active',
            }
        else:
            rules_data = {
                'company': company_instance,
                'user': user_instance,
                'category': request.data.get('category', []),
                'is_event': True,
                'weightage': request.data.get('weightage', []),
                'event_type': request.data.get('event_type'),
                'events': request.data.get('events'),
                'round': request.data.get('round'),
                'question_set': request.data.get('question_set'),
                'passing_score': request.data.get('passing_score', 0),
                'allocated_time': request.data.get('allocated_time', 0),
                'banner_url': request.data.get('banner_url'),
                'status': 'active',
            }

        # Update or create the Rules entry
        rules_instance, created = Rules.objects.update_or_create(
            id=event_id,
            defaults=rules_data
        )

        # Process ERulesDetails data
        erules_details_data = {
            'quiz_name': request.data.get('quiz_name'),
            'theme': request.data.get('theme'),
            'logo': request.data.get('logo') or None,
            'logo_position': request.data.get('logo_position'),
            'language': request.data.get('language'),
            'type': request.data.get('type'),
            'tcText': request.data.get('tcText'),
        }

        # Update or create the ERulesDetails instance
        ERulesDetails.objects.update_or_create(
            rules=rules_instance,
            defaults=erules_details_data
        )

        # Serialize and return the response
        serializer = RuleSerializer(rules_instance)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        event_id = self.request.query_params.get('event_id')
        portal_id = self.request.query_params.get('portal')

        # Fetch Company instance
        company_instance = get_object_or_404(Company, id=portal_id)

        # Determine the user to assign
        if portal_id == '19':
            user_instance = get_object_or_404(User, id=43441)
            weightage = ['12', '13', '14', '15', '16']
            banner_url = 'https://ms.quizard.live/bkash-quiz-banner/bpl.png'
            event_type = 'engageX'
            events = 'engageX'
            category = ['2']
        else:
            if not request.user.is_authenticated:
                return Response({"detail": "Authentication credentials were not provided."},
                                status=status.HTTP_403_FORBIDDEN)
            user_instance = request.user
            weightage = request.data.get('weightage', [])
            banner_url = request.data.get('banner_url')
            event_type = request.data.get('event_type')
            events = request.data.get('events')
            category = request.data.get('category', [])

        # Process Rules data
        if portal_id == '19':
            rules_data = {
                'company': company_instance,
                'user': user_instance,
                'category': category,  # Use pre-set category
                'is_event': True,
                'weightage': weightage,  # Use pre-set weightage
                'event_type': event_type,  # Use pre-set event_type
                'events': events,  # Use pre-set events
                'round': request.data.get('round'),
                'question_set': request.data.get('question_set'),
                'passing_score': request.data.get('passing_score', 0),
                'allocated_time': request.data.get('allocated_time', 0),
                'banner_url': banner_url,  # Use pre-set banner_url
                'status': 'active',
            }
        else:
            rules_data = {
                'company': company_instance,
                'user': user_instance,
                'category': request.data.get('category', []),
                'is_event': True,
                'weightage': request.data.get('weightage', []),
                'event_type': request.data.get('event_type'),
                'events': request.data.get('events'),
                'round': request.data.get('round'),
                'question_set': request.data.get('question_set'),
                'passing_score': request.data.get('passing_score', 0),
                'allocated_time': request.data.get('allocated_time', 0),
                'banner_url': request.data.get('banner_url'),
                'status': 'active',
            }

        # Update Rules instance
        for attr, value in rules_data.items():
            setattr(instance, attr, value)
        instance.save()

        # Process ERulesDetails data
        erules_details_data = {
            'quiz_name': request.data.get('quiz_name'),
            'theme': request.data.get('theme'),
            'logo': request.data.get('logo') or None,
            'logo_position': request.data.get('logo_position'),
            'language': request.data.get('language'),
            'type': request.data.get('type'),
            'tcText': request.data.get('tcText'),
        }

        # Update or create the ERulesDetails instance
        ERulesDetails.objects.update_or_create(
            rules=instance,
            defaults=erules_details_data
        )

        # Serialize and return the response
        serializer = RuleSerializer(instance)
        return Response(serializer.data, status=status.HTTP_200_OK)


from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter


class QuizRulesViewSet(viewsets.ModelViewSet):
    queryset = Rules.objects.all()
    serializer_class = QuizRulesSerializer

    def get_queryset(self):
        company_id = self.request.query_params.get('portal')
        status = self.request.query_params.get('status')
        event_type = self.request.query_params.get('event_type')

        if company_id:
            self.queryset = self.queryset.filter(company_id=company_id)
        if status:
            self.queryset = self.queryset.filter(status=status)
        if event_type:
            self.queryset = self.queryset.filter(event_type=event_type)

        return self.queryset

    def create(self, request, *args, **kwargs):
        data = request.data.copy()
        print(data.get('colorPalette'))

        category = data.get('category').split(',')
        for i in range(len(category)):
            # Converts each element to an integer
            category[i] = int(category[i])

        del data['category']

        data['category']=category

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def perform_create(self, serializer):
        serializer.save()

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', True)

        data = request.data.copy()
        category = data.get('category').split(',')
        for i in range(len(category)):
            # Converts each element to an integer
            category[i] = int(category[i])

        del data['category']

        data['category'] = category

        instance = self.get_object()
        serializer = self.get_serializer(instance, data=data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        if getattr(instance, '_prefetched_objects_cache', None):
            instance._prefetched_objects_cache = {}

        return Response(serializer.data)


class CategoryRulesList(LoginRequiredMixin, AllowedUsersMixin, ListView):
    model = Rules
    template_name = 'cms/cat_rules_list.html'
    context_object_name = 'cat_rules'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['all_status'] = [status[0] for status in RULES_STATUS]
        context['selected_status'] = self.request.GET.get('status', '')
        all_companies = Company.objects.values_list('name', flat=True)
        context['all_companies'] = all_companies

        return context

    def get_queryset(self):
        user = self.request.user
        queryset = super().get_queryset().filter(is_event=False)  # Get the base queryset

        if user.is_superuser:
            return queryset
        if user.groups.filter(name='admin').exists():
            if hasattr(user, 'profile') and user.profile.company:
                company = user.profile.company
                queryset = queryset.filter(company=company)
            else:
                queryset = queryset.none()
        else:
            queryset = queryset.filter(user=user)

        selected_status = self.request.GET.get('status')
        if selected_status:
            queryset = queryset.filter(status=selected_status)

        return queryset


class CategoryRulesCreate(LoginRequiredMixin, AllowedUsersMixin, CreateView):
    # allowed_roles = ['admin']
    model = Rules
    form_class = CategoryRuleForm
    template_name = 'cms/cat_rule_create.html'
    success_url = reverse_lazy('cat_rules_list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.company = self.request.user.profile.company

        return super(CategoryRulesCreate, self).form_valid(form)


class QuizRulesList(LoginRequiredMixin, AllowedUsersMixin, ListView):
    model = Rules
    template_name = 'cms/quiz_rules.html'
    context_object_name = 'quizrules'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['allstatus'] = RULES_STATUS
        context['portals'] = PORTAL_LIST
        context['events'] = EVENT_TYPE
        return context


class QuizRulesCreateView(LoginRequiredMixin, AllowedUsersMixin, CreateView):
    model = Rules
    form_class = QuizRuleForm
    template_name = 'cms/quiz_rule_create.html'
    success_url = reverse_lazy('quiz_rules')

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.company = self.request.user.profile.company
        return super().form_valid(form)


class RulesList(LoginRequiredMixin, AllowedUsersMixin, ListView):
    model = Rules
    template_name = 'cms/rules_list.html'
    context_object_name = 'rules'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['all_status'] = [status[0] for status in RULES_STATUS]
        context['selected_status'] = self.request.GET.get('status', '')
        all_companies = Company.objects.values_list('name', flat=True)
        context['all_companies'] = Company.objects.values_list('name', flat=True)
        context['selected_company'] = self.request.GET.get('company', '')

        return context

    def get_queryset(self):
        user = self.request.user
        queryset = super().get_queryset().filter(is_event=True)

        if user.is_superuser:
            return queryset
        if user.groups.filter(name='admin').exists():
            if hasattr(user, 'profile') and user.profile.company:
                company = user.profile.company
                queryset = queryset.filter(company=company)
            else:
                queryset = queryset.none()
        else:
            queryset = queryset.filter(user=user)

        selected_status = self.request.GET.get('status')
        selected_company = self.request.GET.get('company')

        print("Selected Status:", selected_status)
        print("Selected Company:", selected_company)
        if selected_status:
            queryset = queryset.filter(status=selected_status)
        if selected_company:
            queryset = queryset.filter(company__name=selected_company)

        return queryset


class RulesCreate(LoginRequiredMixin, AllowedUsersMixin, CreateView):
    # allowed_roles = ['admin']
    model = Rules
    form_class = RuleForm
    template_name = 'cms/rule_create.html'
    success_url = reverse_lazy('rule_list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.company = self.request.user.profile.company

        return super(RulesCreate, self).form_valid(form)


class RulesUpdate(LoginRequiredMixin, AllowedUsersMixin, UpdateView):
    model = Rules
    template_name = 'cms/rules_update.html'
    form_class = RuleForm
    success_url = reverse_lazy('rule_list')
    context_object_name = 'rule'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status'] = self.object

        return context


class SuperuserRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_superuser


class CompanyList(LoginRequiredMixin, AllowedUsersMixin, SuperuserRequiredMixin, ListView):
    # allowed_roles = ['admin']
    model = Company
    template_name = 'cms/company_list.html'

    # def get_queryset(self):
    #     return Rules.objects.filter(user=self.request.user)


class CreateQuiz(LoginRequiredMixin, AllowedUsersMixin, SuperuserRequiredMixin, ListView):
    # model = Company
    template_name = 'cms/createQuiz.html'


class CompanyCreate(LoginRequiredMixin, AllowedUsersMixin, SuperuserRequiredMixin, CreateView):
    # allowed_roles = ['admin']
    model = Company
    form_class = CompanyForm
    template_name = 'cms/company_create.html'
    success_url = reverse_lazy('company')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super(CompanyCreate, self).form_valid(form)


class CompanyUpdate(LoginRequiredMixin, AllowedUsersMixin, SuperuserRequiredMixin, UpdateView):
    # allowed_roles = ['admin']
    model = Company
    template_name = 'cms/company_update.html'
    form_class = CompanyForm
    success_url = reverse_lazy('company')
    context_object_name = 'company'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['company'] = self.object

        return context


class CompanyDeleteView(DeleteView, LoginRequiredMixin, SuperuserRequiredMixin, AllowedUsersMixin):
    # allowed_roles = ['admin']
    model = Company
    context_object_name = 'company'
    success_url = reverse_lazy('company')


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    authentication_classes = (SessionAuthentication,)
    permission_classes = ()


class CategoryList(LoginRequiredMixin, AllowedUsersMixin, SuperuserRequiredMixin, ListView):
    # allowed_roles = ['admin']
    model = Category
    template_name = 'cms/category_list.html'


class CategoryCreate(LoginRequiredMixin, AllowedUsersMixin, SuperuserRequiredMixin, CreateView):
    # allowed_roles = ['admin']
    model = Category
    form_class = CategoryForm
    template_name = 'cms/category_create.html'
    success_url = reverse_lazy('category')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super(CategoryCreate, self).form_valid(form)


class WeightageViewSet(viewsets.ModelViewSet):
    queryset = Weightage.objects.all()
    serializer_class = WeightageSerializer

    authentication_classes = (SessionAuthentication,)
    permission_classes = ()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user, company=self.request.user.profile.company)

    def get_success_headers(self, data):
        try:
            return {'Location': str(data[api_settings.URL_FIELD_NAME])}
        except (TypeError, KeyError):
            return {}


class WeightageList(LoginRequiredMixin, SuperuserRequiredMixin, AllowedUsersMixin, ListView):
    # allowed_roles = ['admin']
    model = Weightage
    template_name = 'cms/weightage_list.html'

    # def get_queryset(self):
    #     user = self.request.user
    #     if user.is_superuser:
    #         return Weightage.objects.all()
    #     if user.groups.filter(name='admin').exists():
    #         if hasattr(user, 'profile') and user.profile.company:
    #             company = user.profile.company
    #             self.queryset = Weightage.objects.filter(company=company)
    #         else:
    #             self.queryset = Weightage.objects.none()
    #     else:
    #         self.queryset = Weightage.objects.filter(user=user)
    #
    #     return self.queryset


class WeightageCreate(LoginRequiredMixin, SuperuserRequiredMixin, AllowedUsersMixin, CreateView):
    # allowed_roles = ['admin']
    model = Weightage
    form_class = WeightageForm
    template_name = 'cms/weightage_create.html'
    success_url = reverse_lazy('weightage')

    def form_valid(self, form):
        form.instance.user = self.request.user
        # form.instance.company = self.request.user.profile.company
        return super(WeightageCreate, self).form_valid(form)


def my_function(request):
    return HttpResponse("loaderio-3204c038b2f62ac9d26a3eec6491149b")


def dynamic_view(request, function_name):
    if function_name == 'my_function':
        return my_function(request)
    else:
        return HttpResponse("Function not found!")
