from django.urls import path
from .views import *

urlpatterns = [
    path('', ParticipantAPIView.as_view(), name='participant-api'),
    path('new', ParticipantAPINewView.as_view(), name='participant-api'),
    path('question_summery_sync', QuizSummerySync.as_view(), name='question_summery_sync-api'),
    path('question_summery_sync_new', QuizSummerySyncNew.as_view(), name='question_summery_sync-api-new'),
    path('question_summery_sync_by_date', QuizSummerySyncByDate.as_view(), name='question_summery_sync_by_date'),
    path('question_score_fix_sync', QuizSummeryScoreFixSync.as_view(), name='question_score_fix_sync-api'),
    path('quizplay_result_submit', QuizPlaySummerSubmissionView.as_view(), name='quizplay-result-submit'),
    path('memorymatch', MemoryMatchParticipantCreateView.as_view(), name='memorymatch-submission'),
    path('quizplay_result', QuizPlayResultView.as_view(), name='quiz-play-result'),
    path('quizplay_record', QuizPlayRecordView.as_view(), name='quiz-play-record'),


]
