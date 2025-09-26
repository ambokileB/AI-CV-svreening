# screening/management/commands/seed_jobs.py
from django.core.management.base import BaseCommand
from screening.models import JobDescription

class Command(BaseCommand):
    help = 'Create default job descriptions'
    
    def handle(self, *args, **options):
        jobs = [
            {
                'title': 'Data Engineer',
                'description': 'Data Engineer with expertise in Python, SQL, ETL pipelines, Apache Spark, AWS cloud services, data warehousing, and big data processing.',
                'required_skills': 'python, sql, etl, aws, spark, data pipeline, data warehouse, big data'
            },
            {
                'title': 'Software Developer',
                'description': 'Software Developer with experience in Python, Java, JavaScript, web development frameworks, and database management.',
                'required_skills': 'python, java, javascript, web development, database, sql'
            },
            {
                'title': 'DevOps Engineer',
                'description': 'DevOps Engineer with expertise in AWS, Docker, Kubernetes, CI/CD pipelines, and cloud infrastructure.',
                'required_skills': 'aws, docker, kubernetes, ci/cd, cloud, linux'
            }
        ]
        
        for job_data in jobs:
            job, created = JobDescription.objects.get_or_create(
                title=job_data['title'],
                defaults={
                    'description': job_data['description'],
                    'required_skills': job_data['required_skills'],
                    'is_active': True
                }
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created job: {job.title}'))
            else:
                self.stdout.write(self.style.WARNING(f'Job already exists: {job.title}'))