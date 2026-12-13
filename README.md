# AI Code Review & Security Analysis Agent

An intelligent code review platform that analyzes Python and Java source code to identify potential security vulnerabilities and code quality issues. It uses a multi-agent architecture to analyze code, suggest corrections, generate review summaries, and answer developer queries through a conversational security assistant.

## Overview

Code reviews are an important part of software development, but manually identifying security vulnerabilities and maintaining consistent code quality can be time-consuming.

This project aims to simplify that process through specialized analysis agents and a conversational assistant. Developers can submit Python or Java code, validate it, analyze potential issues, review suggested corrections, and interact with an assistant to understand security-related concepts.

The platform combines rule-based code analysis with Retrieval-Augmented Generation (RAG) to provide practical and context-aware security guidance.

## Key Features

### 1. Multi-Agent Code Analysis
- Supports Python and Java source code.
- Identifies potential code quality issues and security vulnerabilities.
- Uses separate analysis agents for different programming languages.
- Executes code analysis and security analysis in parallel.

<img width="1242" height="1020" alt="image" src="https://github.com/user-attachments/assets/4e30a7e9-8449-422c-b4cf-2320bb7320db" />

### 2. Security Vulnerability Detection
Identifies potential issues such as:
- SQL Injection
- Cross-Site Scripting (XSS)
- Hardcoded Secrets
- Insecure Authentication
- Cross-Site Request Forgery (CSRF)
- Broken Access Control

<img width="1832" height="938" alt="image" src="https://github.com/user-attachments/assets/5fe565b5-2ad9-456c-b759-ec0816f227de" />

### 3. Automated Remediation
The Remediation Agent provides:
- Recommended fixes for detected issues.
- Corrected code examples.
- Explanations of vulnerabilities.
- Secure coding best practices.

<img width="1780" height="972" alt="image" src="https://github.com/user-attachments/assets/31e32e3f-ebc8-4d07-b9fc-2f214f412fa8" />
<img width="1752" height="758" alt="image" src="https://github.com/user-attachments/assets/6c7e5c2e-7a19-4d44-8d55-9d2d453b2014" />

### 4. Pull Request Summary
The PR Summary Agent generates a structured review containing:
- Executive overview.
- Severity-wise issue breakdown.
- Prioritized fixes.
- Review conclusion.

<img width="1785" height="992" alt="image" src="https://github.com/user-attachments/assets/446856b9-a680-43f5-b71f-6500e2169d69" />

### 5. Conversational Security Assistant
An integrated chatbot helps developers understand code and security concepts.

It uses:
- Retrieval-Augmented Generation (RAG).
- OWASP security guidelines as its knowledge source.
- FAISS for similarity-based document retrieval.
- Sentence Transformers for text embeddings.
- Groq API for response generation.

<img width="1732" height="975" alt="image" src="https://github.com/user-attachments/assets/2ccced03-4824-477e-bd0b-c72893d1352a" />

### 6. Interactive Dashboard
The web interface provides:
- Source code input and file upload.
- Python and Java language selection.
- Code validation before analysis.
- Security findings with severity indicators.
- Project-defined code health score.
- Recommended fixes and corrected code examples.
- Conversational assistant with Markdown-formatted responses.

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
          +----------+----------+
          |                     |
          v                     v
    Code Analysis Agent   Security Agent
          |                     |
          +----------+----------+
                     |
                     v
               All Findings
                     |
          +----------+----------+
          |                     |
          v                     v
   Remediation Agent     PR Summary Agent
          |                     |
          +----------+----------+
                     |
                     v
              Review Dashboard


       Conversational Assistant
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
| API Validation | Pydantic |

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
│   └── main.py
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
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

*Note: The structure above illustrates the main project modules. Refer to the repository for the actual filenames.*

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
7. **Conversational Assistance:** Developers can ask questions and receive answers supported by retrieved security knowledge.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Serves the dashboard |
| POST | `/validate` | Validates submitted source code |
| POST | `/analyze` | Performs code review and security analysis |
| POST | `/chat` | Handles conversational assistant queries |
| GET | `/health` | Checks application status |

## Important Notes and Limitations

- The current analysis agents use rule-based checks, AST analysis, and pattern matching. They are not a replacement for a full static analysis or penetration testing suite.
- Java validation currently performs basic structural checks rather than full compiler validation.
- Findings may include false positives or miss vulnerabilities that require deeper program analysis.
- The health score is a project-defined heuristic based on finding severity, not an industry-standard security rating.
- Suggested corrected code may require adaptation to the application's framework, database driver, or surrounding implementation.
- The conversational assistant uses retrieved OWASP knowledge to support its answers. Its responses should still be reviewed before applying security changes.

## Future Enhancements

- Integration with additional static analysis tools.
- More advanced vulnerability detection using semantic code analysis.
- Support for additional programming languages.
- Automated unit test generation for suggested fixes.
- GitHub pull request integration.
- More comprehensive security testing and validation.

## Author

**Riya Gupta**

B.Tech – Artificial Intelligence and Data Science

GitHub: [@Riyagupta2609](https://github.com/Riyagupta2609)

---

*Built as an AI-powered developer tool exploring multi-agent systems, secure coding practices, and Retrieval-Augmented Generation.*
