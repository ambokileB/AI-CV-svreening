
# Create your models here.
from django.db import models

class JobDescription(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    required_skills = models.TextField(help_text="Comma-separated list of skills")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title

class Candidate(models.Model):
    STATUS_CHOICES = [
        ('REJECTED', 'Rejected'),
        ('REVIEW', 'Needs Review'),
        ('RECOMMENDED', 'Recommended'),
        ('HIGHLY_RECOMMENDED', 'Highly Recommended'),
    ]
    
    name = models.CharField(max_length=200)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    cv_file = models.FileField(upload_to='cvs/')
    job = models.ForeignKey(JobDescription, on_delete=models.CASCADE)
    
    # Screening results
    final_score = models.FloatField()
    tfidf_score = models.FloatField()
    skill_score = models.FloatField()
    found_skills = models.TextField()
    missing_skills = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    
    screened_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} - {self.final_score}%"
    
    class Meta:
        ordering = ['-final_score']