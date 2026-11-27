from django.db import models
from django.contrib.auth.models import User
from django.conf import settings


class ThreatRecord(models.Model):
    PILLAR_CHOICES = (
        ("IDE", "IDE / Endpoint"),
        ("VCS", "Version Control"),
        ("CICD", "CI/CD Pipeline"),
        ("REGISTRY", "Artifact Registry"),
        ("PRODUCTION", "Production"),
    )
    SEVERITY_CHOICES = (
        ("LOW", "Low"),
        ("MEDIUM", "Medium"),
        ("HIGH", "High"),
        ("CRITICAL", "Critical"),
    )
    pillar = models.CharField(max_length=20, choices=PILLAR_CHOICES)
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True)

    def __str__(self):
        return self.title

class AuditLog(models.Model):
    ACTION_CHOICES = (
        ("LOGIN", "Login"), ("LOGOUT", "Logout"), ("CREATE", "Create"),
        ("UPDATE", "Update"), ("DELETE", "Delete"), ("EXPORT", "Export"),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True)
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    details = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.action
