from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
from django.contrib import messages
from django.db.models import Avg
from django.utils import timezone
from .models import Candidate, JobDescription
from .forms import CVUploadForm, JobDescriptionForm
from .utils.screening_module import screen_cv, REQUIRED_SKILLS

# ==================== WEB PAGES ====================

def home_page(request):
    """Home page with dashboard overview"""
    total_candidates = Candidate.objects.count()
    total_jobs = JobDescription.objects.filter(is_active=True).count()
    recent_candidates = Candidate.objects.all().select_related('job').order_by('-screened_at')[:5]
    
    return render(request, 'screening/home.html', {
        'total_candidates': total_candidates,
        'total_jobs': total_jobs,
        'recent_candidates': recent_candidates
    })

def upload_cv(request):
    """Handle CV upload and screening"""
    active_jobs = JobDescription.objects.filter(is_active=True)
    
    if not active_jobs.exists():
        messages.warning(request, 'No active job positions available. Please create a job description first.')
        return redirect('create_job')
    
    if request.method == 'POST':
        form = CVUploadForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                job = form.cleaned_data['job']
                cv_file = request.FILES['cv_file']
                candidate_name = form.cleaned_data['candidate_name']
                candidate_email = form.cleaned_data['candidate_email']
                
                results = screen_cv(
                    cv_file.read(),
                    cv_file.name,
                    job.description
                )
                
                candidate = Candidate.objects.create(
                    name=candidate_name,
                    email=candidate_email,
                    cv_file=cv_file,
                    job=job,
                    final_score=results['final_score'],
                    tfidf_score=results['tfidf_score'],
                    skill_score=results['skill_score'],
                    found_skills=', '.join(results['found_skills']),
                    missing_skills=', '.join(results['missing_skills']),
                    status=results['status'].replace(' ', '_').upper()
                )
                
                messages.success(request, f'CV screened successfully! Score: {results["final_score"]}%')
                return redirect('candidate_detail', candidate_id=candidate.id)
                
            except Exception as e:
                messages.error(request, f'Error screening CV: {str(e)}')
    else:
        form = CVUploadForm()
    
    return render(request, 'screening/upload_cv.html', {'form': form})

def candidate_list(request):
    """List all screened candidates"""
    candidates = Candidate.objects.all().select_related('job').order_by('-screened_at')
    return render(request, 'screening/candidate_list.html', {'candidates': candidates})

def candidate_detail(request, candidate_id):
    """Show detailed view of a candidate"""
    candidate = get_object_or_404(Candidate, id=candidate_id)
    return render(request, 'screening/candidate_detail.html', {'candidate': candidate})

def job_list(request):
    """List all job descriptions"""
    jobs = JobDescription.objects.all().order_by('-is_active', 'title')
    return render(request, 'screening/job_list.html', {'jobs': jobs})

def create_job(request):
    """Create a new job description"""
    if request.method == 'POST':
        form = JobDescriptionForm(request.POST)
        if form.is_valid():
            job = form.save()
            messages.success(request, f'Job "{job.title}" created successfully!')
            return redirect('job_list')
    else:
        form = JobDescriptionForm()
    
    return render(request, 'screening/create_job.html', {'form': form})

def toggle_job(request, job_id):
    """Toggle job active status"""
    job = get_object_or_404(JobDescription, id=job_id)
    job.is_active = not job.is_active
    job.save()
    
    action = "activated" if job.is_active else "deactivated"
    messages.success(request, f'Job "{job.title}" {action} successfully!')
    return redirect('job_list')

def delete_job(request, job_id):
    """Delete a job description"""
    job = get_object_or_404(JobDescription, id=job_id)
    job_title = job.title
    job.delete()
    
    messages.success(request, f'Job "{job_title}" deleted successfully!')
    return redirect('job_list')

def api_docs(request):
    """API Documentation Page"""
    return render(request, 'screening/api_docs.html')

# ==================== API ENDPOINTS ====================

@csrf_exempt
@require_POST
def api_screen_cv(request):
    """
    API Endpoint: Screen a CV file
    POST /api/screen/
    """
    try:
        if 'cv_file' not in request.FILES:
            return JsonResponse({
                'success': False,
                'error': 'No CV file uploaded. Please provide a CV file.'
            }, status=400)
        
        cv_file = request.FILES['cv_file']
        job_description = request.POST.get('job_description', '')
        
        if not cv_file.name.lower().endswith(('.pdf', '.docx')):
            return JsonResponse({
                'success': False,
                'error': 'Invalid file format. Please upload PDF or DOCX files only.'
            }, status=400)
        
        if not job_description.strip():
            return JsonResponse({
                'success': False,
                'error': 'Job description is required.'
            }, status=400)
        
        results = screen_cv(
            cv_file.read(),
            cv_file.name,
            job_description
        )
        
        job, created = JobDescription.objects.get_or_create(
            title="API Upload",
            defaults={
                'description': job_description,
                'required_skills': ', '.join(REQUIRED_SKILLS),
                'is_active': True
            }
        )
        
        candidate = Candidate.objects.create(
            name=cv_file.name,
            cv_file=cv_file,
            job=job,
            final_score=results['final_score'],
            tfidf_score=results['tfidf_score'],
            skill_score=results['skill_score'],
            found_skills=', '.join(results['found_skills']),
            missing_skills=', '.join(results['missing_skills']),
            status=results['status'].replace(' ', '_').upper()
        )
        
        return JsonResponse({
            'success': True,
            'message': 'CV screened successfully',
            'data': {
                'candidate_id': candidate.id,
                'results': results,
                'screened_at': candidate.screened_at.isoformat()
            }
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }, status=500)

