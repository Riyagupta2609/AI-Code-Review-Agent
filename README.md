# AI Code Review & Security Analysis Agent

An intelligent code review platform that analyzes Python and Java source code to identify potential security vulnerabilities and code quality issues. It uses a multi-agent architecture to analyze code, suggest corrections, generate review summaries, create downloadable PDF reports, and answer developer queries through a conversational security assistant.

## Overview

Code reviews are an important part of software development, but manually identifying security vulnerabilities and maintaining consistent code quality can be time-consuming. This project aims to simplify that process through specialized analysis agents and a conversational assistant.

The platform combines rule-based code analysis with Retrieval-Augmented Generation (RAG) to provide practical and context-aware security guidance. It also provides automated remediation suggestions, project-defined code health scoring, interactive visualizations, and downloadable security review reports.

## Key Features

### 1. Multi-Agent Code Analysis

- Supports Python and Java source code.
- Identifies potential code quality issues and security vulnerabilities.
- Uses separate analysis agents for different programming languages.
- Executes code analysis and security analysis in parallel through an orchestrator.
- Combines findings from specialized agents for a consolidated review.
- 
<img width="1833" height="973" alt="image" src="https://github.com/user-attachments/assets/f280f23f-1302-4415-abc7-5c227b1d9988" />
<img width="1267" height="1017" alt="image" src="https://github.com/user-attachments/assets/2169311a-6026-4e7b-bb1f-13361b2b16be" />

### 2. Security Vulnerability Detection

Identifies potential issues such as:

- SQL Injection
- Cross-Site Scripting (XSS)
- Hardcoded Secrets
- Insecure Authentication
- Cross-Site Request Forgery (CSRF)
- Broken Access Control

The security analysis agents inspect submitted code using rule-based checks and pattern matching to identify potentially unsafe coding practices.

<img width="1832" height="938" alt="image" src="https://github.com/user-attachments/assets/5fe565b5-2ad9-456c-b759-ec0816f227de" />

### 3. Automated Remediation

The Remediation Agent provides:

- Recommended fixes for detected issues.
- Corrected code examples.
- Explanations of vulnerabilities.
- Secure coding best practices.
- Suggestions to improve code quality.

<img width="1780" height="972" alt="image" src="https://github.com/user-attachments/assets/31e32e3f-ebc8-4d07-b9fc-2f214f412fa8" />

<img width="1752" height="758" alt="image" src="https://github.com/user-attachments/assets/6c7e5c2e-7a19-4d44-8d55-9d2d453b2014" />

### 4. Pull Request Summary

The PR Summary Agent generates a structured review containing:

- Executive overview.
- Severity-wise issue breakdown.
- Prioritized fixes.
- Review conclusion.
- Summary of code quality and security concerns.

<img width="1785" height="992" alt="image" src="https://github.com/user-attachments/assets/446856b9-a680-43f5-b71f-6500e2169d69" />

### 5. Conversational Security Assistant

An integrated chatbot helps developers understand code issues and security concepts.

It uses:

- Retrieval-Augmented Generation (RAG).
- OWASP security guidelines as its knowledge source.
- FAISS for similarity-based document retrieval.
- Sentence Transformers for text embeddings.
- Groq API for response generation.
- Conversation history for contextual follow-up questions.

The assistant helps explain vulnerabilities, review findings, understand remediation suggestions, and answer programming and cybersecurity-related questions. It also follows a domain restriction to avoid unrelated general-purpose queries.

<img width="1560" height="977" alt="image" src="https://github.com/user-attachments/assets/37577c47-0702-48ed-b82f-5e6472b678e8" />

### 6. Interactive Dashboard

The web interface provides:

- Source code input and file upload.
- Python and Java language selection.
- Code validation before analysis.
- Security findings with severity indicators.
- Project-defined code health score.
- Recommended fixes and corrected code examples.
- Conversational assistant with Markdown-formatted responses.
- Interactive charts for security and code quality insights.

