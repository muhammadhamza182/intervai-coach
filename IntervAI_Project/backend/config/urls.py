from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.http import FileResponse, Http404, JsonResponse
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenRefreshView
from users.views import CustomTokenObtainPairView


ADMIN_APP_ORDER = {
    "users": 1,
    "resumes": 2,
    "quizzes": 3,
    "interviews": 4,
    "profiles": 5,
    "payments": 6,
}


original_get_app_list = admin.site.get_app_list


def custom_get_app_list(request, app_label=None):
    app_list = original_get_app_list(request, app_label)

    app_list.sort(
        key=lambda app: ADMIN_APP_ORDER.get(app["app_label"], 999)
    )

    return app_list


admin.site.get_app_list = custom_get_app_list


def health(request):
    return JsonResponse({"status": "ok", "demo": settings.RECRUITER_DEMO})

def frontend_index(request):
    index = settings.FRONTEND_DIST / "index.html"
    if not index.is_file():
        raise Http404("Frontend has not been built.")
    return FileResponse(index.open("rb"), content_type="text/html")

urlpatterns = [
    path('healthz/', health),
    path('admin/', admin.site.urls),
    path('api/users/',      include('users.urls')),
    path('api/resumes/',    include('resumes.urls')),
    path('api/quizzes/',    include('quizzes.urls')),
    path('api/interviews/', include('interviews.urls')),
    path('api/profiles/',   include('profiles.urls')),
    path('api/payments/',   include('payments.urls')),

    path('api/token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(),    name='token_refresh'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
# Only known frontend routes fall back to index.html; missing API endpoints
# remain real 404 responses rather than returning HTML.
if settings.SERVE_FRONTEND:
    urlpatterns += [
        path('', frontend_index),
        re_path(r'^(?:dashboard|resume-upload|resume-feedback|quiz|quiz-report|interview|interview-report|progress-report|profile-publication|employer-dashboard|profile-access)/?$', frontend_index),
    ]
