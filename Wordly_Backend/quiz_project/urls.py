from debug_toolbar.toolbar import debug_toolbar_urls
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include, re_path
from rest_framework import routers

# from apps.report.views import ActivityLogViewSet

router = routers.DefaultRouter()
router2 = routers.DefaultRouter()
# router.register(r'activity_log',ActivityLogViewSet)

def trigger_error(request):
    division_by_zero = 1 / 0

urlpatterns = [
                  path('admin/', admin.site.urls),
                  # Nagad Direct Debit + OTP login (replace the bKash subscribe/cancel URLs). Must stay first.
                  path('', include('apps.nagad.urls')),
                  path('', include('apps.cms.urls')),
                  path('', include('apps.quizapp.urls')),
                  path('report/', include('apps.report.urls')),
                  path('money/', include('apps.disbursmentReport.urls')),
                  path('', include('apps.word.urls')),
                  path('', include('apps.cms_users.urls')),
                  path('', include('apps.subscription.urls')),
                  path('', include('apps.campaign.urls')),
                  path('mails/', include('apps.mails.urls')),

                  path('graph/', include('apps.allReportGraph.urls')),

                  path('api/questions/', include('api.questions.urls')),
                  path('api/rules/', include('api.rules.urls')),
                  path('api/participant/', include('api.participants.urls')),
                  path('api/redeemedCode/', include('api.redeemedCode.urls')),
                  path('api/postback/', include('api.postback.urls')),
                  path('api/', include('api.pushTextContent.urls')),
                  path('api/', include('api.graphDataApi.urls')),
                  path('api/', include('api.addition.urls')),
                  path('api/', include('api.accounts.urls')),
                  # path('api/logout/',include('api.accounts.urls')),
                  path('api/participantProfile/', include('api.participantProfile.urls')),
                  path('api/participantProfileEdit/', include('api.participantProfileEdit.urls')),
                  path('api/', include('api.leaderboard.urls')),

                  # path('loaderio-4171753ea19ed62ea8595c2c93907c6e/', )

                  path('api/v1/', include(router.urls)),
                  path('api/clients/', include(router2.urls)),
                  # path('', include('api.accounts.urls')),
                  path('sentry-debug/', trigger_error),

              ] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.DEBUG:
    import debug_toolbar

    urlpatterns + debug_toolbar_urls()
    # Swagger
    from drf_yasg.views import get_schema_view
    from drf_yasg import openapi
    from rest_framework import permissions

    schema_view = get_schema_view(
        openapi.Info(
            title="QuizApp Backend",
            default_version='v1',
            description="QuizApp API Documentation",
            terms_of_service="https://example.com/terms/",
            contact=openapi.Contact(email="noreply@example.com"),
            license=openapi.License(name="Enterprise License"),
        ),
        validators=['ssv', 'flex'],
        public=True,
        permission_classes=[permissions.AllowAny,],
    )
    
    urlpatterns += [
        re_path(r'^__debug__/', include(debug_toolbar.urls)),

        re_path('swagger(?P<format>.json|.yaml)$', schema_view.without_ui(cache_timeout=None), name='schema-json'),
        path('swagger/', schema_view.with_ui('swagger', cache_timeout=None), name='schema-swagger-ui'),
        path('redoc/', schema_view.with_ui('redoc', cache_timeout=None), name='schema-redoc'),
    ]