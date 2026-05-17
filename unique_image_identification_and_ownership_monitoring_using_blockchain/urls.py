from django.contrib import admin
from django.urls import path
from . import views as mainView
from admins import views as admins
from users import views as usr
from . import api_views

# ✅ Add these two imports
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", mainView.index, name="index"),
    path("index/", mainView.index, name="index"),
    path("AdminLogin/", admins.AdminLogin, name="AdminLogin"),
    path("UserLogin/", mainView.UserLogin, name="UserLogin"),
    path("UserRegisterForm/", mainView.UserRegister, name="UserRegisterForm"),

    # Admin views
    path("AdminHome/", admins.AdminHome, name="AdminHome"),
    path('RegisterUsersView/', admins.RegisterUsersView, name='RegisterUsersView'),
    path('ActivaUsers/', admins.ActivaUsers, name='ActivaUsers'),

    # User Views
    path("UserRegisterActions/", usr.UserRegisterActions, name="UserRegisterActions"),
    path("UserLoginCheck/", usr.UserLoginCheck, name="UserLoginCheck"),
    path("UserHome/", usr.UserHome, name="UserHome"),
    path("upload_page/", usr.upload_page, name="upload_page"),
    path("extract_page/", usr.extract_page, name="extract_page"),
    path("view_chain/", usr.view_chain, name="view_chain"),

    # =====================================================
    # REST API Endpoints (consumed by Netlify frontend)
    # =====================================================
    path('api/register/', api_views.api_register, name='api_register'),
    path('api/login/', api_views.api_login, name='api_login'),
    path('api/admin/login/', api_views.api_admin_login, name='api_admin_login'),
    path('api/admin/users/', api_views.api_admin_users, name='api_admin_users'),
    path('api/admin/activate/', api_views.api_activate_user, name='api_activate_user'),
    path('api/upload/', api_views.api_upload, name='api_upload'),
    path('api/verify/', api_views.api_verify, name='api_verify'),
    path('api/blockchain/', api_views.api_blockchain, name='api_blockchain'),
]

# ✅ Enable media file serving in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
