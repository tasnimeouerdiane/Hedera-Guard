# agent_app/models.py
from django.db import models

class Portfolio(models.Model):
    file = models.FileField(upload_to='portfolios/')
    portfolio_type = models.CharField(max_length=20, blank=True)  # 'mine' or 'investor'
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.file.name} ({self.portfolio_type})"
