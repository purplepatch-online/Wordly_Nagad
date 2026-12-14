from django.urls import path

from quiz_project.urls import router
from apps.cms.views import *
from django.contrib.auth.views import LogoutView

router.register(r'registration', RegisterViewSet)
router.register(r'questions', QuestionViewSet)
router.register(r'rules', RulesViewSet)
router.register(r'quizRules', QuizRulesViewSet)
router.register(r'category', CategoryViewSet)
router.register(r'weightage', WeightageViewSet)

urlpatterns = [
    # path('login/', LoginWithAllowedEmailView.as_view(), name='login_with_allowed_email'),
    path('', Home.as_view(), name='home'),
    path('home_analytics/', HomeAnalytics.as_view(), name='home_analytics'),
    path('cms_login/', CustomLoginView.as_view(), name='cms_login'),
    path('cms_logout/', LogoutView.as_view(next_page='cms_login'), name='cms_logout'),
    path('cms_register/', RegisterPage.as_view(), name='cms_register'),
    path('questions/', QuestionList.as_view(), name='questions'),
    path('questions_upload_api/', QuestionUploadAPI.as_view(), name='questions_upload_api'),
    path('file_upload/', FileUploadAPI.as_view(), name='file_upload'),
    path('upload-questions/', UploadQuestionsAPI.as_view(), name='upload-questions'),
    # path('question/<int:pk>/', QuestionDetail.as_view(), name='question'),
    path('question_create/', QuestionCreate.as_view(), name='question_create'),
    path('question_update/<int:pk>/', QuestionUpdate.as_view(), name='question_update'),
    path('question_delete/<int:pk>/', DeleteView.as_view(), name='question_delete'),

    path('rule_list/', RulesList.as_view(), name='rule_list'),

    path('quiz_rules/', QuizRulesList.as_view(), name='quiz_rules'),
    path('create_quiz_rules/', QuizRulesCreateView.as_view(), name='create_quiz_rules'),
    path('cat_rules_list/', CategoryRulesList.as_view(), name='cat_rule_list'),
    path('rule_create/', RulesCreate.as_view(), name='rule_create'),
    path('cat_rule_create/', CategoryRulesCreate.as_view(), name='cat_rule_create'),
    path('rules_update/<int:pk>/', RulesUpdate.as_view(), name='rules_update'),

    path('company_create/', CompanyCreate.as_view(), name='company_create'),
    path('company_update/<int:pk>/', CompanyUpdate.as_view(), name='company_update'),
    path('company/', CompanyList.as_view(), name='company'),
    path('company_delete/<int:pk>/', CompanyDeleteView.as_view(), name='company_delete'),

    path('category/', CategoryList.as_view(), name='category'),
    path('category_create/', CategoryCreate.as_view(), name='category_create'),

    path('weightage/', WeightageList.as_view(), name='weightage'),
    path('weightage_create/', WeightageCreate.as_view(), name='weightage_create'),
    # path('questionFilterApi/', QuestionFilterApiView.as_view(), name='questionFilterApi'),

    # path('loaderio-4171753ea19ed62ea8595c2c93907c6e/', my_function, name='dynamic_view'),
    path('loaderio-3204c038b2f62ac9d26a3eec6491149b', my_function, name='dynamic_view'),
]
