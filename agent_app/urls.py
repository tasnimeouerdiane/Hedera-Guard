# agent_app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    # use the processing view here:
    path('portfolio_upload/', views.portfolio_interface,name='portfolio_upload'),
    path("upload/", views.audit_upload, name="audit_upload"),
    path("result/", views.audit_result, name="audit_result"),
    path("history/", views.audit_history, name="audit_history"), 

    ]
