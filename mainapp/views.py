import random
import math
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from .models import UserProfile, Question, InterviewResult, CustomInterview, InterviewSession, InterviewAnswer, ResumeUpload, Role

def home(request):
    return render(request, 'mainapp/home.html')

@login_required
def dashboard(request):
    recent_sessions = InterviewSession.objects.filter(user=request.user).order_by('-created_at')[:5]
    context = {
        'recent_sessions': recent_sessions
    }
    return render(request, 'mainapp/dashboard.html', context)

@login_required
def resume_upload(request):
    if request.method == 'POST':
        resume_file = request.FILES.get('resume')
        if resume_file:
            profile, created = UserProfile.objects.get_or_create(user=request.user)
            profile.resume = resume_file
            
            # Enhanced Keyword Matching for multiple branches
            filename = resume_file.name.lower()
            suggested_roles = ["Software Engineer"]
            skills_str = "Communication, Problem Solving"
            
            if 'web' in filename or 'frontend' in filename or 'html' in filename:
                suggested_roles = ["Web Developer", "Frontend Engineer", "Full Stack Developer"]
                skills_str = "HTML, CSS, JavaScript, React, System Design"
            elif 'data' in filename or 'analyst' in filename:
                suggested_roles = ["Data Analyst", "Data Scientist", "Business Analyst"]
                skills_str = "Python, SQL, Machine Learning, Pandas, Data Visualization"
            elif 'python' in filename or 'backend' in filename:
                suggested_roles = ["Python Developer", "Backend Engineer"]
                skills_str = "Python, Django, APIs, SQL, Algorithms"
            elif 'mech' in filename or 'auto' in filename:
                suggested_roles = ["Mechanical Engineer", "Mechanical Design Engineer", "Quality Control Engineer"]
                skills_str = "AutoCAD, SolidWorks, Thermodynamics, Manufacturing"
            elif 'elec' in filename or 'circuit' in filename:
                suggested_roles = ["Electrical Engineer", "Electrical Systems Engineer", "Electronics and Communication Engineer"]
                skills_str = "Circuit Design, MATLAB, Power Systems, Microcontrollers"
            elif 'market' in filename or 'business' in filename or 'manage' in filename:
                suggested_roles = ["Business Analyst", "Digital Marketing Executive", "Project Coordinator", "HR Associate", "Operations Analyst"]
                skills_str = "SEO, Marketing, Leadership, Agile, Project Management"
                
            profile.skills = skills_str
            profile.save()
            
            # Explicitly log this Action in Admin via our new model
            ResumeUpload.objects.create(
                user=request.user,
                resume_file=resume_file
            )
            
            request.session['suggested_roles'] = suggested_roles
            messages.success(request, f"Resume uploaded successfully! Extracted Skills: {skills_str}")
            return redirect('select_role')
    return render(request, 'mainapp/resume_upload.html')

@login_required
def select_role(request):
    if request.method == 'POST':
        selected_role = request.POST.get('role')
        if selected_role:
            # Create a new active interview session
            session = InterviewSession.objects.create(
                user=request.user,
                role=selected_role,
                status='in_progress'
            )
            request.session['current_interview_id'] = session.id
            return redirect('pre_interview_check')
            
    suggested_roles = request.session.get('suggested_roles', ["Software Engineer"])
    all_roles = [
        "Web Developer", "Python Developer", "Data Analyst", "Full Stack Developer", "Machine Learning Engineer",
        "Business Analyst", "Digital Marketing Executive", "HR Associate", "Operations Analyst", "Project Coordinator",
        "Mechanical Design Engineer", "Electrical Systems Engineer", "Quality Control Engineer", "Electronics and Communication Engineer"
    ]
    context = {
        'suggested_roles': suggested_roles,
        'all_roles': all_roles
    }
    return render(request, 'mainapp/select_role.html', context)

