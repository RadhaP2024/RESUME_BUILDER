from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import json
from weasyprint import HTML, CSS
from .models import Resume
import os
import tempfile
import traceback
from datetime import datetime
from django.template.loader import get_template
from xhtml2pdf import pisa
from django.http import HttpResponse
from io import BytesIO
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import json
from .ai_helper import enhance_text, mock_enhance_text, GEMINI_AVAILABLE


from .models import Resume, WorkExperience, Education, Skill, Project, Certification, Language
from .forms import (
    ResumeForm, WorkExperienceFormSet, EducationFormSet,
    SkillFormSet, ProjectFormSet, CertificationFormSet, LanguageFormSet
)

# PDF Generation imports
try:
    from weasyprint import HTML, CSS
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False
    print("⚠️ WeasyPrint not installed. PDF export disabled.")

# Gemini AI Enhancement
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = False
    
    # Configure Gemini if API key exists
    if hasattr(settings, 'GEMINI_API_KEY') and settings.GEMINI_API_KEY:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        GEMINI_AVAILABLE = True
        print("✅ Gemini AI configured successfully")
    else:
        print("⚠️ GEMINI_API_KEY not found in settings")
        
except ImportError:
    GEMINI_AVAILABLE = False
    print("⚠️ google-generativeai not installed. Run: pip install google-generativeai")
except Exception as e:
    GEMINI_AVAILABLE = False
    print(f"⚠️ Error configuring Gemini: {e}")

# ============================================
# DASHBOARD VIEW
# ============================================

def dashboard(request):
    resumes = Resume.objects.filter(user=request.user).order_by('-updated_at')
    context = {
        'resumes': resumes,
    }
    # Use absolute path for debugging
    import os
    from django.conf import settings
    template_path = os.path.join(settings.BASE_DIR, 'resume_builder', 'templates', 'resumes', 'dashboard.html')
    print(f"Loading template from: {template_path}")
    return render(request, 'resumes/dashboard.html', context)


# ============================================
# RESUME CRUD VIEWS
# ============================================

@login_required
def resume_create(request):
    """Create a new resume"""
    if request.method == 'POST':
        form = ResumeForm(request.POST)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.user = request.user
            resume.save()
            messages.success(request, '✅ Resume created successfully! Now add your details.')
            return redirect('resume_edit', resume_id=resume.id)
    else:
        form = ResumeForm()
    
    context = {
        'form': form,
        'action': 'Create'
    }
    return render(request, 'resumes/resume_form.html', context)


@login_required
def resume_edit(request, resume_id):
    """Edit resume with all sections using formsets"""
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    
    if request.method == 'POST':
        form = ResumeForm(request.POST, instance=resume)
        experience_formset = WorkExperienceFormSet(request.POST, instance=resume, prefix='experience')
        education_formset = EducationFormSet(request.POST, instance=resume, prefix='education')
        skill_formset = SkillFormSet(request.POST, instance=resume, prefix='skill')
        project_formset = ProjectFormSet(request.POST, instance=resume, prefix='project')
        certification_formset = CertificationFormSet(request.POST, instance=resume, prefix='certification')
        language_formset = LanguageFormSet(request.POST, instance=resume, prefix='language')
        
        if all([
            form.is_valid(),
            experience_formset.is_valid(),
            education_formset.is_valid(),
            skill_formset.is_valid(),
            project_formset.is_valid(),
            certification_formset.is_valid(),
            language_formset.is_valid()
        ]):
            form.save()
            experience_formset.save()
            education_formset.save()
            skill_formset.save()
            project_formset.save()
            certification_formset.save()
            language_formset.save()
            
            messages.success(request, '✅ Resume updated successfully!')
            return redirect('resume_preview', resume_id=resume.id)
    else:
        form = ResumeForm(instance=resume)
        experience_formset = WorkExperienceFormSet(instance=resume, prefix='experience')
        education_formset = EducationFormSet(instance=resume, prefix='education')
        skill_formset = SkillFormSet(instance=resume, prefix='skill')
        project_formset = ProjectFormSet(instance=resume, prefix='project')
        certification_formset = CertificationFormSet(instance=resume, prefix='certification')
        language_formset = LanguageFormSet(instance=resume, prefix='language')
    
    # Pass GEMINI_AVAILABLE to template
    context = {
        'resume': resume,
        'form': form,
        'experience_formset': experience_formset,
        'education_formset': education_formset,
        'skill_formset': skill_formset,
        'project_formset': project_formset,
        'certification_formset': certification_formset,
        'language_formset': language_formset,
        'GEMINI_AVAILABLE': GEMINI_AVAILABLE,
    }
    return render(request, 'resumes/resume_edit.html', context)


