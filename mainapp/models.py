from django.db import models
from django.contrib.auth.models import User

class Role(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return self.name

class ResumeUpload(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    resume_file = models.FileField(upload_to="resumes/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    skills = models.TextField(blank=True, help_text="Comma-separated skills extracted from resume")

    def __str__(self):
        return self.user.username

class Question(models.Model):
    CATEGORY_CHOICES = [
        ('aptitude', 'Aptitude'),
        ('technical', 'Technical'),
        ('hr', 'HR')
    ]
    question_text = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    role = models.CharField(max_length=100, blank=True, null=True, help_text="Specific job role if applicable")
    topic = models.CharField(max_length=150, blank=True, null=True, help_text="Specific topic like 'Number Series'")
    
    # Simple choice storage for aptitude
    option_a = models.CharField(max_length=100, blank=True, null=True)
    option_b = models.CharField(max_length=100, blank=True, null=True)
    option_c = models.CharField(max_length=100, blank=True, null=True)
    option_d = models.CharField(max_length=100, blank=True, null=True)
    correct_option = models.CharField(max_length=1, blank=True, null=True, help_text="A, B, C, or D")
    difficulty = models.CharField(max_length=20, default="medium")

    def __str__(self):
        return f"[{self.category}] {self.question_text[:30]}"

class InterviewSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=100)
    status = models.CharField(max_length=20, default='in_progress')  # in_progress, completed
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.role} ({self.status})"

class InterviewAnswer(models.Model):
    session = models.ForeignKey(InterviewSession, on_delete=models.CASCADE, null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    answer_text = models.TextField(blank=True, null=True)
    score = models.FloatField(default=0.0)
    status = models.CharField(max_length=20, default='not_visited') # not_visited, answered, skipped

    def __str__(self):
        return f"{self.user.username}'s answer to {self.question.id} ({self.status})"

class InterviewResult(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    session = models.ForeignKey(InterviewSession, on_delete=models.CASCADE, null=True, blank=True)
    
    # Granular Counts
    correct_answers = models.IntegerField(default=0)
    wrong_answers = models.IntegerField(default=0)
    skipped_answers = models.IntegerField(default=0)
    
    aptitude_score = models.FloatField(default=0.0)
    technical_score = models.FloatField(default=0.0)
    hr_score = models.FloatField(default=0.0)
    total_score = models.FloatField(default=0.0)
    feedback = models.TextField(blank=True)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Results for {self.user.username} on {self.date.strftime('%Y-%m-%d')}"

class CustomInterview(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    job_title = models.CharField(max_length=150)
    job_description = models.TextField()
    technical_skills = models.TextField(help_text="Comma-separated technical skills")
    soft_skills = models.TextField(help_text="Comma-separated soft skills")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.job_title} Interview for {self.user.username}"
