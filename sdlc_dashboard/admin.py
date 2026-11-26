from django.contrib import admin
from .models import ThreatRecord, AuditLog

admin.site.register(ThreatRecord)
admin.site.register(AuditLog)
