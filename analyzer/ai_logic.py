import PyPDF2
from jobs.models import Skill

def extract_text_from_pdf(file_path):
    """
    Extracts text from a given PDF file.
    """
    text = ""
    try:
        with open(file_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + " "
    except Exception as e:
        print(f"Error reading PDF: {e}")
    return text.strip()

def extract_skills_from_text(text):
    """
    Finds matching skills in the text from the global Skills database.
    We convert both text and skills to lowercase for case-insensitive matching.
    """
    if not text:
        return []
    
    found_skills = []
    text_lower = text.lower()
    
    # In a real app, this might be heavily optimized or use NLP (spaCy).
    # Here, we do simple keyword matching against the database.
    all_skills = Skill.objects.all()
    
    for skill in all_skills:
        # Simple exact word matching (boundary might be needed but simple phrase matching works for now)
        if skill.name.lower() in text_lower:
            found_skills.append(skill.name)
            
    return found_skills

def calculate_match(resume_skills, job_skills):
    """
    Calculates the matching percentage between the resume and a job's required skills.
    Returns: match_score, matching_skills, missing_skills
    """
    resume_set = set([s.lower() for s in resume_skills])
    job_set = set([s.lower() for s in job_skills])
    
    if not job_set:
        return 100.0, list(resume_skills), []
    
    matched = job_set.intersection(resume_set)
    missing = job_set.difference(resume_set)
    
    score = (len(matched) / len(job_set)) * 100
    
    # Format the return lists back to their original case if possible
    # We will just return the lowercase versions or map them back.
    # We'll rely on the original lists for matching names.
    matching_skills_list = [s for s in job_skills if s.lower() in matched]
    missing_skills_list = [s for s in job_skills if s.lower() in missing]
    
    return round(score, 2), matching_skills_list, missing_skills_list