@login_required
def create_custom_interview(request):
    if request.method == 'POST':
        job_title = request.POST.get('job_title')
        job_description = request.POST.get('job_description')
        tech_skills = request.POST.get('technical_skills')
        soft_skills = request.POST.get('soft_skills')
        
        CustomInterview.objects.create(
            user=request.user,
            job_title=job_title,
            job_description=job_description,
            technical_skills=tech_skills,
            soft_skills=soft_skills
        )
        
        # Start a session for this custom role
        session = InterviewSession.objects.create(
            user=request.user,
            role=job_title,
            status='in_progress'
        )
        request.session['current_interview_id'] = session.id
        
        messages.success(request, "Custom Interview Created! Starting system check.")
        return redirect('pre_interview_check')
    return redirect('dashboard')

@login_required
def generate_questions(request):
    # Deprecated fallback
    return redirect('dashboard')

@login_required
def pre_interview_check(request):
    session_id = request.session.get('current_interview_id')
    if not session_id:
        messages.warning(request, "Please start an interview first.")
        return redirect('dashboard')
    
    return render(request, 'mainapp/precheck.html')

@login_required
def start_aptitude(request):
    session_id = request.session.get('current_interview_id')
    if not session_id:
        return redirect('dashboard')
        
    interview_session = get_object_or_404(InterviewSession, id=session_id, user=request.user)
    
    # Check if we already have randomized questions for this session
    q_key = f'aptitude_q_ids_{session_id}'
    if q_key not in request.session:
        # Get up to 25 random aptitude questions
        random_qs = list(Question.objects.filter(category='aptitude').order_by('?').values_list('id', flat=True)[:25])
        if not random_qs:
            messages.error(request, "No aptitude questions available in the database. Please populate.")
            return redirect('dashboard')
        request.session[q_key] = random_qs
            
    question_ids = request.session[q_key]
    
    # Get current index from query params, default 0
    q_index = int(request.GET.get('q', 0))
    
    # Handle submission of previous question
    if request.method == 'POST':
        prev_q_id = request.POST.get('question_id')
        action = request.POST.get('action') # 'prev', 'next', 'skip'
        selected_option = request.POST.get('aptitude_answer')
        
        if prev_q_id:
            prev_q = Question.objects.get(id=prev_q_id)
            ans, _ = InterviewAnswer.objects.get_or_create(
                session=interview_session,
                user=request.user,
                question=prev_q
            )
            
            if action == 'skip':
                ans.status = 'skipped'
                ans.score = 0.0
                ans.save()
                next_index = q_index + 1
            else:
                if selected_option:
                    ans.status = 'answered'
                    ans.answer_text = selected_option
                    ans.score = 1.0 if prev_q.correct_option == selected_option else 0.0
                    ans.save()
                    
                if action == 'prev':
                    next_index = max(0, q_index - 1)
                else:
                    next_index = q_index + 1
                    
            if next_index >= len(question_ids):
                return redirect('start_technical')
            return redirect(f"{request.path}?q={next_index}")

    current_q_id = question_ids[q_index]
    current_question = get_object_or_404(Question, id=current_q_id)
    
    existing_answer = InterviewAnswer.objects.filter(
        session=interview_session, user=request.user, question=current_question
    ).first()
    
    # Build navigation status map for each question in this round
    all_answers = InterviewAnswer.objects.filter(session=interview_session).values('question_id', 'status')
    status_map = {a['question_id']: a['status'] for a in all_answers}
    
    question_status_list = []
    for i, q_id in enumerate(question_ids):
        question_status_list.append({
            'num': i + 1,
            'status': status_map.get(q_id, 'not_visited'),
            'is_current': i == q_index
        })
    
    context = {
        'question': current_question,
        'existing_answer': existing_answer,
        'question_status_list': question_status_list,
        'current_num': q_index + 1,
        'total_num': len(question_ids),
        'progress_pct': int(((q_index + 1) / len(question_ids)) * 100)
    }
    return render(request, 'mainapp/aptitude.html', context)

