from django.db import models

class ThreatRecord(models.Model):
    IDE = 'IDE'
    VCS = 'VCS'
    CI = 'CI'
    DEPLOY = 'DEPLOY'
    PROD = 'PROD'

    STAGE_CHOICES = [
        (IDE, 'IDE/Endpoint'),
        (VCS, 'VCS'),
        (CI, 'CI/CD'),
        (DEPLOY, 'Deployment'),
        (PROD, 'Production'),
    ]

    LOW = 'Low'
    MEDIUM = 'Medium'
    HIGH = 'High'
    CRITICAL = 'Critical'

    SEVERITY_CHOICES = [
        (LOW, 'Low'),
        (MEDIUM, 'Medium'),
        (HIGH, 'High'),
        (CRITICAL, 'Critical'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    date_created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
