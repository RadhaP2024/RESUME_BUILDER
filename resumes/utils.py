import os
import tempfile
from django.template.loader import render_to_string
from django.conf import settings
from weasyprint import HTML, CSS
import google.generativeai as genai

def generate_pdf(resume):
    """Generate PDF from resume template"""
    
    # Prepare context
    context = {
        'resume': resume,
        'experiences': resume.experiences.all(),
        'education': resume.education.all(),
        'skills': resume.skills.all(),
        'projects': resume.projects.all(),
        'certifications': resume.certifications.all(),
        'languages': resume.languages.all(),
    }
    
    # Render HTML
    template_map = {
        'modern': 'resumes/templates/modern.html',
        'classic': 'resumes/templates/classic.html',
        'creative': 'resumes/templates/creative.html',
        'minimal': 'resumes/templates/minimal.html',
        'executive': 'resumes/templates/executive.html',
    }
    
    template_name = template_map.get(resume.template, 'resumes/templates/modern.html')
    html_string = render_to_string(template_name, context)
    
    # Generate PDF
    html = HTML(string=html_string, base_url=settings.BASE_DIR)
    
    # CSS for PDF
    css_string = """
        @page {
            size: A4;
            margin: 2cm;
            @top-center {
                content: "Resume";
            }
        }
        body {
            font-family: Arial, sans-serif;
            line-height: 1.5;
        }
    """
    css = CSS(string=css_string)
    
    pdf = html.write_pdf(stylesheets=[css])
    
    return pdf


def enhance_with_ai(text, context_type='experience'):
    """Enhance text using Google Gemini AI"""
    
    # Check if API key is configured
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    if not api_key:
        return text
    
    try:
        # Configure Gemini
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Create prompt based on context
        prompts = {
            'experience': f"Enhance this work experience description to be more professional and impactful. Use action verbs and quantify achievements where possible. Keep it concise but powerful: {text}",
            'education': f"Enhance this education description to highlight achievements and relevant coursework: {text}",
            'project': f"Enhance this project description to showcase technical skills and impact: {text}",
            'summary': f"Enhance this professional summary to be compelling and highlight key strengths: {text}",
        }
        
        prompt = prompts.get(context_type, prompts['experience'])
        
        # Generate enhanced text
        response = model.generate_content(prompt)
        enhanced = response.text
        
        return enhanced.strip() if enhanced else text
        
    except Exception as e:
        print(f"AI Enhancement Error: {e}")
        return text


def calculate_experience_duration(start_date, end_date=None, is_current=False):
    """Calculate duration in years and months"""
    from datetime import date
    
    if is_current:
        end = date.today()
    else:
        end = end_date or date.today()
    
    years = end.year - start_date.year
    months = end.month - start_date.month
    
    if months < 0:
        years -= 1
        months += 12
    
    if years > 0:
        return f"{years} year{'s' if years > 1 else ''}"
    else:
        return f"{months} month{'s' if months > 1 else ''}"


def format_phone(phone):
    """Format phone number"""
    import re
    cleaned = re.sub(r'\D', '', phone)
    if len(cleaned) == 10:
        return f"({cleaned[:3]}) {cleaned[3:6]}-{cleaned[6:]}"
    return phone