@login_required
def start_technical(request):
    session_id = request.session.get('current_interview_id')
    if not session_id:
        return redirect('dashboard')
        
    interview_session = get_object_or_404(InterviewSession, id=session_id, user=request.user)
    
    q_key = f'technical_q_ids_{session_id}'
    if q_key not in request.session:
        # Fallback role logic if the role isn't explicitly in the DB
        db_roles = set(Question.objects.filter(category='technical').values_list('role', flat=True))
        best_matching_role = None
        
        for r in db_roles:
            if r and r.lower() in interview_session.role.lower():
                best_matching_role = r
                break
                
        # If no match found, fallback to generic or just any tech question
        if best_matching_role:
             random_qs = list(Question.objects.filter(category='technical', role=best_matching_role).order_by('?').values_list('id', flat=True)[:5])
        else:
             random_qs = list(Question.objects.filter(category='technical').order_by('?').values_list('id', flat=True)[:5])
             
        if not random_qs:
            messages.error(request, "Insufficient questions in database.")
            return redirect('dashboard')
            
        request.session[q_key] = random_qs

    question_ids = request.session[q_key]
    q_index = int(request.GET.get('q', 0))
    
    if request.method == 'POST':
        prev_q_id = request.POST.get('question_id')
        action = request.POST.get('action')
        answer_text = request.POST.get('tech_answer')
        
        if prev_q_id:
            prev_q = Question.objects.get(id=prev_q_id)
            ans, _ = InterviewAnswer.objects.get_or_create(
                session=interview_session,
                user=request.user,
                question=prev_q
            )
            if action == 'skip':
                ans.status = 'skipped'
                ans.score = 0.0
                ans.save()
                next_index = q_index + 1
            else:
                if answer_text:
                    ans.status = 'answered'
                    ans.answer_text = answer_text
                    word_count = len(answer_text.split())
                    ans.score = min(word_count / 10.0, 10.0)
                    ans.save()
                
                if action == 'prev':
                    next_index = max(0, q_index - 1)
                else:
                    next_index = q_index + 1
            
            if next_index >= len(question_ids):
                return redirect('start_hr')
            return redirect(f"{request.path}?q={next_index}")

    current_q_id = question_ids[q_index]
    current_question = get_object_or_404(Question, id=current_q_id)
    
    existing_answer = InterviewAnswer.objects.filter(
        session=interview_session, user=request.user, question=current_question
    ).first()
    
    # Build navigation status list for this technical round
    all_answers = InterviewAnswer.objects.filter(session=interview_session).values('question_id', 'status')
    status_map = {a['question_id']: a['status'] for a in all_answers}
    question_status_list = [
        {
            'num': i + 1,
            'status': status_map.get(q_id, 'not_visited'),
            'is_current': i == q_index
        } for i, q_id in enumerate(question_ids)
    ]
    
    context = {
        'question': current_question,
        'existing_answer': existing_answer,
        'question_status_list': question_status_list,
        'current_num': q_index + 1,
        'total_num': len(question_ids),
        'progress_pct': int(((q_index + 1) / len(question_ids)) * 100)
    }
    return render(request, 'mainapp/technical.html', context)

