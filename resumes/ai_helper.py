import os
from google import genai
from django.conf import settings

# Configure Gemini API
GEMINI_API_KEY = getattr(settings, 'GEMINI_API_KEY', None)
GEMINI_AVAILABLE = False
client = None

if GEMINI_API_KEY:
    try:
        # Initialize the client (new SDK style)
        client = genai.Client(api_key=GEMINI_API_KEY)
        GEMINI_AVAILABLE = True
        print("✅ Gemini AI (new SDK) configured successfully")
    except Exception as e:
        print(f"❌ Gemini AI configuration failed: {e}")

def enhance_text(text, context_type='experience'):
    """
    Enhance text using Gemini AI based on context
    
    Args:
        text (str): Original text to enhance
        context_type (str): Type of content ('experience', 'education', 'project', 'summary')
    
    Returns:
        str: Enhanced text or original text if AI is unavailable
    """
    if not GEMINI_AVAILABLE or not client or not text:
        return mock_enhance_text(text, context_type)
    
    try:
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
        
        # Call Gemini API using new SDK
        response = client.models.generate_content(
            model='gemini-1.5-flash',
            contents=prompt
        )
        
        if response and response.text:
            return response.text.strip()
        else:
            return mock_enhance_text(text, context_type)
            
    except Exception as e:
        print(f"AI Enhancement Error: {e}")
        return mock_enhance_text(text, context_type)

def mock_enhance_text(text, context_type='experience'):
    """Fallback enhancement when AI is unavailable"""
    import random
    
    if not text:
        return text
    
    enhancements = {
        'experience': [
            f"• Led initiatives that resulted in 30% productivity increase\n• Managed cross-functional teams to deliver projects on time\n• Implemented innovative solutions saving significant costs",
            f"• Spearheaded development of new processes improving efficiency by 25%\n• Collaborated with stakeholders to define project requirements\n• Trained and mentored junior team members",
            f"• Achieved 98% customer satisfaction rating through excellent service\n• Streamlined operations reducing costs by 20%\n• Recognized as Employee of the Month",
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
