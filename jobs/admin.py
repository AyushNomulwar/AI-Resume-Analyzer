from django.contrib import admin
from .models import Skill, Job

@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'created_at')
    search_fields = ('title', 'company')
    list_filter = ('created_at',)
    filter_horizontal = ('required_skills',)