@require_GET
def api_get_candidates(request):
    """
    API Endpoint: Get all candidates
    GET /api/candidates/
    """
    try:
        candidates = Candidate.objects.all().select_related('job').order_by('-screened_at')
        
        candidates_data = []
        for candidate in candidates:
            candidates_data.append({
                'id': candidate.id,
                'name': candidate.name,
                'email': candidate.email,
                'job_title': candidate.job.title,
                'final_score': candidate.final_score,
                'status': candidate.status,
                'status_display': candidate.get_status_display(),
                'screened_at': candidate.screened_at.isoformat(),
                'cv_url': request.build_absolute_uri(candidate.cv_file.url) if candidate.cv_file else None,
                'skills_match': candidate.found_skills
            })
        
        return JsonResponse({
            'success': True,
            'count': len(candidates_data),
            'candidates': candidates_data
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@require_GET
def api_get_candidate(request, candidate_id):
    """
    API Endpoint: Get specific candidate
    GET /api/candidates/<id>/
    """
    try:
        candidate = get_object_or_404(Candidate, id=candidate_id)
        
        candidate_data = {
            'id': candidate.id,
            'name': candidate.name,
            'email': candidate.email,
            'phone': candidate.phone,
            'job': {
                'id': candidate.job.id,
                'title': candidate.job.title,
                'description': candidate.job.description
            },
            'scores': {
                'final_score': candidate.final_score,
                'tfidf_score': candidate.tfidf_score,
                'skill_score': candidate.skill_score
            },
            'skills': {
                'found': candidate.found_skills.split(', ') if candidate.found_skills else [],
                'missing': candidate.missing_skills.split(', ') if candidate.missing_skills else []
            },
            'status': candidate.status,
            'status_display': candidate.get_status_display(),
            'screened_at': candidate.screened_at.isoformat(),
            'cv_url': request.build_absolute_uri(candidate.cv_file.url) if candidate.cv_file else None
        }
        
        return JsonResponse({
            'success': True,
            'candidate': candidate_data
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@require_GET
def api_get_jobs(request):
    """
    API Endpoint: Get all jobs
    GET /api/jobs/
    """
    try:
        jobs = JobDescription.objects.filter(is_active=True)
        
        jobs_data = []
        for job in jobs:
            jobs_data.append({
                'id': job.id,
                'title': job.title,
                'description': job.description,
                'required_skills': job.required_skills.split(', ') if job.required_skills else [],
                'is_active': job.is_active,
                'created_at': job.created_at.isoformat()
            })
        
        return JsonResponse({
            'success': True,
            'count': len(jobs_data),
            'jobs': jobs_data
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@require_GET
def api_get_stats(request):
    """
    API Endpoint: Get dashboard statistics
    GET /api/stats/
    """
    try:
        total_candidates = Candidate.objects.count()
        total_jobs = JobDescription.objects.filter(is_active=True).count()
        
        candidates = Candidate.objects.all()
        avg_score = candidates.aggregate(avg_score=Avg('final_score'))['avg_score'] or 0
        
        status_counts = {
            'HIGHLY_RECOMMENDED': candidates.filter(status='HIGHLY_RECOMMENDED').count(),
            'RECOMMENDED': candidates.filter(status='RECOMMENDED').count(),
            'REVIEW': candidates.filter(status='REVIEW').count(),
            'REJECTED': candidates.filter(status='REJECTED').count()
        }
        
        return JsonResponse({
            'success': True,
            'stats': {
                'total_candidates': total_candidates,
                'total_jobs': total_jobs,
                'average_score': round(avg_score, 2),
                'status_distribution': status_counts,
                'last_updated': timezone.now().isoformat()
            }
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@require_GET
def api_root(request):
    """
    API Root Endpoint: List all available endpoints
    GET /api/
    """
    base_url = request.build_absolute_uri('/')
    
    endpoints = {
        'screen_cv': {
            'endpoint': base_url + 'api/screen/',
            'method': 'POST',
            'description': 'Screen a CV file',
            'parameters': {
                'cv_file': 'PDF or DOCX file',
                'job_description': 'String describing the job requirements'
            }
        },
        'get_candidates': {
            'endpoint': base_url + 'api/candidates/',
            'method': 'GET',
            'description': 'Get all screened candidates'
        },
        'get_candidate': {
            'endpoint': base_url + 'api/candidates/{id}/',
            'method': 'GET',
            'description': 'Get specific candidate details'
        },
        'get_jobs': {
            'endpoint': base_url + 'api/jobs/',
            'method': 'GET',
            'description': 'Get all job descriptions'
        },
        'get_stats': {
            'endpoint': base_url + 'api/stats/',
            'method': 'GET',
            'description': 'Get dashboard statistics'
        }
    }
    
    return JsonResponse({
        'message': 'CV Screening API',
        'version': '1.0.0',
        'endpoints': endpoints
    })