from django.db import models

class CaseQueryLog(models.Model):
    court = models.CharField(max_length=200, default="ecourts_district")
    case_type = models.CharField(max_length=100)
    case_number = models.CharField(max_length=50)
    filing_year = models.CharField(max_length=10)
    raw_response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.case_type}-{self.case_number}/{self.filing_year}"