The dashboard includes visual representations of security findings, severity distribution, issue categories, and overall code health. A 3D security visualization provides an interactive view of findings and supports rotation and exploration.

<img width="1721" height="1036" alt="image" src="https://github.com/user-attachments/assets/e97de90d-ac97-42aa-8e38-993f4931196f" />
<img width="1720" height="852" alt="image" src="https://github.com/user-attachments/assets/07cf18ad-ab65-4e3f-b657-7bfbf1d3e4a0" />

### 7. PDF Security Review Reports

The application includes a PDF report generation feature that allows developers to download a structured report of their code analysis.

The generated report includes:

- Executive summary of the code review.
- Overall code health score and status.
- Severity-wise breakdown of findings.
- Detailed descriptions of detected issues.
- Relevant code context and line information.
- Potential impact of identified vulnerabilities.
- Recommended remediation steps.
- Prioritized improvement recommendations.

The PDF report provides a consolidated record of the analysis and can be used for reviewing findings, documenting results, and presenting the project's security assessment.

<img width="1707" height="320" alt="image" src="https://github.com/user-attachments/assets/84912fed-da4e-4876-bf94-e89288970d1f" />
<img width="973" height="937" alt="image" src="https://github.com/user-attachments/assets/30857557-be61-461d-838e-d725c68cdfec" />


### 8. Testing and Evaluation

Milestone 4 also introduced sample-based evaluation and testing to assess the application's analysis and reporting functionality.

The evaluation covers:

- Vulnerable Python code samples.
- Vulnerable Java code samples.
- Clean Python code samples.
- Detection of expected security and code quality issues.
- Handling of code samples without detected findings.
- PDF generation with findings and without findings.
- Report endpoint response and finding deduplication.
- RAG retrieval evaluation for security-related queries.

The sample evaluation helps assess the consistency of the analysis agents and the reliability of the report-generation workflow.

## System Architecture

The application follows a modular architecture in which specialized agents handle different responsibilities.

```text
                  Developer
                      |
                      v
                Web Dashboard
                      |
                      v
                FastAPI Backend
                      |
                      v
             Code Review Orchestrator
                      |
          +-----------+-----------+
          |                       |
          v                       v
   Code Analysis Agent     Security Agent
          |                       |
          +-----------+-----------+
                      |
                      v
                 All Findings
                      |
          +-----------+-----------+
          |                       |
          v                       v
   Remediation Agent      PR Summary Agent
          |                       |
          +-----------+-----------+
                      |
                      v
                Review Dashboard
                      |
          +-----------+-----------+
          |                       |
          v                       v
    Interactive Charts       PDF Report
                              Generation


       Conversational Security Assistant
                      |
                      v
                  User Query
                      |
                      v
             Sentence Transformer
                      |
                      v
                 FAISS Index
                      |
                      v
             Retrieved OWASP Context
                      |
                      v
                  Groq API
                      |
                      v
              Assistant Response
```

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Languages | Python, Java, JavaScript |
| Backend | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Code Analysis | Python AST, Rule-Based Analysis, Pattern Matching |
| Machine Learning | Sentence Transformers |
| Vector Search | FAISS |
| Generative AI | Groq API |
| Knowledge Base | OWASP Security Guidelines |
| Visualization | Chart.js, Plotly |
| PDF Generation | ReportLab |
| API Validation | Pydantic |
| Testing | Pytest |
| Version Control | Git, GitHub |

## Project Structure

