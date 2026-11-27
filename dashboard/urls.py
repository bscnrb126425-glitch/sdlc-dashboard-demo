from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard_home, name="dashboard_home"),
    path("threats/create/", views.create_threat, name="create_threat"),
    path("threats/<int:pk>/toggle/", views.toggle_threat_status, name="toggle_threat_status"),
    path("charts/pillars.png", views.pillar_chart, name="pillar_chart"),
]
