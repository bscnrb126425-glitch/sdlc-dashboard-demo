import io
import matplotlib
matplotlib.use("Agg")  # Required for headless server rendering in Django
import matplotlib.pyplot as plt
from django.http import HttpResponse

from django.shortcuts import render
from .models import ThreatRecord
from django.db.models import Count

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from sdlc_dashboard.models import ThreatRecord, AuditLog




def get_client_ip(request):
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0]
    return request.META.get("REMOTE_ADDR")


@login_required
def dashboard_home(request):
    threats = ThreatRecord.objects.select_related("created_by").order_by("-timestamp")

    # Optional filters from query params (?pillar=CICD&severity=CRITICAL&status=open)
    pillar_filter = request.GET.get("pillar", "")
    severity_filter = request.GET.get("severity", "")
    status_filter = request.GET.get("status", "")

    if pillar_filter:
        threats = threats.filter(pillar=pillar_filter)
    if severity_filter:
        threats = threats.filter(severity=severity_filter)
    if status_filter == "open":
        threats = threats.filter(is_resolved=False)
    elif status_filter == "resolved":
        threats = threats.filter(is_resolved=True)

    # Summary KPI metrics
    all_threats = ThreatRecord.objects.all()
    stats = {
        "total": all_threats.count(),
        "open": all_threats.filter(is_resolved=False).count(),
        "resolved": all_threats.filter(is_resolved=True).count(),
        "critical": all_threats.filter(severity="CRITICAL", is_resolved=False).count(),
    }

    # Breakdown counts by SDLC Pillar & Severity
    pillar_counts = all_threats.values("pillar").annotate(count=Count("id"))
    severity_counts = all_threats.values("severity").annotate(count=Count("id"))

    # Recent audit logs
    recent_logs = AuditLog.objects.select_related("user").order_by("-timestamp")[:10]

    context = {
        "threats": threats,
        "stats": stats,
        "pillar_counts": pillar_counts,
        "severity_counts": severity_counts,
        "recent_logs": recent_logs,
        "pillar_choices": ThreatRecord.PILLAR_CHOICES,
        "severity_choices": ThreatRecord.SEVERITY_CHOICES,
        "selected_pillar": pillar_filter,
        "selected_severity": severity_filter,
        "selected_status": status_filter,
    }
    return render(request, "dashboard_home.html", context)


@login_required
def create_threat(request):
    if request.method == "POST":
        threat = ThreatRecord.objects.create(
            pillar=request.POST.get("pillar"),
            severity=request.POST.get("severity"),
            title=request.POST.get("title"),
            description=request.POST.get("description"),
            created_by=request.user,
        )
        AuditLog.objects.create(
            user=request.user,
            action="CREATE",
            details=f"Logged threat '{threat.title}' ({threat.severity}) in {threat.get_pillar_display()}",
            ip_address=get_client_ip(request),
        )
    return redirect("dashboard_home")


@login_required
def toggle_threat_status(request, pk):
    if request.method == "POST":
        threat = get_object_or_404(ThreatRecord, pk=pk)
        threat.is_resolved = not threat.is_resolved
        threat.save()

        status_text = "resolved" if threat.is_resolved else "reopened"
        AuditLog.objects.create(
            user=request.user,
            action="UPDATE",
            details=f"Marked threat '{threat.title}' as {status_text}",
            ip_address=get_client_ip(request),
        )
    return redirect("dashboard_home")


@login_required
def pillar_chart(request):
    pillars = [code for code, _ in ThreatRecord.PILLAR_CHOICES]
    labels = ["IDE / Endpoint", "VCS", "CI/CD", "Registry", "Production"]

    open_counts = [
        ThreatRecord.objects.filter(pillar=p, is_resolved=False).count()
        for p in pillars
    ]
    resolved_counts = [
        ThreatRecord.objects.filter(pillar=p, is_resolved=True).count()
        for p in pillars
    ]

    fig, ax = plt.subplots(figsize=(8.5, 3.6), dpi=120)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#f8fafc")

    x = range(len(labels))
    bar_width = 0.36

    bars_open = ax.bar(
        [i - bar_width / 2 for i in x],
        open_counts,
        width=bar_width,
        label="Open Threats",
        color="#dc2626",
    )
    bars_resolved = ax.bar(
        [i + bar_width / 2 for i in x],
        resolved_counts,
        width=bar_width,
        label="Resolved Threats",
        color="#16a34a",
    )

    ax.set_title("SITF 5-Pillar Threat Simulation & Telemetry", fontsize=12, fontweight="bold", pad=12, color="#0f172a")
    ax.set_ylabel("Threat Count", fontsize=9, color="#475569")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=9, color="#0f172a")
    ax.yaxis.get_major_locator().set_params(integer=True)
    ax.grid(axis="y", linestyle="--", alpha=0.4, color="#cbd5e1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=9)

    ax.bar_label(bars_open, padding=2, fontsize=8)
    ax.bar_label(bars_resolved, padding=2, fontsize=8)

    plt.tight_layout()

    buffer = io.BytesIO()
    plt.savefig(buffer, format="png")
    plt.close(fig)  # Free memory immediately
    buffer.seek(0)

    return HttpResponse(buffer.getvalue(), content_type="image/png")