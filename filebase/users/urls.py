from django.urls import path
from . import views

urlpatterns = [
    path('', views.root_view, name='root'),
    path('browser', views.file_browser_view, name='browser'),
    path('auth/login', views.login_view, name='login'),
    path('auth/register', views.register_view, name='register'),
    path('auth/logout', views.logout_view, name='logout'),

    # Apis
    path('api/files', views.files_api, name='api.files'),
    path('api/files/<int:id>', views.files_api, name='api.files'),
]