# ResumeFit AI

### Intelligent Resume & Career Portfolio Optimizer

**One portfolio. Every opportunity. Perfectly tailored.**

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-Frontend-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-black)
![Tests](https://img.shields.io/badge/Tests-32%2F32_Passed-brightgreen)
![Benchmarks](https://img.shields.io/badge/Benchmarks-8%2F8_Passed-brightgreen)
![License](https://img.shields.io/badge/License-All_Rights_Reserved-lightgrey)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D4)

## Overview

ResumeFit AI is a local-first intelligent resume optimization and career portfolio management platform designed to help job seekers create relevant, professional, and evidence-grounded resumes tailored to specific job opportunities.

Instead of manually rewriting a resume for every application, users maintain a centralized career portfolio containing their projects, technical skills, certifications, badges, education, experience, and achievements.

The application analyzes job descriptions, identifies relevant qualifications, intelligently selects portfolio content, and generates customized resumes using natural language processing, semantic embeddings, hybrid recommendation algorithms, combinatorial optimization, and local large language models.

ResumeFit AI combines artificial intelligence, machine learning, full-stack engineering, document processing, and responsible AI principles within a unified career management workspace.

The application runs locally without mandatory paid APIs, cloud services, or subscription-based dependencies.

## Problem Statement

Job seekers frequently face challenges when adapting their resumes to different job descriptions, identifying relevant qualifications, managing multiple resume versions, and tracking applications.

Traditional resume builders often provide formatting tools but lack intelligent portfolio selection, semantic understanding of job requirements, evidence-grounded content generation, and integrated career management.

ResumeFit AI addresses these challenges by combining intelligent resume tailoring, portfolio management, resume analysis, and application tracking into a single platform.

## Key Features

### 1. Resume Studio

The primary workspace for creating personalized, job-specific resumes.

- Intelligent job description analysis.
- Automatic company and job role extraction.
- Required and preferred skill identification.
- Alternative requirement handling, such as TensorFlow or PyTorch.
- Education and graduation-year eligibility analysis.
- Missing skill and qualification gap identification.
- Intelligent project, certification, badge, and technical skill recommendations.
- Hybrid lexical and semantic matching.
- Automatic job-specific professional summaries.
- Local LLM-powered wording refinement.
- Natural-language customization controls.
- Evidence-grounded resume generation.
- Original and proposed AI wording comparison.
- AI validation and model usage indicators.
- Manual content editing and customization.
- Multiple professional resume templates.
- Adjustable typography, margins, and layout.
- Integrated PDF preview with navigation and zoom.
- One-page formatting optimization.
- PDF, DOCX, and TXT exports.
- Saved resume history and version comparison.
- Personalized cover letter generation.
- Technical, project-based, and HR interview preparation.

### 2. My Portfolio

A centralized career portfolio for maintaining reusable professional qualifications.

- Personal profile management.
- Project management.
- Technical skill management.
- Certification and badge management.
- Education and experience management.
- Achievement and professional link management.
- PDF, DOCX, and TXT resume imports.
- Import review and approval.
- Duplicate record handling.
- Protection of existing profile information.
- Completed, ongoing, and planned qualification management.
- Exclusion of planned projects and unearned credentials from resume recommendations.
- Local SQLite persistence.
- Complete data backup and restoration.

### 3. Resume Analyzer

A document analysis and comparison workspace for evaluating existing resumes.

- PDF, DOCX, and TXT document support.
- Multiple resume uploads.
- Duplicate upload identification.
- Non-resume document detection.
- Resume text extraction.
- Transparent ATS-related document checks.
- Job-specific skill coverage analysis.
- Missing keyword identification.
- Resume improvement suggestions.
- Comparative resume ranking.
- Original PDF viewing.
- Saved comparison history.
- Resume analysis with or without a job description.

### 4. Applications

An integrated job application tracking system.

- Company and job role management.
- Application status tracking.
- Application deadlines and follow-up dates.
- Location and work mode information.
- Association of saved resumes with applications.
- Application notes and details.
- Search and filtering.
- Application status counters.
- CSV export.
- Persistent local application history.

## User Interface

ResumeFit AI uses a minimal, responsive interface with a consistent deep navy and blue visual theme.

The application provides four primary workspaces:

| Workspace | Purpose |
|---|---|
| Resume Studio | Intelligent resume tailoring and generation |
| My Portfolio | Centralized professional qualification management |
| Resume Analyzer | Resume evaluation and comparison |
| Applications | Job application tracking |

The interface supports light and dark modes, contextual dialogs, integrated document previews, and streamlined navigation.

## Technology Stack

### Frontend

| Technology | Purpose |
|---|---|
| React | Interactive user interface |
| TypeScript | Type-safe frontend development |
| Vite | Development server and production build |
| Tailwind CSS | Responsive interface styling |
| Lucide Icons | Consistent application iconography |

### Backend

| Technology | Purpose |
|---|---|
| Python | Backend development and AI/ML processing |
| FastAPI | REST API development |
| Pydantic | Data validation and request handling |
| Uvicorn | ASGI application server |
| SQLite | Local persistent database |

### Artificial Intelligence and Machine Learning

| Technology | Purpose |
|---|---|
| scikit-learn | Machine learning and text processing |
| TF-IDF | Lexical text representation |
| Cosine Similarity | Text and qualification relevance measurement |
| Sentence Transformers | Semantic text embeddings |
| all-MiniLM-L6-v2 | Semantic similarity and contextual matching |
| PyTorch | Embedding model execution |
| Natural Language Processing | Job description and skill extraction |
| Hybrid Recommendation Systems | Portfolio qualification ranking |
| Combinatorial Optimization | Complementary project selection |

### Generative AI

| Technology | Purpose |
|---|---|
| Ollama | Local large language model execution |
| Qwen 2.5 3B | Resume wording refinement |
| Prompt Engineering | Contextual and controlled text generation |
| Structured JSON Processing | AI response parsing and validation |
| Evidence-Grounded Generation | Factual preservation and responsible AI |

### Document Processing

| Technology | Purpose |
|---|---|
| ReportLab | Professional PDF generation |
| PyMuPDF | PDF processing and integrated previews |
| pypdf | PDF text extraction support |
| python-docx | DOCX processing and generation |

### Software Engineering and Testing

| Technology | Purpose |
|---|---|
| Git | Source code management |
| GitHub | Repository hosting |
| GitHub Actions | Automated testing configuration |
| Pytest | Backend unit and integration testing |
| HTTPX | API testing |
| REST APIs | Frontend and backend communication |

## System Architecture

```text
                       USER
                         |
                         v
              REACT + TYPESCRIPT UI
                         |
        +----------------+----------------+
        |                |                |
   Resume Studio    My Portfolio     Resume Analyzer
        |                |                |
        +----------------+----------------+
                         |
                  Applications
                         |
                         v
                  VITE API PROXY
                         |
                         v
                   FASTAPI BACKEND
                         |
       +-----------------+------------------+
       |                 |                  |
       v                 v                  v
  SQLite Database   AI/ML Engine     Document Processor
       |                 |                  |
       |          +------+------+           |
       |          |             |           |
       |        TF-IDF       MiniLM         |
       |      Similarity    Embeddings      |
       |          |             |           |
       |          +------+------+           |
       |                 |                  |
       |        Hybrid Recommendation       |
       |                 |                  |
       |        Portfolio Optimization      |
       |                 |                  |
       |          Ollama + Qwen             |
       |                 |                  |
       +-----------------+------------------+
                         |
                         v
             PERSONALIZED RESUME OUTPUT
                  PDF / DOCX / TXT
```

The backend uses a modular architecture for database management, intelligent matching, resume generation, document processing, natural-language refinement, and local LLM integration.

All primary application operations execute locally.

## AI/ML Methodology

### 1. Job Description Processing

The application processes job descriptions to identify:

- Company and job role.
- Required technical skills.
- Preferred technical skills.
- Relevant qualifications.
- Education requirements.
- Graduation-year requirements.
- Experience requirements.
- Alternative skill requirements.
- Important technical terminology.

Boundary-aware keyword matching and selected aliases help reduce incorrect skill matches and support equivalent technical terminology.

### 2. TF-IDF and Cosine Similarity

Term Frequency–Inverse Document Frequency transforms job descriptions and portfolio content into numerical text representations.

Cosine similarity measures the relevance between those representations.

The lexical matching approach identifies shared terminology and provides a lightweight matching mechanism without requiring a language model.

### 3. Semantic Embeddings

ResumeFit AI integrates the all-MiniLM-L6-v2 Sentence Transformer model to generate 384-dimensional semantic embeddings.

Semantic matching helps identify contextual relationships between job descriptions and portfolio qualifications, even when their wording differs.

The embedding model runs locally and uses locally cached model files.

When semantic inference is unavailable, the application can continue using lexical matching and identifies the fallback mechanism.

### 4. Hybrid Recommendation Engine

The recommendation system combines lexical similarity, semantic similarity, and explicit qualification evidence.

When MiniLM is available, the similarity component combines:

| Component | Weight |
|---|---:|
| TF-IDF lexical similarity | 55% |
| MiniLM semantic similarity | 45% |

Portfolio item relevance combines:

| Component | Weight |
|---|---:|
| Text similarity | 40% |
| Weighted explicit evidence overlap | 60% |

Required, preferred, and unclassified requirements receive different weights.

| Requirement | Weight |
|---|---:|
| Required skills | 3 |
| Unclassified skills | 2 |
| Preferred skills | 1 |

This approach prioritizes essential qualifications while incorporating contextual relevance.

The resulting relevance and matching scores are explainable heuristics rather than independently calibrated hiring probabilities.

### 5. Combinatorial Project Optimization

Instead of independently selecting only the highest-scoring projects, the application evaluates combinations of relevant projects to identify complementary evidence.

The optimization objective combines:

| Component | Weight |
|---|---:|
| Weighted union of skill coverage | 70% |
| Average project relevance | 30% |

The system evaluates project combinations within a bounded candidate pool of up to 18 relevant eligible projects.

The optimization favors projects that collectively cover more job requirements while maintaining individual relevance.

This search is exact within the bounded candidate pool rather than over every possible portfolio record.

### 6. Certification and Skill Recommendations

Certifications and badges are ranked independently according to job relevance and available portfolio evidence.

Technical skills, education, experience, projects, and credentials are organized into the tailored resume.

Credential topic relevance contributes to recommendations but does not independently establish verified technical proficiency.

Planned projects and unearned credentials are excluded from eligible recommendations.

Users retain control over the final portfolio selection.

### 7. Local Generative AI

ResumeFit AI integrates Qwen 2.5 3B through Ollama for controlled resume wording refinement.

The model uses:

- Job description context.
- Existing resume content.
- Selected portfolio evidence.
- User-provided instructions.
- Factual preservation constraints.
- Structured response formats.

The AI wording system operates on eligible summary and project or experience descriptions.

Protected identity information, qualification names, and structural fields remain outside unrestricted model editing.

Generated content is presented for review before approval.

If Ollama is unavailable or returns an unsuitable response, the application uses explicitly identified conservative fallback rules or preserves the existing content.

### 8. ATS and Job Matching Analysis

ResumeFit AI evaluates resumes using transparent document and content heuristics, including:

- Readable extracted text.
- Contact information.
- Recognizable resume sections.
- Education and skill headings.
- Project and experience sections.
- Relevant job terminology.
- Keyword and skill coverage.
- Missing qualifications.
- Potential formatting or content issues.

ATS checks evaluate selected document characteristics, while job matching evaluates alignment with detected job requirements.

These scores are not commercial ATS results and do not guarantee recruiter selection or employment outcomes.

## Application Workflow

```text
Maintain Career Portfolio
           |
           v
Enter Job Description
           |
           v
Extract Job Requirements
           |
           v
Analyze Eligibility and Skill Gaps
           |
           v
Rank Relevant Portfolio Qualifications
           |
           v
Optimize Project and Credential Selection
           |
           v
Generate Job-Specific Resume
           |
           v
Review and Refine AI Wording
           |
           v
Preview and Export Resume
           |
           v
Save Resume and Track Application
```

## Project Structure

```text
ResumeFit-AI/
|
|-- .github/
|   `-- workflows/
|
|-- backend/
|   |-- resumefit/
|   |   |-- db.py
|   |   |-- editor.py
|   |   |-- importer.py
|   |   |-- intelligence.py
|   |   |-- llm.py
|   |   |-- matching.py
|   |   `-- resume.py
|   |-- document.py
|   |-- main.py
|   |-- migrate.py
|   |-- requirements.txt
|   `-- requirements-semantic.txt
|
|-- frontend/
|   |-- src/
|   |-- index.html
|   |-- package.json
|   |-- package-lock.json
|   |-- tsconfig.json
|   `-- vite.config.ts
|
|-- benchmarks/
|-- tests/
|-- .gitignore
|-- README.md
|-- LICENSE
|-- DELIVERY.md
|-- EVALUATION.md
|-- UPGRADE.md
`-- run.ps1
```

The local `data`, `.venv`, `node_modules`, generated build artifacts, personal documents, and database backups are intentionally excluded from the public repository.

## Installation and Setup

### Prerequisites

Install the following software:

- Python 3.11
- Node.js 22 LTS or a compatible supported release
- npm
- Git
- Visual Studio Code
- Ollama for local generative AI functionality

Required dependencies and models must be downloaded initially. Core functionality can subsequently operate locally.

The following instructions are intended for Windows PowerShell and authorized local evaluation.

### Step 1 — Obtain the Project

Obtain an authorized copy of the project source files and open the ResumeFit-AI directory in Visual Studio Code.

Open the integrated PowerShell terminal.

### Step 2 — Create a Python Virtual Environment

```powershell
py -3.11 -m venv .venv
```

If the Python launcher is unavailable:

```powershell
python -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents script execution:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

### Step 3 — Install Backend Dependencies

For complete semantic matching functionality:

```powershell
python -m pip install -r backend\requirements-semantic.txt
```

For lightweight lexical matching without semantic embeddings:

```powershell
python -m pip install -r backend\requirements.txt
```

Verify dependency compatibility:

```powershell
python -m pip check
```

### Step 4 — Prepare the Semantic Embedding Model

Download the Sentence Transformer model once:

```powershell
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
```

Verify local embedding generation:

```powershell
python -c "from sentence_transformers import SentenceTransformer; m=SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', local_files_only=True); print(m.encode(['Machine learning']).shape)"
```

Expected output:

```text
(1, 384)
```

### Step 5 — Prepare the Local Language Model

Install Ollama from:

https://ollama.com/download

Download Qwen 2.5 3B:

```powershell
ollama pull qwen2.5:3b
```

Verify model availability:

```powershell
ollama list
```

Test local text generation:

```powershell
ollama run qwen2.5:3b "Explain machine learning in one sentence."
```

Ollama must be running for local LLM functionality.

### Step 6 — Install Frontend Dependencies

From the main project directory:

```powershell
cd frontend
npm ci
npm run build
cd ..
```

## Running the Application

### Terminal 1 — Backend

From the project root:

```powershell
.\.venv\Scripts\Activate.ps1
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

### Terminal 2 — Frontend

From the project root:

```powershell
cd frontend
npm run dev
```

### Application URLs

| Service | URL |
|---|---|
| ResumeFit AI | http://127.0.0.1:5173 |
| Backend API | http://127.0.0.1:8000 |
| Interactive API documentation | http://127.0.0.1:8000/docs |

Alternatively, use the Windows startup script from the project root:

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

Keep the required local services running while using the application.

The application is designed for local single-user execution. Do not expose the development servers publicly, as the application does not include production authentication.

## Usage Guide

### First-Time Setup

1. Open My Portfolio.
2. Enter personal and professional information.
3. Import an existing PDF, DOCX, or TXT resume if available.
4. Review and correct imported records.
5. Add genuine projects, technical skills, education, experience, certifications, and badges.
6. Set the appropriate qualification status.

### Generate a Tailored Resume

1. Open Resume Studio.
2. Paste the target job description.
3. Select Analyze & Tailor Resume.
4. Review detected requirements and eligibility.
5. Review recommended portfolio qualifications.
6. Customize the selection if necessary.
7. Refine the resume using safe controls or AI wording.
8. Review and approve generated changes.
9. Select a resume template.
10. Preview and export the resume.
11. Save the resume or associate it with an application.

### Natural-Language Refinement Examples

**AI wording**

- Improve only my professional summary using concise technical language.
- Rewrite my project descriptions using stronger action verbs while preserving documented contributions.
- Tailor my professional summary to the target role without inventing qualifications or achievements.

**Apply safe controls**

- Keep two projects, exclude badges, and move projects before skills.
- Use a compact one-page layout.
- Shorten the professional summary.

The wording system is intentionally constrained. Unsupported or unsafe instructions may be rejected or result in unchanged content.

### Analyze Existing Resumes

1. Open Resume Analyzer.
2. Upload one or more supported resume documents.
3. Optionally provide a target job description.
4. Select Analyze & compare.
5. Review document checks, skill coverage, missing requirements, and improvement suggestions.
6. Save the comparison if required.

### Track Job Applications

1. Open Applications.
2. Create an application record.
3. Enter company, role, dates, status, and additional details.
4. Associate a saved resume where appropriate.
5. Update the application status throughout the recruitment process.
6. Export application records when needed.

## Testing and Evaluation

ResumeFit AI includes automated backend testing, synthetic matching benchmarks, and frontend production build validation.

### Verified Testing Results

| Test | Result |
|---|---|
| Backend automated tests | 32/32 passed |
| Synthetic matching benchmarks | 8/8 passed |
| Python dependency compatibility | Passed |
| TypeScript compilation | Passed |
| Frontend production build | Passed |
| npm security audit | Zero reported vulnerabilities at testing time |
| Local Qwen inference | Verified |
| Local MiniLM inference | Verified |
| Backend and frontend startup | Verified |
| Windows execution | Verified |
| Core application workflows | Manually tested |

### Matching Benchmark Results

| Evaluation Scenario | Result |
|---|---|
| AI versus software engineering role | Passed |
| Software engineering versus AI role | Passed |
| Alternative framework requirements | Passed |
| Required skills outweigh preferred skills | Passed |
| Negated skill detection | Passed |
| Exact keyword boundary matching | Passed |
| Equivalent acronym recognition | Passed |
| Education and technical skill distinction | Passed |

The synthetic benchmarks validate expected matching behavior under controlled conditions. They do not establish guaranteed real-world matching accuracy.

### Automated Backend Testing

From the project root:

```powershell
python -m pytest -q tests
```

Verified result:

```text
32 passed
```

The backend test suite covers:

- API functionality.
- Portfolio data management.
- Resume generation.
- Complementary project selection.
- Skill matching.
- Planned qualification exclusion.
- PDF and DOCX exports.
- Import protection.
- Duplicate handling.
- Opportunity extraction.
- Scoped AI rewriting.
- Fallback behavior.
- Safe content restructuring.
- Career preparation.
- Application management.
- Credential-topic evidence.

### Matching Benchmark Execution

```powershell
python benchmarks/run.py
```

Verified result:

```text
8/8 synthetic pairwise expectations met
```

### Frontend Validation

```powershell
cd frontend
npm run build
npm audit
```

GitHub Actions configuration is included for automated backend and frontend validation.

See [EVALUATION.md](EVALUATION.md) for additional benchmark details and evaluation scope.

## Responsible AI

ResumeFit AI incorporates responsible AI principles to reduce unsupported resume claims and maintain user control over generated content.

The application implements:

- Evidence-grounded qualification selection.
- Protection of personal identity information.
- Preservation of official credential and qualification names.
- Exclusion of planned projects and unearned credentials.
- Structured AI response parsing.
- Detection of potentially unsupported skills and numerical claims.
- Explicit AI model and fallback indicators.
- Original and proposed wording comparison.
- User approval before applying AI-generated wording.
- Conservative handling of uncertain eligibility requirements.

These safeguards are not a guarantee against all unsupported qualitative claims or model-generated inaccuracies.

Users should verify every generated statement before submitting a resume.

## Privacy and Security

ResumeFit AI follows a local-first architecture.

- Portfolio information is stored locally using SQLite.
- Resume processing occurs locally.
- Semantic embeddings are generated locally.
- Generative AI runs through the local Ollama service.
- No mandatory cloud storage is required.
- No mandatory paid API credentials are required.
- Private database files and exported personal documents are excluded from the public repository.
- Database backup and restoration are supported.
- Local services bind to the loopback interface by default.

Initial dependency installation and model downloads require internet access.

The application is intended for local single-user use and does not include production authentication, multi-user authorization, or enterprise security infrastructure.

Users are responsible for protecting their local files and backups.

## Database Migration and Upgrading

Existing installations can be upgraded while retaining compatible portfolio data, saved resumes, application records, and Python environments.

The migration utility uses SQLite backup operations and preserves the original source database.

For migration into a separate installation, stop the existing application, create a backup, and run:

```powershell
cd backend
..\.venv\Scripts\python.exe migrate.py 'C:\path\to\old\ResumeFit-AI\data\portfolio.db'
```

The migration utility refuses an existing destination database to avoid accidental overwrites.

Always verify the actual source database path before migration.

Never delete an existing database merely to perform an upgrade.

See [UPGRADE.md](UPGRADE.md) for detailed Windows upgrade instructions.

## Current Limitations

- Matching scores are heuristic estimates rather than independently calibrated recruitment scores.
- AI-generated wording quality depends on the local language model and available portfolio evidence.
- Complex job requirements may require manual interpretation.
- Automatic company and job role extraction may require user correction.
- Eligibility analysis does not guarantee employer eligibility.
- Structured AI validation cannot detect every unsupported qualitative claim.
- Local inference performance depends on available CPU, GPU, and memory resources.
- One-page formatting depends on resume content and selected layout settings.
- DOCX pagination may differ from PDF rendering.
- Scanned image-only PDFs require external OCR processing.
- The application is designed for local single-user execution.
- Synthetic matching benchmarks do not replace large-scale real-world evaluation.

## Troubleshooting

| Issue | Recommended Solution |
|---|---|
| Frontend fails to start | Verify Node.js, npm dependencies, and port 5173 |
| Backend connection error | Verify FastAPI is running on port 8000 |
| PDF preview unavailable | Check the backend logs or download the PDF directly |
| Ollama unavailable | Start Ollama and verify the installed model using `ollama list` |
| AI wording uses fallback | Check Ollama connectivity and retry with a focused instruction |
| Semantic matching unavailable | Verify Sentence Transformer dependencies and locally cached model files |
| Resume exceeds one page | Reduce selected content or adjust formatting settings |
| Resume import fails | Verify the file format and ensure the document contains extractable text |
| Existing records missing | Verify the SQLite database location and restore from a safe backup if necessary |
| PowerShell activation blocked | Use a process-scoped RemoteSigned execution policy |

## Documentation

| Document | Description |
|---|---|
| [README.md](README.md) | Project overview, architecture, setup, and usage |
| [EVALUATION.md](EVALUATION.md) | Matching benchmarks and evaluation methodology |
| [DELIVERY.md](DELIVERY.md) | Implementation details, verification results, and limitations |
| [UPGRADE.md](UPGRADE.md) | Safe database migration and upgrade instructions |
| [LICENSE](LICENSE) | Proprietary copyright and usage notice |

## Application Showcase

The following screenshots demonstrate ResumeFit AI using fictional candidate profiles, projects, credentials, experiences, and job opportunities. All demonstration records are synthetic and do not represent the author's actual qualifications.

### 1. Intelligent Resume Studio

Job-specific resume generation, hybrid semantic matching, skill coverage analysis, and live one-page resume preview.

![Resume Studio](docs/screenshots/resume-preview.png)

### 2. Career Portfolio Management

Centralized management of projects, certifications, badges, technical skills, education, experience, and achievements.

![Career Portfolio](docs/screenshots/my-portfolio.png)

### 3. Intelligent Recommendations

Evidence-based recommendations using semantic embeddings, TF-IDF, and relevance ranking to identify suitable portfolio records.

![AI Recommendations](docs/screenshots/ai-recommendations.png)

### 4. Requirements and Eligibility Analysis

Identification of required skills, preferred skills, missing competencies, and eligibility criteria requiring manual verification.

![Requirements and Eligibility](docs/screenshots/ai-requirements.png)

### 5. Responsible AI and Safety Validation

Local Qwen 2.5 integration through Ollama, with wording validation and human review before applying changes. This example demonstrates a model-generated edit rejected by the safety mechanism.

![AI Safety Review](docs/screenshots/ai-safety-review.png)

### 6. Resume Analyzer and ATS Checks

Resume analysis, job-description matching, missing skill detection, keyword similarity, and actionable improvement suggestions.

Scores are heuristic estimates, not actual employer ATS results or hiring probabilities.

![Resume Analyzer](docs/screenshots/resume-analyzer.png)

### 7. Job Application Tracking

Centralized application management with status tracking, deadlines, follow-ups, search, filtering, and CSV export.

![Application Tracking](docs/screenshots/applications.png)

### 8. Dark Mode Interface

An alternative dark theme for a comfortable and consistent workspace experience.

![Dark Mode](docs/screenshots/dark-mode.png)


## Author

**M.S. Fanai**

ResumeFit AI is an independent engineering portfolio project focused on intelligent resume optimization, semantic matching, personalized career recommendations, natural language processing, and responsible AI. The project integrates machine learning, local large language models, full-stack development, automated testing, performance optimization, and functional evaluation.

## License

Copyright © 2026 M.S. Fanai. All Rights Reserved.

This project is publicly available for professional evaluation, recruitment review, and portfolio demonstration.

Unauthorized reuse, redistribution, modification, or misrepresentation of protected original material is prohibited, except as permitted by applicable law and GitHub's Terms of Service.

Third-party libraries, frameworks, models, and dependencies remain subject to their respective licenses.

See the [LICENSE](LICENSE) file for details.

---

**ResumeFit AI — Intelligent Resume & Career Portfolio Optimizer**

*One portfolio. Every opportunity. Perfectly tailored.*