@login_required
def start_hr(request):
    session_id = request.session.get('current_interview_id')
    if not session_id:
        return redirect('dashboard')
        
    interview_session = get_object_or_404(InterviewSession, id=session_id)
    
    q_key = f'hr_q_ids_{session_id}'
    if q_key not in request.session:
        random_qs = list(Question.objects.filter(category='hr').order_by('?').values_list('id', flat=True)[:5])
        if not random_qs:
            messages.error(request, "Insufficient HR questions in database.")
            return redirect('dashboard')
        request.session[q_key] = random_qs

    question_ids = request.session[q_key]
    q_index = int(request.GET.get('q', 0))
    
    if request.method == 'POST':
        prev_q_id = request.POST.get('question_id')
        action = request.POST.get('action')
        answer_text = request.POST.get('hr_answer')
        
        if prev_q_id:
            prev_q = Question.objects.get(id=prev_q_id)
            ans, _ = InterviewAnswer.objects.get_or_create(
                session=interview_session,
                user=request.user,
                question=prev_q
            )
            if action == 'skip':
                ans.status = 'skipped'
                ans.score = 0.0
                ans.save()
                next_index = q_index + 1
            else:
                if answer_text:
                    ans.status = 'answered'
                    ans.answer_text = answer_text
                    word_count = len(answer_text.split())
                    ans.score = min(word_count / 5.0, 10.0)
                    ans.save()
                
                if action == 'prev':
                    next_index = max(0, q_index - 1)
                else:
                    next_index = q_index + 1
            
            if next_index >= len(question_ids):
                return redirect('evaluate_answers')
            return redirect(f"{request.path}?q={next_index}")

    current_q_id = question_ids[q_index]
    current_question = get_object_or_404(Question, id=current_q_id)
    
    existing_answer = InterviewAnswer.objects.filter(
        session=interview_session, user=request.user, question=current_question
    ).first()
    
    # Build navigation status list for this HR round
    all_answers = InterviewAnswer.objects.filter(session=interview_session).values('question_id', 'status')
    status_map = {a['question_id']: a['status'] for a in all_answers}
    question_status_list = [
        {
            'num': i + 1,
            'status': status_map.get(q_id, 'not_visited'),
            'is_current': i == q_index
        } for i, q_id in enumerate(question_ids)
    ]
    
    context = {
        'question': current_question,
        'existing_answer': existing_answer,
        'question_status_list': question_status_list,
        'current_num': q_index + 1,
        'total_num': len(question_ids),
        'progress_pct': int(((q_index + 1) / len(question_ids)) * 100)
    }
    return render(request, 'mainapp/hr.html', context)

