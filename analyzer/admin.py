from django.contrib import admin
from .models import Resume, MatchResult

@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ('user', 'uploaded_at')
    search_fields = ('user__username',)

@admin.register(MatchResult)
class MatchResultAdmin(admin.ModelAdmin):
    list_display = ('user', 'job', 'score', 'analyzed_at')
    list_filter = ('job', 'analyzed_at')
    search_fields = ('user__username', 'job__title')