@login_required
def resume_preview(request, resume_id):
    """Preview resume with selected template"""
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    
    context = {
        'resume': resume,
        'experiences': resume.experiences.all().order_by('-start_date'),
        'education': resume.education.all().order_by('-start_date'),
        'skills': resume.skills.all().order_by('category', 'name'),
        'projects': resume.projects.all().order_by('-start_date'),
        'certifications': resume.certifications.all().order_by('-issue_date'),
        'languages': resume.languages.all(),
        'GEMINI_AVAILABLE': GEMINI_AVAILABLE,
    }
    
    template_map = {
        'modern': 'resumes/modern.html',
        'classic': 'resumes/classic.html',
        'creative': 'resumes/creative.html',
        'minimal': 'resumes/minimal.html',
        'executive': 'resumes/executive.html',
    }
    
    template_name = template_map.get(resume.template, 'resumes/templates/modern.html')
    return render(request, template_name, context)


@login_required
def resume_delete(request, resume_id):
    """Delete a resume"""
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    
    if request.method == 'POST':
        resume.delete()
        messages.success(request, '✅ Resume deleted successfully!')
        return redirect('dashboard')
    
    return render(request, 'resumes/resume_confirm_delete.html', {'resume': resume})


# ============================================
# TEMPLATE MANAGEMENT
# ============================================

@login_required
def template_select(request, resume_id):
    """Select/change template for resume"""
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    
    if request.method == 'POST':
        template = request.POST.get('template')
        if template in dict(Resume.TEMPLATE_CHOICES):
            resume.template = template
            resume.save()
            messages.success(request, '✅ Template updated successfully!')
            return redirect('resume_preview', resume_id=resume.id)
    
    context = {
        'resume': resume,
        'templates': Resume.TEMPLATE_CHOICES
    }
    return render(request, 'resumes/template_select.html', context)


# ============================================
# PDF EXPORT
# ============================================
@login_required
def download_pdf(request, resume_id):
    """Download resume as PDF using xhtml2pdf"""
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    
    try:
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
        
        # Load template
        template = get_template('resumes/modern.html')
        html = template.render(context)
        
        # Create PDF
        result = BytesIO()
        pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-8")), result)
        
        if not pdf.err:
            response = HttpResponse(result.getvalue(), content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="{resume.title}.pdf"'
            return response
            
        return HttpResponse('Error generating PDF', status=400)
        
    except Exception as e:
        messages.error(request, f'Error generating PDF: {str(e)}')
        return redirect('resume_preview', resume_id=resume.id)

 # ============================================
# AI-ASSISTANCE
# ============================================

@require_POST
@csrf_exempt
def enhance_api(request):
    """API endpoint for AI enhancement"""
    try:
        data = json.loads(request.body)
        text = data.get('text', '').strip()
        context = data.get('context', 'experience')
        
        if not text:
            return JsonResponse({'error': 'No text provided'}, status=400)
        
        # Enhance the text
        enhanced = enhance_text(text, context)
        
        return JsonResponse({
            'enhanced': enhanced,
            'ai_available': GEMINI_AVAILABLE
        })
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
# ============================================
# GEMINI AI ENHANCEMENT API
# ============================================

@require_POST
@csrf_exempt
def enhance_description(request):
    """API endpoint to enhance text with Google Gemini AI"""
    try:
        # Parse request data
        data = json.loads(request.body)
        text = data.get('text', '').strip()
        context_type = data.get('context', 'experience')
        
        if not text:
            return JsonResponse({'error': 'No text provided'}, status=400)
        
        # Check if Gemini is available
        if not GEMINI_AVAILABLE:
            return JsonResponse({
                'error': 'Gemini AI not configured',
                'enhanced': mock_enhance_text(text, context_type),
                'mock': True
            }, status=503)
        
        # Create prompt based on context
        prompts = {
            'experience': f"""As a professional resume writer, enhance this work experience description. 
            Make it more impactful by using strong action verbs, quantifying achievements, and highlighting results.
            Keep it professional and concise (2-3 bullet points).
            
            Original: {text}
            
            Enhanced version:""",
            
            'education': f"""Enhance this education description to highlight academic achievements, 
            relevant coursework, and honors. Make it compelling for employers.
            
            Original: {text}
            
            Enhanced version:""",
            
            'project': f"""Enhance this project description to showcase technical skills, 
            technologies used, and project impact. Use bullet points for clarity.
            
            Original: {text}
            
            Enhanced version:""",
            
            'summary': f"""Create a compelling professional summary from this text. 
            Highlight key strengths, years of experience, and career achievements.
            
            Original: {text}
            
            Enhanced version:""",
        }
        
        prompt = prompts.get(context_type, prompts['experience'])
        
        # Call Gemini API
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Add safety settings
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.7,
                max_output_tokens=500,
            )
        )
        
        if response and response.text:
            enhanced = response.text.strip()
            return JsonResponse({
                'enhanced': enhanced,
                'model': 'gemini-1.5-flash',
                'success': True
            })
        else:
            return JsonResponse({
                'error': 'Empty response from AI',
                'enhanced': mock_enhance_text(text, context_type),
                'mock': True
            })
            
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
        
    except Exception as e:
        print(f"Gemini API Error: {str(e)}")
        print(traceback.format_exc())
        
        return JsonResponse({
            'error': str(e),
            'enhanced': mock_enhance_text(text, context_type),
            'mock': True
        })