@login_required
def evaluate_answers(request):
    session_id = request.session.get('current_interview_id')
    if not session_id:
        return redirect('dashboard')
        
    interview_session = get_object_or_404(InterviewSession, id=session_id, user=request.user)
    answers = InterviewAnswer.objects.filter(session=interview_session)
    
    aptitude_answers = answers.filter(question__category='aptitude')
    tech_answers = answers.filter(question__category='technical')
    hr_answers = answers.filter(question__category='hr')
    
    # Per-spec aptitude stats: correct, wrong, skipped, total and % score
    total_apt_questions = aptitude_answers.count()
    correct_answers = aptitude_answers.filter(score__gt=0).count()
    wrong_answers = aptitude_answers.filter(score=0, status='answered').count()
    skipped_answers = aptitude_answers.filter(status='skipped').count()
    aptitude_percentage = int((correct_answers / total_apt_questions) * 100) if total_apt_questions > 0 else 0
    
    # Calculate scores normalized to 10 for each round
    apt_score = (sum(a.score for a in aptitude_answers) / total_apt_questions * 10) if total_apt_questions > 0 else 0
    
    total_tech_possible = tech_answers.count() * 10
    tech_score = (sum(a.score for a in tech_answers) / total_tech_possible * 10) if total_tech_possible > 0 else 0
    
    total_hr_possible = hr_answers.count() * 10
    hr_score = (sum(a.score for a in hr_answers) / total_hr_possible * 10) if total_hr_possible > 0 else 0
    
    total_score = (apt_score + tech_score + hr_score) / 3

    # Generate Structured Feedback
    feedback = f"### Performance Report for {interview_session.role}\n\n"
    feedback += "#### Strengths:\n"
    
    if apt_score >= 7:
        feedback += "- Strong logical reasoning and quantitative skills.\n"
    if tech_score >= 7:
        feedback += f"- Excellent technical understanding of {interview_session.role} concepts.\n"
    if hr_score >= 7:
        feedback += "- Clear communication and good articulation in behavioral scenarios.\n"
    if apt_score < 7 and tech_score < 7 and hr_score < 7:
        feedback += "- Good effort completing the comprehensive interview rounds.\n"
        
    feedback += "\n#### Areas to Improve:\n"
    
    if apt_score < 5:
        feedback += "- Aptitude accuracy is below average. Focus heavily on practice tests.\n"
    if tech_score < 5:
        feedback += "- Technical fundamentals need significant brush up.\n"
    if hr_score < 5:
        feedback += "- Behavioral answers lacked detail. Try to use the STAR method (Situation, Task, Action, Result).\n"
    if apt_score >= 5 and tech_score >= 5 and hr_score >= 5:
        feedback += "- No major critical weaknesses, but aim for higher consistency.\n"
        
    feedback += "\n#### Actionable Suggestions:\n"
    feedback += "- Practice explaining your technical decisions out loud.\n"
    if hr_score < 7:
        feedback += "- Improve confidence and pacing while speaking during HR questions.\n"
    if apt_score < 7:
        feedback += "- Review basic quantitative and logical puzzles daily.\n"

    InterviewResult.objects.create(
        user=request.user,
        session=interview_session,
        correct_answers=correct_answers,
        wrong_answers=wrong_answers,
        skipped_answers=skipped_answers,
        aptitude_score=round(apt_score, 1),
        technical_score=round(tech_score, 1),
        hr_score=round(hr_score, 1),
        total_score=round(total_score, 1),
        feedback=feedback,
        # Store aptitude stats for result breakdown
        # (we can always recompute, but storing simplifies history views)
    )
    
    interview_session.status = 'completed'
    interview_session.save()
    
    # Clear session ID
    if 'current_interview_id' in request.session:
        del request.session['current_interview_id']
        
    return redirect('results')

@login_required
def results(request):
    latest_result = InterviewResult.objects.filter(user=request.user).order_by('-date').first()
    
    improvement_data = None
    all_answers = None
    aptitude_total_questions = 0
    aptitude_percentage = 0
    history_results = None
    if latest_result:
        # Check against previous result for the same role
        previous_result = InterviewResult.objects.filter(
            user=request.user, 
            session__role=latest_result.session.role
        ).exclude(id=latest_result.id).order_by('-date').first()
        
        if previous_result:
            improvement_data = {
                'aptitude': round(latest_result.aptitude_score - previous_result.aptitude_score, 1),
                'technical': round(latest_result.technical_score - previous_result.technical_score, 1),
                'hr': round(latest_result.hr_score - previous_result.hr_score, 1),
                'total': round(latest_result.total_score - previous_result.total_score, 1),
                'prev_total': previous_result.total_score,
                'prev_aptitude': previous_result.aptitude_score,
                'prev_technical': previous_result.technical_score,
                'prev_hr': previous_result.hr_score
            }
            
        all_answers = InterviewAnswer.objects.filter(session=latest_result.session).order_by('question__category', 'id')
        
        aptitude_total_questions = all_answers.filter(question__category='aptitude').count()
        aptitude_percentage = int((latest_result.correct_answers / aptitude_total_questions) * 100) if aptitude_total_questions > 0 else 0
        
        history_results = InterviewResult.objects.filter(user=request.user).select_related('session').order_by('-date')[:10]
        
    context = {
        'result': latest_result,
        'improvement': improvement_data,
        'all_answers': all_answers,
        'aptitude_total_questions': aptitude_total_questions,
        'aptitude_percentage': aptitude_percentage,
        'history_results': history_results
    }
    return render(request, 'mainapp/results.html', context)

@login_required
def profile(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    return render(request, 'mainapp/profile.html', {'profile': profile})

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'mainapp/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'mainapp/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('home')
