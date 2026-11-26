from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import ThreatRecord
from .charts import get_severity_chart, get_pillar_chart
from django.http import HttpResponse

@login_required

def home(request):
    return HttpResponse("""
        <h1>Software Development Life Cycle Dashboard</h1>
        <h2>Welcome to our Project</h2>
        <p>Our web application</p>
    """)
def dashboard_home(request):
    threats = ThreatRecord.objects.all().order_by("-timestamp")[:10]
    total_threats = ThreatRecord.objects.count()
    resolved = ThreatRecord.objects.filter(is_resolved=True).count()
    severity_chart = get_severity_chart()
    pillar_chart = get_pillar_chart()
    return render(request, "dashboard/home.html", {
        "threats": threats,
        "total_threats": total_threats,
        "resolved": resolved,
        "severity_chart": severity_chart,
        "pillar_chart": pillar_chart,


    
    })