def mock_enhance_text(text, context_type):
    """Fallback enhancement when Gemini is unavailable"""
    import random
    
    enhancements = {
        'experience': [
            f"• Led initiatives that resulted in 30% productivity increase\n• Managed cross-functional teams to deliver projects on time\n• Implemented innovative solutions saving ₹5L annually",
            f"• Spearheaded development of new processes improving efficiency by 25%\n• Collaborated with stakeholders to define project requirements\n• Trained and mentored junior team members",
            f"• Achieved 98% customer satisfaction rating through excellent service\n• Streamlined operations reducing costs by 20%\n• Recognized as Employee of the Month twice",
        ],
        'education': [
            f"• {text}\n• Graduated with honors (CGPA: 8.5/10)\n• Completed thesis on cutting-edge technology",
            f"• {text}\n• Relevant coursework: Data Structures, Algorithms, Database Management\n• Member of academic excellence club",
        ],
        'project': [
            f"• {text}\n• Technologies used: Python, Django, PostgreSQL\n• Deployed to production with 1000+ daily users",
            f"• {text}\n• Implemented using agile methodology\n• Received positive feedback from stakeholders",
        ],
        'summary': [
            f"{text} Passionate about technology and innovation. Seeking challenging role in a dynamic organization.",
            f"{text} Proven track record of delivering high-impact solutions. Excellent communication and leadership skills.",
        ],
    }
    
    return random.choice(enhancements.get(context_type, enhancements['experience']))


# ============================================
# PUBLIC SHARING
# ============================================

def public_view(request, shareable_link):
    """Public view for sharing resumes"""
    resume = get_object_or_404(Resume, shareable_link=shareable_link, is_public=True)
    
    context = {
        'resume': resume,
        'experiences': resume.experiences.all().order_by('-start_date'),
        'education': resume.education.all().order_by('-start_date'),
        'skills': resume.skills.all().order_by('category', 'name'),
        'projects': resume.projects.all().order_by('-start_date'),
        'certifications': resume.certifications.all().order_by('-issue_date'),
        'languages': resume.languages.all(),
        'is_public': True,
    }
    
    template_map = {
        'modern': 'resumes/modern.html',
        'classic': 'resumes/classic.html',
        'creative': 'resumes/creative.html',
        'minimal': 'resumes/minimal.html',
        'executive': 'resumes/executive.html',
    }
    
    template_name = template_map.get(resume.template, 'resumes/templates/modern.html')
    return render(request, template_name, context)
def debug_templates(request):
    """Debug view to check template loading"""
    html = "<h1>Template Debug Info</h1>"
    
    # List all possible template paths
    import os
    from django.conf import settings
    
    html += "<h2>Template Directories:</h2><ul>"
    for template_dir in settings.TEMPLATES[0]['DIRS']:
        html += f"<li>{template_dir} - Exists: {os.path.exists(template_dir)}</li>"
        
        if os.path.exists(template_dir):
            html += "<ul>"
            for root, dirs, files in os.walk(template_dir):
                level = root.replace(template_dir, '').count(os.sep)
                indent = '&nbsp;' * 4 * level
                html += f"<li>{indent}{os.path.basename(root)}/</li>"
                for file in files:
                    html += f"<li>{indent}&nbsp;&nbsp;{file}</li>"
            html += "</ul>"
    html += "</ul>"
    
    # Try to load specific template
    template_name = 'resumes/resume_form.html'
    html += f"<h2>Loading template: {template_name}</h2>"
    
    try:
        template = get_template(template_name)
        html += f"<p style='color:green'>✓ Found at: {template.origin.name}</p>"
    except Exception as e:
        html += f"<p style='color:red'>✗ Error: {e}</p>"
        html += f"<pre>{traceback.format_exc()}</pre>"
    
    return HttpResponse(html)