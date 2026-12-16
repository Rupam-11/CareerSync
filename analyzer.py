
import re

from PyPDF2 import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


SKILL_CATEGORIES = {
    "Programming Languages": [
        "python", "java", "c", "c++", "javascript"
    ],
    "AI and Machine Learning": [
        "machine learning", "deep learning",
        "artificial intelligence", "tensorflow",
        "pytorch", "scikit-learn", "nlp",
        "computer vision", "natural language processing"
    ],
    "Data Science": [
        "pandas", "numpy", "matplotlib",
        "data analysis", "data visualization",
        "statistics", "sql"
    ],
    "Web Development": [
        "html", "css", "react", "node.js",
        "flask", "django", "streamlit"
    ],
    "Tools and Platforms": [
        "git", "github", "docker", "aws",
        "azure", "linux", "mysql", "mongodb"
    ]
}


ALL_SKILLS = [
    skill
    for category in SKILL_CATEGORIES.values()
    for skill in category
]


def normalize_text(text):
    return re.sub(r"\s+", " ", text.lower()).strip()


def extract_pdf(file):
    reader = PdfReader(file)

    pages = []

    for page in reader.pages:
        pages.append(page.extract_text() or "")

    return "\n".join(pages)


def extract_skills(text):
    text = normalize_text(text)

    found = []

    for skill in ALL_SKILLS:
        pattern = (
            r"(?<!\w)"
            + re.escape(skill)
            + r"(?!\w)"
        )

        if re.search(pattern, text):
            found.append(skill)

    return found


def categorize_skills(skills):
    result = {}

    for category, category_skills in SKILL_CATEGORIES.items():
        matched = [
            skill for skill in skills
            if skill in category_skills
        ]

        if matched:
            result[category] = matched

    return result

LEARNING_RESOURCES = {
    "python": "Python Official Tutorial",
    "java": "Java Documentation",
    "c": "Learn C Programming",
    "c++": "Learn C++ Programming",
    "javascript": "JavaScript MDN Guide",
    "machine learning": "Google Machine Learning Crash Course",
    "deep learning": "DeepLearning.AI Courses",
    "artificial intelligence": "Elements of AI",
    "tensorflow": "TensorFlow Official Tutorials",
    "pytorch": "PyTorch Tutorials",
    "scikit-learn": "Scikit-learn User Guide",
    "nlp": "Hugging Face NLP Course",
    "computer vision": "OpenCV Tutorials",
    "pandas": "Pandas Documentation",
    "numpy": "NumPy Tutorials",
    "sql": "SQLBolt",
    "html": "MDN HTML Guide",
    "css": "MDN CSS Guide",
    "react": "React Official Documentation",
    "node.js": "Node.js Documentation",
    "git": "Git Official Documentation",
    "github": "GitHub Skills",
    "aws": "AWS Skill Builder",
    "docker": "Docker Getting Started Guide",
    "mysql": "MySQL Official Documentation"
}


def generate_recommendations(missing_skills):

    recommendations = {}

    for skill in missing_skills:

        category = "Other Skills"

        for category_name, category_skills in SKILL_CATEGORIES.items():

            if skill in category_skills:
                category = category_name
                break

        if category not in recommendations:
            recommendations[category] = []

        resource = LEARNING_RESOURCES.get(
            skill,
            "Search for beginner tutorials and practical projects"
        )

        recommendations[category].append({
            "skill": skill,
            "resource": resource
        })

    return recommendations



def calculate_similarity(resume, job_description):

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    vectors = vectorizer.fit_transform(
        [resume, job_description]
    )

    similarity = cosine_similarity(
        vectors[0:1],
        vectors[1:2]
    )[0][0]

    return round(similarity * 100, 2)


def analyze_resume(resume, job_description):

    resume_skills = extract_skills(resume)

    required_skills = extract_skills(
        job_description
    )

    matched_skills = [
        skill for skill in required_skills
        if skill in resume_skills
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill not in resume_skills
    ]

    similarity_score = calculate_similarity(
        resume,
        job_description
    )

    if required_skills:
        skill_coverage = round(
            len(matched_skills) /
            len(required_skills) * 100,
            2
        )
    else:
        skill_coverage = 0
        
    improvement_score = round(
        (skill_coverage * 0.6) +
        (similarity_score * 0.4),
        2
    )

    return {
    "similarity_score": similarity_score,
    "skill_coverage": skill_coverage,
    "improvement_score": improvement_score,
    "resume_skills": resume_skills,
    "required_skills": required_skills,
    "matched_skills": matched_skills,
    "missing_skills": missing_skills,
    "categorized_skills": categorize_skills(
        resume_skills
    ),
    "recommendations": generate_recommendations(
        missing_skills
    )
}