```text
AI-Code-Review-Agent/
│
├── agents/
│   ├── code_analysis_agent.py
│   ├── security_vulnerability_agent.py
│   ├── java_code_analysis_agent.py
│   ├── java_security_agent.py
│   ├── remediation_agent.py
│   ├── pr_summary_agent.py
│   └── orchestrator.py
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   └── report_routes.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── rag/
│   ├── documents/
│   │   └── owasp_security_guidelines.txt
│   ├── rag_pipeline.py
│   └── chat_assistant.py
│
├── tests/
│   ├── test_milestone4.py
│   ├── evaluate_rag_retrieval.py
│   ├── evaluate_review_samples.py
│   └── milestone4_sample_results.json
│
├── documentations/
│   ├── Agile_Template_v0.1.xls
│   ├── Defect_Tracker Template_v0.1.xlsx
│   ├── Unit_Test_Plan_v0.1.xlsx
│   ├── Final_Demo_Script.md
│   ├── Milestone_4_Implementation_Report.md
│   ├── Milestone_4_Sample_Evaluation.md
│   └── code_review_report_2026-12-17.pdf
│
├── reports/
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

*Note: The structure illustrates the main project modules and documentation. Refer to the repository for the latest filenames and additional resources.*

## Installation and Setup

### Prerequisites

- Python 3.10 or later.
- Git.
- A Groq API key.

### 1. Clone the repository

```bash
git clone https://github.com/Riyagupta2609/AI-Code-Review-Agent.git

cd AI-Code-Review-Agent
```

### 2. Create a virtual environment

**Windows:**

```powershell
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS:**

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root directory:

```env
GROQ_API_KEY=your_groq_api_key
```

Get an API key from [Groq Console](https://console.groq.com/).

Never commit your `.env` file or expose your API key publicly.

### 5. Run the application

From the project root directory:

```bash
uvicorn backend.main:app --reload
```

### 6. Open the application

Visit:

```text
http://127.0.0.1:8000
```

The interactive dashboard will be available in your browser.

## How It Works

1. **Code Submission:** The developer pastes source code or uploads a Python or Java file.
2. **Validation:** The backend checks the submitted source before analysis.
3. **Code Analysis:** The orchestrator invokes the appropriate language-specific analysis agents.
4. **Security Review:** Security agents inspect the code for potential vulnerabilities.
5. **Remediation:** The Remediation Agent generates suggested corrections and secure coding recommendations.
6. **PR Summary:** The PR Summary Agent organizes findings by severity and prioritizes fixes.
7. **Dashboard Visualization:** The frontend displays findings, severity distributions, code health information, and interactive charts.
8. **PDF Report Generation:** The report functionality generates a downloadable document containing the review summary, findings, and remediation recommendations.
9. **Conversational Assistance:** Developers can ask questions and receive answers supported by retrieved security knowledge.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Serves the dashboard |
| POST | `/validate` | Validates submitted source code |
| POST | `/analyze` | Performs code review and security analysis |
| POST | `/chat` | Handles conversational assistant queries |
| GET | `/health` | Checks application status |
| — | `/report` | PDF security report generation and download |

*Refer to the backend implementation for the exact request method and parameters of the report endpoint.*


## Important Notes and Limitations

- The current analysis agents use rule-based checks, AST analysis, and pattern matching. They are not a replacement for a full static analysis or penetration testing suite.
- Java validation currently performs basic structural checks rather than full compiler validation.
- Findings may include false positives or miss vulnerabilities that require deeper program analysis.
- The health score is a project-defined heuristic based on finding severity, not an industry-standard security rating.
- Suggested corrected code may require adaptation to the application's framework, database driver, or surrounding implementation.
- The conversational assistant uses retrieved OWASP knowledge to support its answers. Its responses should still be reviewed before applying security changes.
- PDF reports reflect the results produced by the current analysis system and should not be treated as a certification of security.

## Future Enhancements

- Integration with additional static analysis tools.
- More advanced vulnerability detection using semantic code analysis.
- Support for additional programming languages.
- Automated unit test generation for suggested fixes.
- GitHub pull request integration.
- More comprehensive security testing and validation.
- Expanded security knowledge base and retrieval evaluation.
- Improved reporting and export options.

## Author

**Riya Gupta**

B.Tech – Artificial Intelligence and Data Science

GitHub: [@Riyagupta2609](https://github.com/Riyagupta2609)

---

*Built as an AI-powered developer tool exploring multi-agent systems, secure coding practices, automated code remediation, and Retrieval-Augmented Generation.*
