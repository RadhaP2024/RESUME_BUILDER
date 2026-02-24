from django import forms
from django.forms import inlineformset_factory
from .models import (
    Resume, WorkExperience, Education, Skill, 
    Project, Certification, Language
)

class ResumeForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = [
            'title', 'template', 'full_name', 'email', 'phone',
            'location', 'professional_summary', 'linkedin', 'github', 'portfolio',
            'is_public'
        ]
        widgets = {
            'professional_summary': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
        }


class WorkExperienceForm(forms.ModelForm):
    class Meta:
        model = WorkExperience
        fields = ['job_title', 'company', 'location', 'start_date', 'end_date', 'is_current', 'description']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }


class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        fields = ['degree', 'institution', 'location', 'field_of_study', 'start_date', 'end_date', 'is_current', 'grade', 'description']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
        }


class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ['name', 'category', 'proficiency']
        widgets = {
            'proficiency': forms.NumberInput(attrs={'min': 1, 'max': 100, 'class': 'form-control'}),
        }


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'description', 'technologies', 'url', 'github_url', 'start_date', 'end_date', 'is_current']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }


class CertificationForm(forms.ModelForm):
    class Meta:
        model = Certification
        fields = ['name', 'issuing_organization', 'issue_date', 'expiration_date', 'credential_id', 'credential_url', 'does_not_expire']
        widgets = {
            'issue_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'expiration_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }


class LanguageForm(forms.ModelForm):
    class Meta:
        model = Language
        fields = ['name', 'proficiency']


# Formsets
WorkExperienceFormSet = inlineformset_factory(
    Resume, WorkExperience, form=WorkExperienceForm,
    extra=1, can_delete=True, can_order=True
)

EducationFormSet = inlineformset_factory(
    Resume, Education, form=EducationForm,
    extra=1, can_delete=True, can_order=True
)

SkillFormSet = inlineformset_factory(
    Resume, Skill, form=SkillForm,
    extra=3, can_delete=True, can_order=True
)

ProjectFormSet = inlineformset_factory(
    Resume, Project, form=ProjectForm,
    extra=1, can_delete=True, can_order=True
)

CertificationFormSet = inlineformset_factory(
    Resume, Certification, form=CertificationForm,
    extra=1, can_delete=True, can_order=True
)

LanguageFormSet = inlineformset_factory(
    Resume, Language, form=LanguageForm,
    extra=1, can_delete=True, can_order=True
)