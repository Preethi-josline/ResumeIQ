
import io
import re
import html
from datetime import datetime

import streamlit as st
from history import save_analysis, render_history_page
from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.units import mm




# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="ResumeIQ | Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# PROFESSIONAL UI
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #f5f7fb;
    color: #172033;
}

[data-testid="stSidebar"] {
    background: #101b35;
}

[data-testid="stSidebar"] * {
    color: #ffffff !important;
}

[data-testid="stSidebar"] .stButton button {
    background: #263b66;
    border: 1px solid #405580;
    color: white;
}

.main .block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.hero {
    background: linear-gradient(120deg, #14274b, #2457a6);
    padding: 30px 34px;
    border-radius: 18px;
    color: white;
    margin-bottom: 28px;
}

.hero h1 {
    color: white;
    font-size: 34px;
    font-weight: 800;
    margin: 0;
}

.hero p {
    color: #dbe7ff;
    font-size: 14px;
    margin-top: 9px;
    margin-bottom: 0;
}

.section-heading {
    font-size: 20px;
    font-weight: 750;
    color: #172b4d;
    margin: 22px 0 14px 0;
}

.info-card {
    background: white;
    border: 1px solid #e5eaf2;
    border-radius: 15px;
    padding: 20px;
    min-height: 125px;
    box-shadow: 0 3px 12px rgba(20, 39, 75, 0.04);
}

.metric-label {
    color: #64748b;
    font-size: 13px;
    font-weight: 600;
}

.metric-value {
    color: #14274b;
    font-size: 31px;
    font-weight: 800;
    margin-top: 9px;
}

.metric-subtitle {
    color: #718096;
    font-size: 12px;
    margin-top: 4px;
}

.result-card {
    background: white;
    border: 1px solid #e5eaf2;
    border-radius: 15px;
    padding: 22px;
    margin-bottom: 16px;
    box-shadow: 0 3px 12px rgba(20, 39, 75, 0.035);
}

.skill {
    display: inline-block;
    padding: 7px 12px;
    border-radius: 7px;
    margin: 5px 5px 5px 0;
    font-size: 12px;
    font-weight: 600;
}

.skill-match {
    background: #e8f7ef;
    color: #16834b;
    border: 1px solid #c7ecd6;
}

.skill-missing {
    background: #fff0ef;
    color: #c44740;
    border: 1px solid #f6d1ce;
}

.suggestion {
    background: #f5f8ff;
    border-left: 4px solid #3974d5;
    padding: 13px 16px;
    margin: 10px 0;
    border-radius: 7px;
    color: #334155;
    font-size: 13px;
}

.insight-card {
    background: white;
    border: 1px solid #e5eaf2;
    border-radius: 13px;
    padding: 18px;
    margin-bottom: 12px;
}

.insight-title {
    color: #173763;
    font-size: 15px;
    font-weight: 700;
    margin-bottom: 8px;
}

.insight-description {
    color: #64748b;
    font-size: 13px;
    line-height: 1.6;
}

.insight-good {
    color: #16834b;
    font-weight: 600;
}

.insight-warning {
    color: #c47a20;
    font-weight: 600;
}

div.stButton > button[kind="primary"] {
    background: #2457a6;
    border: none;
    border-radius: 9px;
    padding: 12px 20px;
    font-weight: 700;
}

div.stButton > button[kind="primary"]:hover {
    background: #173f83;
}

.stTextArea textarea, .stTextInput input {
    background: white;
    border: 1px solid #dce3ed;
    border-radius: 9px;
    color: #172033 !important;
}

[data-testid="stFileUploader"] {
    background: white;
    border: 1px dashed #9aabc5;
    border-radius: 12px;
    padding: 15px;
}

.footer {
    text-align: center;
    color: #94a3b8;
    font-size: 12px;
    padding: 25px 0 5px 0;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# SKILL DATABASE
# =====================================================

SKILL_ALIASES = {
    "Python": ["python"],
    "Java": ["java"],
    "C++": ["c++"],
    "JavaScript": ["javascript", "js"],
    "TypeScript": ["typescript"],
    "HTML": ["html"],
    "CSS": ["css"],
    "React": ["react", "react.js", "reactjs"],
    "Node.js": ["node.js", "nodejs"],
    "Express.js": ["express.js", "expressjs"],
    "Flask": ["flask"],
    "Django": ["django"],
    "Streamlit": ["streamlit"],
    "SQL": ["sql"],
    "MySQL": ["mysql"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MongoDB": ["mongodb"],
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning"],
    "Artificial Intelligence": ["artificial intelligence", "ai"],
    "NLP": ["natural language processing", "nlp"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Scikit-learn": ["scikit-learn", "sklearn"],
    "REST API": ["rest api", "restful api", "rest apis"],
    "Git": ["git"],
    "GitHub": ["github"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"],
    "Google Cloud": ["google cloud", "gcp"],
    "Power BI": ["power bi"],
    "Excel": ["excel", "ms excel"],
    "Data Structures": ["data structures", "dsa"],
    "OOP": ["object oriented programming", "oops", "oop"],
    "DBMS": ["dbms", "database management system"],
    "Operating Systems": ["operating systems", "operating system"],
    "Computer Networks": ["computer networks", "networking"],
    "Cybersecurity": ["cybersecurity", "cyber security"],
    "Linux": ["linux"],
    "Agile": ["agile"],
    "Communication": ["communication skills", "communication"],
    "Problem Solving": ["problem solving", "problem-solving"],
    "Teamwork": ["teamwork", "team work"],
    "Data Analysis": ["data analysis", "data analytics"],
    "Data Visualization": ["data visualization", "data visualisation"],
    "Generative AI": ["generative ai", "gen ai"],
    "LLM": ["large language model", "large language models", "llm", "llms"],
    "Prompt Engineering": ["prompt engineering"],
    "Vector Database": ["vector database", "vector databases"],
    "Bootstrap": ["bootstrap"],
    "Tailwind CSS": ["tailwind css", "tailwind"],
    "API Development": ["api development"],
    "Software Testing": ["software testing", "testing"]
}

STOP_WORDS = {
    "the", "and", "for", "with", "you", "your", "are", "our",
    "will", "this", "that", "from", "have", "has", "was",
    "were", "job", "role", "work", "working", "using", "use",
    "ability", "strong", "good", "excellent", "required",
    "requirements", "responsibilities", "candidate", "skills",
    "experience", "knowledge", "team", "should", "must",
    "into", "their", "they", "them", "who", "what", "when",
    "where", "which", "while", "such", "also", "can"
}


# =====================================================
# RESUME IMPROVEMENT DATABASE
# =====================================================

SECTION_TERMS = {
    "Education": ["education", "academic background"],
    "Experience": ["experience", "internship", "work history"],
    "Projects": ["projects", "personal projects"],
    "Skills": ["skills", "technical skills"],
    "Certifications": ["certifications", "certificates"]
}

WEAK_PHRASES = {
    "worked on": "Developed, implemented, or contributed to",
    "responsible for": "Managed, coordinated, or handled",
    "helped in": "Assisted with or contributed to",
    "good knowledge": "Proficient in or familiar with",
    "basic knowledge": "Foundational understanding of",
    "hard working": "Demonstrate this through a specific achievement",
    "team player": "Collaborated with a team to achieve",
    "task was to": "Implemented, designed, or completed",
    "involved in": "Contributed to or participated in",
    "did a project": "Developed or built a project",
    "familiar with": "Specify how you applied the technology"
}

ACTION_VERBS = [
    "developed", "designed", "implemented", "created",
    "built", "managed", "led", "optimized", "improved",
    "automated", "analyzed", "integrated", "deployed",
    "engineered", "delivered", "achieved", "reduced",
    "increased", "streamlined", "coordinated", "tested",
    "configured", "maintained", "resolved", "launched"
]


# =====================================================
# TEXT EXTRACTION
# =====================================================

def extract_pdf_text(uploaded_file):
    try:
        reader = PdfReader(uploaded_file)
        return "\n".join(
            page.extract_text() or "" for page in reader.pages
        ).strip()
    except Exception as error:
        st.error(f"Unable to read this PDF: {error}")
        return ""


def normalize_text(text):
    return re.sub(r"\s+", " ", text.lower())


def contains_term(text, term):
    pattern = (
        r"(?<![a-z0-9])" + re.escape(term.lower())
        + r"(?![a-z0-9])"
    )
    return re.search(pattern, text) is not None


# =====================================================
# SKILL ANALYSIS
# =====================================================

def extract_skills(text):
    normalized = normalize_text(text)
    found = []

    for skill, aliases in SKILL_ALIASES.items():
        for alias in aliases:
            if contains_term(normalized, alias):
                found.append(skill)
                break

    return sorted(set(found))


def calculate_keyword_coverage(resume, job_description):
    resume_words = set(
        re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]*", resume.lower())
    )
    job_words = set(
        re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]*", job_description.lower())
    )

    important_words = {
        word for word in job_words
        if len(word) > 2 and word not in STOP_WORDS
    }

    if not important_words:
        return 0

    matched = resume_words.intersection(important_words)
    return round(len(matched) / len(important_words) * 100)


# =====================================================
# NEW FEATURE 1: MISSING SECTION DETECTION
# =====================================================

def detect_missing_sections(resume):
    normalized = normalize_text(resume)
    present = []
    missing = []

    for section, terms in SECTION_TERMS.items():
        if any(term in normalized for term in terms):
            present.append(section)
        else:
            missing.append(section)

    return present, missing


# =====================================================
# NEW FEATURE 2: WEAK PHRASE DETECTION
# =====================================================

def detect_weak_phrases(resume):
    normalized = normalize_text(resume)
    found = []

    for phrase, replacement in WEAK_PHRASES.items():
        if phrase in normalized:
            found.append({
                "phrase": phrase,
                "replacement": replacement
            })

    return found


# =====================================================
# NEW FEATURE 3: ACHIEVEMENT ANALYSIS
# =====================================================

def analyze_achievements(resume):
    sentences = re.split(r"[.!?\n]+", resume)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 15]

    metric_pattern = re.compile(
        r"\b\d+(?:\.\d+)?\s*(?:%|percent|x|times|"
        r"users|projects|records|hours|days|months|years|"
        r"seconds|minutes|requests|students|clients)\b",
        re.IGNORECASE
    )

    quantified = [
        sentence for sentence in sentences
        if metric_pattern.search(sentence)
    ]

    return {
        "total_sentences": len(sentences),
        "quantified": quantified,
        "count": len(quantified)
    }


# =====================================================
# NEW FEATURE 4: ACTION VERB ANALYSIS
# =====================================================

def analyze_action_verbs(resume):
    words = re.findall(r"[a-zA-Z]+", resume.lower())
    found = sorted(set(words).intersection(ACTION_VERBS))

    return found


# =====================================================
# NEW FEATURE 5: PERSONALIZED SUGGESTIONS
# =====================================================

def generate_improvement_suggestions(
    missing_skills,
    missing_sections,
    weak_phrases,
    achievement_data,
    action_verbs,
    skill_match,
    keyword_coverage
):
    suggestions = []

    if missing_skills:
        suggestions.append(
            "Your resume does not currently mention these job-related "
            "skills: " + ", ".join(missing_skills[:10]) +
            ". Add them only if you genuinely have these skills."
        )

    if missing_sections:
        suggestions.append(
            "Consider adding these relevant resume sections if applicable: "
            + ", ".join(missing_sections) + "."
        )

    if weak_phrases:
        examples = [
            f"'{item['phrase']}' → {item['replacement']}"
            for item in weak_phrases[:4]
        ]
        suggestions.append(
            "Improve generic wording in your resume. Examples: "
            + "; ".join(examples) + "."
        )

    if achievement_data["count"] == 0:
        suggestions.append(
            "Your resume has few detectable measurable achievements. "
            "Where possible, include genuine numbers, percentages, "
            "project outcomes or performance improvements."
        )

    if len(action_verbs) < 3:
        suggestions.append(
            "Use clear action verbs such as Developed, Designed, "
            "Implemented, Automated and Analyzed to describe your work."
        )

    if skill_match < 50:
        suggestions.append(
            "Improve job alignment by highlighting relevant technologies "
            "in your project descriptions and experience."
        )

    if keyword_coverage < 30:
        suggestions.append(
            "Review the job description and naturally include relevant "
            "technical terminology wherever it accurately reflects "
            "your experience."
        )

    if not suggestions:
        suggestions.append(
            "Your resume has a good level of alignment. Continue improving "
            "it with specific project outcomes and measurable achievements."
        )

    return suggestions


# =====================================================
# COMPLETE RESUME ANALYSIS
# =====================================================

def analyze_resume(resume, job_description):
    resume_lower = normalize_text(resume)

    resume_skills = extract_skills(resume)
    job_skills = extract_skills(job_description)

    matched = sorted(set(resume_skills).intersection(job_skills))
    missing = sorted(set(job_skills) - set(resume_skills))

    if job_skills:
        skill_match = round(len(matched) / len(job_skills) * 100)
    else:
        skill_match = 0

    keyword_coverage = calculate_keyword_coverage(
        resume, job_description
    )

    word_count = len(resume.split())

    contact_score = 0

    if re.search(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        resume
    ):
        contact_score += 5

    if re.search(r"(?:\+?\d[\d\s().-]{8,}\d)", resume):
        contact_score += 5

    present_sections, missing_sections = detect_missing_sections(resume)
    weak_phrases = detect_weak_phrases(resume)
    achievement_data = analyze_achievements(resume)
    action_verbs = analyze_action_verbs(resume)

    section_score = round((len(present_sections) / 5) * 15)

    length_score = (
        10 if word_count >= 150
        else round((word_count / 150) * 10)
    )

    skill_score = round(skill_match * 0.40)
    keyword_score = round(keyword_coverage * 0.25)

    score = min(
        100,
        contact_score + section_score + length_score
        + skill_score + keyword_score
    )

    suggestions = generate_improvement_suggestions(
        missing,
        missing_sections,
        weak_phrases,
        achievement_data,
        action_verbs,
        skill_match,
        keyword_coverage
    )

    return {
        "score": score,
        "matched": matched,
        "missing": missing,
        "skill_match": skill_match,
        "keyword_coverage": keyword_coverage,
        "word_count": word_count,
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "suggestions": suggestions,
        "contact_score": contact_score,
        "section_score": section_score,
        "length_score": length_score,
        "skill_score": skill_score,
        "keyword_score": keyword_score,
        "present_sections": present_sections,
        "missing_sections": missing_sections,
        "weak_phrases": weak_phrases,
        "achievement_data": achievement_data,
        "action_verbs": action_verbs
    }


# =====================================================
# PDF REPORT
# =====================================================

def create_pdf_report(result, job_title):
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=23,
        textColor=colors.HexColor("#173763"),
        alignment=1,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SectionTitle",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#173763"),
        spaceBefore=14,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SmallBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#334155")
    ))

    story = []

    story.append(Paragraph("ResumeIQ", styles["ReportTitle"]))
    story.append(Paragraph("Resume Analysis Report", styles["Heading2"]))
    story.append(Spacer(1, 8))

    story.append(Paragraph(
        f"<b>Target role:</b> {html.escape(job_title or 'Not specified')}",
        styles["SmallBody"]
    ))

    story.append(Paragraph(
        f"<b>Generated:</b> {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
        styles["SmallBody"]
    ))

    story.append(Spacer(1, 15))

    score_data = [
        ["ATS Score", "Job Skill Match", "Keyword Coverage"],
        [
            f"{result['score']}/100",
            f"{result['skill_match']}%",
            f"{result['keyword_coverage']}%"
        ]
    ]

    score_table = Table(
        score_data,
        colWidths=[55 * mm, 55 * mm, 55 * mm]
    )

    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#173763")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#edf3fc")),
        ("TEXTCOLOR", (0, 1), (-1, 1), colors.HexColor("#173763")),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("FONTSIZE", (0, 1), (-1, 1), 16),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("GRID", (0, 0), (-1, -1), 0.5,
         colors.HexColor("#dce5f2"))
    ]))

    story.append(score_table)
    story.append(Spacer(1, 12))

    story.append(Paragraph("Score Breakdown", styles["SectionTitle"]))

    breakdown = [
        ["Category", "Score"],
        ["Contact information", f"{result['contact_score']}/10"],
        ["Resume sections", f"{result['section_score']}/15"],
        ["Resume content length", f"{result['length_score']}/10"],
        ["Job skill alignment", f"{result['skill_score']}/40"],
        ["Keyword coverage", f"{result['keyword_score']}/25"]
    ]

    breakdown_table = Table(
        breakdown,
        colWidths=[115 * mm, 50 * mm]
    )

    breakdown_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eaf0f9")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#173763")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4,
         colors.HexColor("#dce5f2")),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(breakdown_table)

    story.append(Paragraph("Matched Skills", styles["SectionTitle"]))
    story.append(Paragraph(
        html.escape(", ".join(result["matched"]) or "None identified"),
        styles["SmallBody"]
    ))

    story.append(Paragraph("Skills to Improve", styles["SectionTitle"]))
    story.append(Paragraph(
        html.escape(", ".join(result["missing"]) or "None identified"),
        styles["SmallBody"]
    ))

    story.append(Paragraph(
        "Resume Improvement Insights",
        styles["SectionTitle"]
    ))

    story.append(Paragraph(
        "<b>Sections found:</b> " +
        html.escape(", ".join(result["present_sections"]) or "None"),
        styles["SmallBody"]
    ))

    story.append(Paragraph(
        "<b>Potentially missing sections:</b> " +
        html.escape(", ".join(result["missing_sections"]) or "None"),
        styles["SmallBody"]
    ))

    story.append(Paragraph(
        "<b>Action verbs identified:</b> " +
        html.escape(", ".join(result["action_verbs"]) or "None"),
        styles["SmallBody"]
    ))

    story.append(Paragraph(
        "<b>Quantified achievement statements detected:</b> " +
        str(result["achievement_data"]["count"]),
        styles["SmallBody"]
    ))

    story.append(Paragraph(
        "Weak Phrases Detected",
        styles["SectionTitle"]
    ))

    if result["weak_phrases"]:
        for item in result["weak_phrases"]:
            story.append(Paragraph(
                f"<b>{html.escape(item['phrase'])}</b> → "
                f"{html.escape(item['replacement'])}",
                styles["SmallBody"]
            ))
    else:
        story.append(Paragraph(
            "No phrases from the weak-phrase detection list were found.",
            styles["SmallBody"]
        ))

    story.append(Paragraph(
        "Improvement Suggestions",
        styles["SectionTitle"]
    ))

    for suggestion in result["suggestions"]:
        story.append(Paragraph(
            "• " + html.escape(suggestion),
            styles["SmallBody"]
        ))
        story.append(Spacer(1, 5))

    story.append(Spacer(1, 15))
    story.append(HRFlowable(
        width="100%",
        thickness=0.6,
        color=colors.HexColor("#dce5f2")
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "Note: This report uses rule-based text and keyword analysis. "
        "It provides suggestions, not a guarantee of how an employer's "
        "ATS will evaluate a resume. Review suggestions before editing "
        "your resume and include only accurate information.",
        styles["SmallBody"]
    ))

    doc.build(story)
    buffer.seek(0)

    return buffer.getvalue()


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:
    st.markdown("## 📄 ResumeIQ")
    st.caption("Intelligent Resume Analysis")

    st.markdown("---")
    st.markdown("### Navigation")

    page = st.radio(
        "Choose a section",
        ["Resume Analyzer", "Analysis History", "About"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("### How it works")

    st.markdown("""
    1. Upload your resume.
    2. Paste the job description.
    3. Analyze your resume.
    4. Review your results.
    5. Download your report.
    """)

    st.markdown("---")
    st.caption("ResumeIQ | Career Analysis Platform")


# =====================================================
# ABOUT PAGE
# =====================================================

if page == "About":

    st.markdown("""
    <div class="hero">
        <h1>About ResumeIQ</h1>
        <p>Understand how your resume aligns with a target job description
        and identify opportunities for improvement.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Analysis features")

    st.write("- Resume PDF text extraction")
    st.write("- Job description comparison")
    st.write("- Matched and missing skill identification")
    st.write("- Indicative ATS score")
    st.write("- Resume section detection")
    st.write("- Weak phrase identification")
    st.write("- Achievement and action verb analysis")
    st.write("- Personalized improvement suggestions")
    st.write("- Downloadable PDF analysis report")
    st.write("- Local analysis history and score comparison")

    st.info(
        "ResumeIQ provides rule-based analysis. Its score is indicative "
        "and does not represent the exact score of any employer's ATS."
    )



# =====================================================
# STEP 5: ANALYSIS HISTORY PAGE
# =====================================================

elif page == "Analysis History":
    render_history_page(create_pdf_report)


# =====================================================
# MAIN ANALYZER
# =====================================================

else:

    st.markdown("""
    <div class="hero">
        <h1>ResumeIQ</h1>
        <p>Analyze your resume. Understand your job match.
        Improve your career opportunities.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Resume Analysis</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns([1, 1], gap="large")

    with left:
        st.markdown("#### 01 · Upload your resume")

        uploaded_file = st.file_uploader(
            "Upload resume in PDF format",
            type=["pdf"],
            help="Upload a text-based PDF resume."
        )

        if uploaded_file:
            extracted_text = extract_pdf_text(uploaded_file)
        else:
            extracted_text = ""

        st.caption("Or paste your resume content below.")

        resume_text = st.text_area(
            "Resume content",
            value=extracted_text,
            height=300,
            placeholder=(
                "Paste your resume content here...\n\n"
                "Include your education, experience, projects and skills."
            ),
            label_visibility="collapsed"
        )

    with right:
        st.markdown("#### 02 · Target job")

        job_title = st.text_input(
            "Job title",
            placeholder="e.g. Python Developer"
        )

        job_description = st.text_area(
            "Job description",
            height=300,
            placeholder=(
                "Paste the complete job description here...\n\n"
                "Include required skills, qualifications and responsibilities."
            ),
            label_visibility="collapsed"
        )

    st.markdown("")

    analyze_col, clear_col = st.columns([3, 1])

    with analyze_col:
        analyze_clicked = st.button(
            "Analyze Resume",
            type="primary",
            use_container_width=True
        )

    with clear_col:
        clear_clicked = st.button(
            "Clear Results",
            use_container_width=True
        )

    if clear_clicked:
        st.session_state.pop("resume_result", None)
        st.rerun()

    if analyze_clicked:

        if not resume_text.strip():
            st.error("Please upload a resume or paste your resume content.")

        elif not job_description.strip():
            st.error("Please enter the target job description.")

        else:
            with st.spinner("Analyzing your resume..."):

                result = analyze_resume(
                    resume_text,
                    job_description
                )

                st.session_state["resume_result"] = result
                st.session_state["resume_job_title"] = job_title
                saved_id = save_analysis(job_title, result)
                st.session_state["last_saved_analysis_id"] = saved_id

            st.success("Resume analysis completed and saved to your history.")

    # =================================================
    # DISPLAY RESULTS
    # =================================================

    if "resume_result" in st.session_state:

        result = st.session_state["resume_result"]

        st.markdown("---")

        st.markdown(
            '<div class="section-heading">Analysis Results</div>',
            unsafe_allow_html=True
        )

        st.caption(
            f"Target role: "
            f"{st.session_state.get('resume_job_title') or 'Not specified'}"
        )

        score_col, skill_col, keyword_col = st.columns(3)

        with score_col:
            st.markdown(f"""
            <div class="info-card">
                <div class="metric-label">ATS Compatibility Score</div>
                <div class="metric-value">
                    {result['score']}<span style="font-size:16px;color:#64748b">/100</span>
                </div>
                <div class="metric-subtitle">Indicative resume score</div>
            </div>
            """, unsafe_allow_html=True)

        with skill_col:
            st.markdown(f"""
            <div class="info-card">
                <div class="metric-label">Job Skill Match</div>
                <div class="metric-value">{result['skill_match']}%</div>
                <div class="metric-subtitle">Required skills found in resume</div>
            </div>
            """, unsafe_allow_html=True)

        with keyword_col:
            st.markdown(f"""
            <div class="info-card">
                <div class="metric-label">Keyword Coverage</div>
                <div class="metric-value">{result['keyword_coverage']}%</div>
                <div class="metric-subtitle">Relevant job-description keywords</div>
            </div>
            """, unsafe_allow_html=True)

        # ---------------------------------------------
        # JOB MATCH OVERVIEW
        # ---------------------------------------------

        st.markdown(
            '<div class="section-heading">Job Match Overview</div>',
            unsafe_allow_html=True
        )

        progress_col, details_col = st.columns([1.5, 1])

        with progress_col:
            st.markdown('<div class="result-card">', unsafe_allow_html=True)
            st.markdown("**Skill alignment**")
            st.progress(result["skill_match"] / 100)

            st.markdown(
                f"{len(result['matched'])} of "
                f"{len(result['job_skills'])} identified job skills matched."
            )
            st.markdown("</div>", unsafe_allow_html=True)

        with details_col:
            st.markdown('<div class="result-card">', unsafe_allow_html=True)
            st.markdown("**Resume overview**")
            st.markdown(f"Resume words: **{result['word_count']}**")
            st.markdown(
                f"Skills identified: **{len(result['resume_skills'])}**"
            )
            st.markdown(
                f"Skills required: **{len(result['job_skills'])}**"
            )
            st.markdown("</div>", unsafe_allow_html=True)

        # ---------------------------------------------
        # SKILLS ANALYSIS
        # ---------------------------------------------

        st.markdown(
            '<div class="section-heading">Skills Analysis</div>',
            unsafe_allow_html=True
        )

        matched_col, missing_col = st.columns(2, gap="large")

        with matched_col:
            st.markdown('<div class="result-card">', unsafe_allow_html=True)

            st.markdown(
                "#### <span style='color:#16834b'>✓ Matched Skills</span>",
                unsafe_allow_html=True
            )

            if result["matched"]:
                badges = "".join(
                    f"<span class='skill skill-match'>"
                    f"{html.escape(skill)}</span>"
                    for skill in result["matched"]
                )
                st.markdown(badges, unsafe_allow_html=True)
            else:
                st.caption("No matching skills identified.")

            st.markdown("</div>", unsafe_allow_html=True)

        with missing_col:
            st.markdown('<div class="result-card">', unsafe_allow_html=True)

            st.markdown(
                "#### <span style='color:#c44740'>+ Skills to Improve</span>",
                unsafe_allow_html=True
            )

            if result["missing"]:
                badges = "".join(
                    f"<span class='skill skill-missing'>"
                    f"{html.escape(skill)}</span>"
                    for skill in result["missing"]
                )
                st.markdown(badges, unsafe_allow_html=True)
            else:
                st.caption("No missing skills identified.")

            st.markdown("</div>", unsafe_allow_html=True)

        # ---------------------------------------------
        # NEW: RESUME IMPROVEMENT INSIGHTS
        # ---------------------------------------------

        st.markdown(
            '<div class="section-heading">Resume Improvement Insights</div>',
            unsafe_allow_html=True
        )

        section_col, achievement_col = st.columns(2, gap="large")

        with section_col:
            st.markdown('<div class="insight-card">', unsafe_allow_html=True)

            st.markdown(
                '<div class="insight-title">01 · Resume Sections</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                f"<span class='insight-good'>"
                f"✓ Found: {len(result['present_sections'])}/5"
                f"</span>",
                unsafe_allow_html=True
            )

            if result["present_sections"]:
                st.write(", ".join(result["present_sections"]))

            if result["missing_sections"]:
                st.markdown(
                    "<span class='insight-warning'>"
                    "Potentially missing sections</span>",
                    unsafe_allow_html=True
                )
                st.write(", ".join(result["missing_sections"]))
            else:
                st.caption("All tracked sections were detected.")

            st.markdown("</div>", unsafe_allow_html=True)

        with achievement_col:
            st.markdown('<div class="insight-card">', unsafe_allow_html=True)

            st.markdown(
                '<div class="insight-title">02 · Achievement Analysis</div>',
                unsafe_allow_html=True
            )

            achievement_count = result["achievement_data"]["count"]

            st.markdown(
                f"**{achievement_count}** quantified statements detected"
            )

            if achievement_count:
                for sentence in result["achievement_data"]["quantified"][:3]:
                    st.write("• " + sentence)
            else:
                st.caption(
                    "Add genuine numbers or measurable outcomes "
                    "to demonstrate your impact."
                )

            st.markdown("</div>", unsafe_allow_html=True)

        phrase_col, verb_col = st.columns(2, gap="large")

        with phrase_col:
            st.markdown('<div class="insight-card">', unsafe_allow_html=True)

            st.markdown(
                '<div class="insight-title">03 · Weak Phrase Detection</div>',
                unsafe_allow_html=True
            )

            if result["weak_phrases"]:
                for item in result["weak_phrases"]:
                    st.markdown(
                        f"**{item['phrase']}**"
                        f" → {item['replacement']}"
                    )
            else:
                st.markdown(
                    "<span class='insight-good'>"
                    "No tracked weak phrases detected."
                    "</span>",
                    unsafe_allow_html=True
                )

            st.markdown("</div>", unsafe_allow_html=True)

        with verb_col:
            st.markdown('<div class="insight-card">', unsafe_allow_html=True)

            st.markdown(
                '<div class="insight-title">04 · Action Verb Analysis</div>',
                unsafe_allow_html=True
            )

            if result["action_verbs"]:
                st.markdown(
                    "<span class='insight-good'>"
                    f"{len(result['action_verbs'])} action verbs detected"
                    "</span>",
                    unsafe_allow_html=True
                )
                st.write(", ".join(result["action_verbs"]))
            else:
                st.caption(
                    "Try action verbs such as Developed, Designed, "
                    "Implemented and Analyzed."
                )

            st.markdown("</div>", unsafe_allow_html=True)

        # ---------------------------------------------
        # PERSONALIZED SUGGESTIONS
        # ---------------------------------------------

        st.markdown(
            '<div class="section-heading">05 · Personalized Recommendations</div>',
            unsafe_allow_html=True
        )

        for index, suggestion in enumerate(
            result["suggestions"], start=1
        ):
            st.markdown(
                f"""
                <div class="suggestion">
                    <b>{index}.</b> {html.escape(suggestion)}
                </div>
                """,
                unsafe_allow_html=True
            )

        # ---------------------------------------------
        # PDF DOWNLOAD
        # ---------------------------------------------

        st.markdown("---")

        pdf_bytes = create_pdf_report(
            result,
            st.session_state.get("resume_job_title", "")
        )

        st.download_button(
            label="⬇ Download Resume Analysis PDF",
            data=pdf_bytes,
            file_name="ResumeIQ_Analysis_Report.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )

        st.markdown(
            '<div class="footer">'
            'ResumeIQ · Intelligent Resume Analysis'
            '</div>',
            unsafe_allow_html=True
        )
