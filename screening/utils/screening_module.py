# screening/utils/screening_module.py
import pdfplumber
import docx
import re
import io
import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Download NLTK data automatically
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
except:
    nltk.download('punkt')
    nltk.download('stopwords')
    nltk.download('punkt_tab')  # ← ADD THIS LINE

# Use simple regex-based tokenization instead of NLTK
def extract_simple_keywords(text):
    """
    Simple keyword extraction without NLTK tokenization
    """
    # Convert to lowercase and remove special characters
    text_clean = re.sub(r'[^a-zA-Z\s]', '', text.lower())
    
    # Split into words and remove short words
    words = text_clean.split()
    words = [word for word in words if len(word) > 2]
    
    # Remove stopwords (using simple set instead of NLTK)
    stop_words = {
        'the', 'and', 'for', 'with', 'this', 'that', 'have', 'has', 'had',
        'was', 'were', 'from', 'which', 'you', 'your', 'they', 'their',
        'are', 'will', 'would', 'should', 'could', 'about', 'when', 'where',
        'how', 'why', 'what', 'who', 'whom', 'then', 'than', 'its', 'our',
        'ours', 'yours', 'them', 'him', 'her', 'his', 'hers', 'into', 'onto'
    }
    
    keywords = [word for word in words if word not in stop_words]
    return " ".join(keywords)

# Function kusoma PDF
def read_pdf_from_bytes(file_bytes):
    text = ""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + " "
    except Exception as e:
        print(f"Error reading PDF: {e}")
    return text

# Function kusoma DOCX
def read_docx_from_bytes(file_bytes):
    try:
        doc = docx.Document(io.BytesIO(file_bytes))
        return "\n".join([para.text for para in doc.paragraphs])
    except Exception as e:
        print(f"Error reading DOCX: {e}")
        return ""

# Extract text from uploaded file
def extract_text_from_cv(file_bytes, filename):
    if filename.endswith('.pdf'):
        return read_pdf_from_bytes(file_bytes)
    elif filename.endswith('.docx'):
        return read_docx_from_bytes(file_bytes)
    else:
        return file_bytes.decode('utf-8', errors='ignore')

# Simple skill matching function
def calculate_skill_score(cv_text, required_skills):
    cv_lower = cv_text.lower()
    found_skills = []
    
    for skill in required_skills:
        skill_lower = skill.lower()
        if skill_lower in cv_lower:
            found_skills.append(skill)
        elif skill_lower.replace(" ", "") in cv_lower.replace(" ", ""):
            found_skills.append(skill)
    
    return (len(found_skills) / len(required_skills)) * 100, found_skills

# Combined scoring function
def calculate_comprehensive_score(cv_text, job_description, required_skills, vectorizer):
    cv_clean = extract_simple_keywords(cv_text)
    jd_clean = extract_simple_keywords(job_description)
    
    try:
        tfidf_matrix = vectorizer.transform([cv_clean, jd_clean])
        cosine_score = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0] * 100
    except:
        cosine_score = 0
    
    skill_score, found_skills = calculate_skill_score(cv_text, required_skills)
    final_score = (cosine_score * 0.4) + (skill_score * 0.6)
    
    return final_score, cosine_score, skill_score, found_skills

# Required skills
REQUIRED_SKILLS = [
    "python", "sql", "etl", "aws", "spark", 
    "data pipeline", "cloud", "data warehouse",
    "computer science", "big data", "apache",
    "data engineering", "pandas", "numpy",
    "java", "javascript", "docker", "kubernetes",
    "ci/cd", "linux", "mysql", "postgresql"
]

# Pre-trained vectorizer
def create_vectorizer():
    vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
    
    sample_texts = [
        "data engineer python sql etl aws spark cloud data pipeline",
        "software developer java javascript react nodejs web development",
        "data scientist machine learning python pandas numpy sklearn",
        "cloud engineer aws azure google cloud docker kubernetes devops",
        "database administrator mysql postgresql sql server oracle",
        "experienced data engineer with python sql etl aws spark expertise",
        "full stack developer java javascript react python django spring",
        "python developer django flask fastapi web applications",
        "sql database administrator mysql postgresql query optimization",
        "aws cloud engineer ec2 s3 lambda rds cloudformation",
        "data analyst python sql excel power bi tableau visualization",
        "devops engineer docker kubernetes jenkins ci cd pipelines",
        "backend developer python java nodejs api development",
        "frontend developer javascript react angular vue typescript",
        "machine learning engineer python tensorflow pytorch sklearn"
    ]
    
    vectorizer.fit(sample_texts)
    return vectorizer

# Create the vectorizer
VECTORIZER = create_vectorizer()

# Main screening function
def screen_cv(cv_file_bytes, cv_filename, job_description):
    cv_text = extract_text_from_cv(cv_file_bytes, cv_filename)
    
    final_score, cosine_score, skill_score, found_skills = calculate_comprehensive_score(
        cv_text, job_description, REQUIRED_SKILLS, VECTORIZER
    )
    
    if final_score >= 70:
        status = "HIGHLY RECOMMENDED"
    elif final_score >= 50:
        status = "RECOMMENDED"
    elif final_score >= 30:
        status = "REVIEW"
    else:
        status = "REJECTED"
    
    missing_skills = list(set(REQUIRED_SKILLS) - set([s.lower() for s in found_skills]))
    
    return {
        'final_score': round(final_score, 2),
        'tfidf_score': round(cosine_score, 2),
        'skill_score': round(skill_score, 2),
        'found_skills': found_skills,
        'missing_skills': missing_skills,
        'status': status,
        'skills_match': f"{len(found_skills)}/{len(REQUIRED_SKILLS)}",
        'cv_preview': cv_text[:500] + '...' if len(cv_text) > 500 else cv_text
    }

# Test the module
if __name__ == "__main__":
    print("✅ Screening module loaded successfully!")
    print("Testing with sample data...")
    
    test_result = screen_cv(
        b"John Doe - Python Developer with 5 years experience in Django and Flask",
        "test.txt",
        "Python Developer with web framework experience"
    )
    
    print(f"Test score: {test_result['final_score']}%")