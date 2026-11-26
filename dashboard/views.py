from django.shortcuts import render
from .models import ThreatRecord
from django.db.models import Count

def dashboard_home(request):
    threats = ThreatRecord.objects.all()
    severity_counts = ThreatRecord.objects.values('severity').annotate(count=Count('id'))
    stage_counts = ThreatRecord.objects.values('stage').annotate(count=Count('id'))
    return render(request, 'home.html', {
        'threats': threats,
        'severity_counts': severity_counts,
        'stage_counts': stage_counts
    })
