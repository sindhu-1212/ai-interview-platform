from django.contrib import admin
from .models import Question, InterviewResult, ResumeUpload, Role, UserProfile, InterviewSession, InterviewAnswer, CustomInterview

class QuestionAdmin(admin.ModelAdmin):
    list_display = ("role", "category", "difficulty", "question_text_short")
    list_filter = ("role", "category", "difficulty")
    search_fields = ("question_text", "role")
    
    def question_text_short(self, obj):
        return obj.question_text[:50] + "..." if len(obj.question_text) > 50 else obj.question_text
    question_text_short.short_description = "Question Text"

class InterviewResultAdmin(admin.ModelAdmin):
    list_display = ("user", "get_role", "aptitude_score", "technical_score", "hr_score", "total_score", "date")
    list_filter = ("date",)
    search_fields = ("user__username", "session__role")
    
    def get_role(self, obj):
        return obj.session.role if obj.session else "N/A"
    get_role.short_description = 'Role'

class ResumeUploadAdmin(admin.ModelAdmin):
    list_display = ("user", "resume_file", "uploaded_at")
    list_filter = ("uploaded_at",)
    search_fields = ("user__username",)

class RoleAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)

admin.site.register(Question, QuestionAdmin)
admin.site.register(InterviewResult, InterviewResultAdmin)
admin.site.register(ResumeUpload, ResumeUploadAdmin)
admin.site.register(Role, RoleAdmin)

# Registering remaining models for completeness
admin.site.register(UserProfile)
admin.site.register(InterviewSession)
admin.site.register(InterviewAnswer)
admin.site.register(CustomInterview)
