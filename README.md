# ResumeIQ – Intelligent Resume Analysis & Career Matching Platform

ResumeIQ is a Python-based resume analysis application that helps job seekers evaluate their resumes against specific job descriptions. It provides ATS-style scoring, skill matching, keyword analysis, personalized improvement suggestions, and downloadable PDF reports.

# AI Resume Analyzer

🚀 **Live Application:** [Open AI Resume Analyzer](https://preethi-josline-resumeiq-app-wi1qub.streamlit.app/)

## Features

- **Resume Upload:** Upload resumes in PDF format.
- **Manual Text Input:** Enter resume content directly.
- **ATS Score:** Evaluate resumes using a weighted scoring approach.
- **Job Description Matching:** Compare resume content with job requirements.
- **Skill Analysis:** Identify matched skills and skills that need improvement.
- **Keyword Coverage:** Evaluate relevant keyword coverage.
- **Resume Improvement Insights:** Identify missing sections, weak phrases, and opportunities to improve achievements and action verbs.
- **PDF Reports:** Generate and download resume analysis reports.
- **Analysis History:** Save and review previous analyses.
- **Analysis Comparison:** Compare two saved analyses.
- **History Management:** Download previous reports and delete saved analyses.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | User interface |
| PyPDF | PDF text extraction |
| SQLite | Local analysis history storage |
| ReportLab | PDF report generation |

## Project Structure

```text
AI-Resume-Analyzer/
│
├── app.py
├── history.py
├── requirements.txt
├── .gitignore
├── README.md
│
├── resume_history.db
│
└── venv313/
```

**Note:** The database and virtual environment are local files and should not be uploaded to GitHub.

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the project folder

```bash
cd AI-Resume-Analyzer
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment on Windows

```cmd
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

## How to Use

1. Open the ResumeIQ application.
2. Upload your resume PDF or enter resume text manually.
3. Enter the target job title.
4. Paste the relevant job description.
5. Click the analysis button.
6. Review your ATS score, skill match, keyword coverage, and improvement suggestions.
7. Download your PDF report.
8. Visit Analysis History to review and compare previous analyses.

## Analysis History

ResumeIQ uses SQLite to store completed analysis results locally.

Users can:
- View previously completed analyses.
- Compare two analyses.
- Download previously generated reports.
- Delete saved analysis records.

The database is created automatically when the application runs.

## Scoring Approach

ResumeIQ uses a rule-based scoring approach with the following weighted components:

| Component | Weight |
|---|---:|
| Contact Information | 10 |
| Resume Sections | 15 |
| Content Length | 10 |
| Job Skill Alignment | 40 |
| Keyword Coverage | 25 |
| **Total** | **100** |

The score is an indicative evaluation and not a guarantee of selection by an employer's ATS.

## Future Enhancements

- Machine learning-based resume recommendations.
- Advanced semantic job matching.
- Support for additional resume file formats.
- Resume template recommendations.
- Online deployment and cloud-based history storage.

## Limitations

- Current analysis uses rule-based scoring and keyword matching.
- Results depend on the quality and content of the uploaded resume and job description.
- Analysis history is stored locally on the user's system.
- ATS scores are estimates and may differ from actual employer screening systems.

## Author

Developed as a Python and Streamlit project focused on resume analysis and job matching.

---

**ResumeIQ – Analyze. Improve. Get Career Ready.**
