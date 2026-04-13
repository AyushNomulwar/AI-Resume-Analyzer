from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Resume, MatchResult
from jobs.models import Job
from .ai_logic import extract_text_from_pdf, extract_skills_from_text, calculate_match
from django.contrib import messages
from django.http import HttpResponse

@login_required
def dashboard(request):
    results = MatchResult.objects.filter(user=request.user).order_by('-analyzed_at')
    
    # Calculate average ATS score
    avg_score = 0
    if results.exists():
        avg_score = sum(r.score for r in results) / results.count()
        
    context = {
        'results': results,
        'avg_score': round(avg_score, 1),
        'total_analyzed': results.count()
    }
    return render(request, 'analyzer/dashboard.html', context)

@login_required
def upload_resume(request):
    if request.method == 'POST':
        if 'resume' not in request.FILES:
            messages.error(request, "Please provide a resume file.")
            return redirect('analyzer:upload')
            
        job_id = request.POST.get('job_id')
        if not job_id:
            messages.error(request, "Please select a job to compare against.")
            return redirect('analyzer:upload')
            
        file = request.FILES['resume']
        job = get_object_or_404(Job, id=job_id)
        
        # Save resume to DB temporarily
        resume_record = Resume.objects.create(user=request.user, file=file)
        
        # Extract text using AI logic
        text_content = extract_text_from_pdf(resume_record.file.path)
        resume_record.text_content = text_content
        
        # Extract skills using AI logic
        found_skills = extract_skills_from_text(text_content)
        resume_record.extracted_skills = found_skills
        resume_record.save()
        
        # Get Job Required Skills
        job_skills = [skill.name for skill in job.required_skills.all()]
        
        # Calculate matching score
        score, matching, missing = calculate_match(found_skills, job_skills)
        
        # Save Result
        result_record = MatchResult.objects.create(
            user=request.user,
            resume=resume_record,
            job=job,
            score=score,
            matching_skills=matching,
            missing_skills=missing
        )
        
        return redirect('analyzer:results', result_id=result_record.id)
        
    # GET method - fetch jobs to populate dropdown
    jobs = Job.objects.all()
    return render(request, 'analyzer/upload.html', {'jobs': jobs})

@login_required
def results_view(request, result_id):
    result = get_object_or_404(MatchResult, id=result_id, user=request.user)
    
    # Determine color of score meter
    score_color = "#ef4444" # red
    if result.score >= 70:
        score_color = "#22c55e" # green
    elif result.score >= 40:
        score_color = "#eab308" # yellow
        
    return render(request, 'analyzer/results.html', {
        'result': result,
        'score_color': score_color
    })

@login_required
def download_optimized_resume(request, result_id):
    result = get_object_or_404(MatchResult, id=result_id, user=request.user)
    
    # Original resume text
    original_text = result.resume.text_content or "No text was successfully extracted from your original PDF."
    
    # Build text file content
    content = ""
    content += "=" * 50 + "\n"
    content += "   OPTIMIZED RESUME TEXT - ATS RECOMMENDED\n"
    content += "=" * 50 + "\n\n"
    
    if result.missing_skills:
        content += "🚀 HIGH PRIORITY: ADD THESE MISSING SKILLS\n"
        content += "-" * 50 + "\n"
        content += "To drastically improve your ATS Score for the '" + result.job.title + "' role, \n"
        content += "ensure the following keywords are added to your resume organically:\n\n"
        for skill in result.missing_skills:
            content += f"  - {skill}\n"
        content += "\nSuggestions on where to add them:\n"
        content += "1. 'Technical Skills' or 'Core Competencies' section as a comma-separated list.\n"
        content += "2. In your 'Experience' section bullet points (e.g., 'Developed scalable solutions using [Skill]').\n"
        content += "3. In your professional summary at the top.\n\n"
        content += "=" * 50 + "\n\n"
        
    content += "--- YOUR ORIGINAL RESUME TEXT ---\n\n"
    content += original_text
    
    # Return as downloadable text file
    response = HttpResponse(content, content_type='text/plain')
    response['Content-Disposition'] = f'attachment; filename="optimized_resume_{result.id}.txt"'
    return response
