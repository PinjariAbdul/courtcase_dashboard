from django import forms

class CaseSearchForm(forms.Form):
    case_type = forms.CharField(label="Case Type", max_length=50)
    case_number = forms.IntegerField(label="Case Number")
    filing_year = forms.IntegerField(label="Filing Year")
    captcha = forms.CharField(label="Enter CAPTCHA", max_length=10)
