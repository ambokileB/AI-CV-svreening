from django import forms
from .models import JobDescription

class CVUploadForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Get active jobs or empty queryset
        active_jobs = JobDescription.objects.filter(is_active=True)
        
        self.fields['job'] = forms.ModelChoiceField(
            queryset=active_jobs,
            empty_label="Select Job Position",
            widget=forms.Select(attrs={'class': 'form-control'}),
            required=True
        )
    
    cv_file = forms.FileField(
        label="Upload CV",
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.docx'}),
        required=True
    )
    candidate_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Candidate Name'}),
        required=True
    )
    candidate_email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Candidate Email'})
    )

class JobDescriptionForm(forms.ModelForm):
    class Meta:
        model = JobDescription
        fields = ['title', 'description', 'required_skills', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Data Engineer'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 4,
                'placeholder': 'Describe the job responsibilities and requirements...'
            }),
            'required_skills': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3,
                'placeholder': 'python, sql, aws, docker, kubernetes, ci/cd, ...'
            }),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }
        labels = {
            'is_active': 'Active (available for screening)'
        }