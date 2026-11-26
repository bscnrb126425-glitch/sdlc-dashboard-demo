import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import base64
from io import BytesIO
from .models import ThreatRecord
from django.db import models

def get_severity_chart():
    data = ThreatRecord.objects.values("severity").annotate(
        count=models.Count("severity")
    ).order_by("severity")
    severities = [item["severity"] for item in data]
    counts = [item["count"] for item in data]
    if not severities:
        return None
    plt.figure(figsize=(6, 4))
    colors = {"LOW": "#28a745", "MEDIUM": "#ffc107", "HIGH": "#fd7e14", "CRITICAL": "#dc3545"}
    bar_colors = [colors.get(s, "#6c757d") for s in severities]
    plt.bar(severities, counts, color=bar_colors)
    plt.title("Threats by Severity")
    plt.ylabel("Number of Threats")
    buffer = BytesIO()
    plt.savefig(buffer, format="png", bbox_inches="tight")
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
    buffer.close()
    plt.close()
    return image_base64

def get_pillar_chart():
    data = ThreatRecord.objects.values("pillar").annotate(count=models.Count("pillar"))
    labels = {"IDE": "IDE/Endpoint", "VCS": "VCS", "CICD": "CI/CD", "REGISTRY": "Registry", "PRODUCTION": "Production"}
    pillar_names = [labels[item["pillar"]] for item in data]
    counts = [item["count"] for item in data]
    if not pillar_names:
        return None
    plt.figure(figsize=(6, 4))
    plt.pie(counts, labels=pillar_names, autopct="%1.1f%%")
    plt.title("Threats by SITF Pillar")
    buffer = BytesIO()
    plt.savefig(buffer, format="png", bbox_inches="tight")
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
    buffer.close()
    plt.close()
    return image_base64
