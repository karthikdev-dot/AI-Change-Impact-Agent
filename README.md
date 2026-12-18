# AI Change Impact Testing Agent

An AI-powered tool that analyzes GitHub Pull Requests, identifies changed Java methods, finds dependent files, generates test scenarios, and evaluates the impact of code changes.

The project uses Python, FastAPI, GitHub API, and Ollama to help developers understand which parts of an application may be affected by code changes.

## Problem Statement

When developers modify existing code, they need to identify affected functionalities and decide which tests should be performed.

Manually analyzing changed files and their dependencies can take time.

This project helps automate the initial change-impact analysis process using AI.

## Key Features

- **GitHub Integration:** Fetch repository details, pull requests, and changed files using the GitHub API.
- **Code Analysis:** Identify changed Java methods from pull request changes.
- **Dependency Analysis:** Find potentially related Java files and methods.
- **AI Test Case Generation:** Generate test scenarios based on changed methods and dependencies.
- **Impact Analysis:** Assign High, Medium, or Low impact levels to generated test scenarios.
- **Maven Test Execution:** Execute existing Java JUnit tests.
- **Risk Report:** Generate a final report containing code impact levels and test execution results.
- **Swagger UI:** Test and explore REST APIs through interactive API documentation.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main development language |
| FastAPI | Backend REST API framework |
| Swagger UI | API documentation and testing |
| GitHub REST API | Pull request and source code retrieval |
| Ollama | Local AI model execution |
| Qwen 2.5 (3B) | AI test scenario generation and impact analysis |
| Java | Target application language |
| Maven | Java test execution |
| JUnit | Java unit testing |

## Project Architecture

```text
             User
              |
              v
          Swagger UI
              |
              v
            FastAPI
              |
              v
        GitHub Service
              |
              v
          GitHub API
              |
              v
        Code Analyzer
              |
              v
      Dependency Analyzer
              |
              v
       Ollama AI Model
              |
        +-----+-----+
        |           |
        v           v
    Test Case    Impact
   Generation   Analysis
        |           |
        +-----+-----+
              |
              v
        Maven Test Runner
              |
              v
        Final Risk Report
```

## Project Structure

```text
AI_Change_Impact_Agent/
│
├── App/
│   ├── Routes/
│   │   ├── __init__.py
│   │   └── github_routes.py
│   │
│   ├── Services/
│   │   ├── __init__.py
│   │   ├── ai_service.py
│   │   ├── code_analyzer.py
│   │   ├── dependency_analyzer.py
│   │   ├── github_service.py
│   │   ├── ollama_test.py
│   │   ├── test_case_generator.py
│   │   ├── test_impact_analyzer.py
│   │   └── test_runner.py
│   │
│   └── main.py
│
├── README.md
├── requirements.txt
├── test_generator.py
└── .gitignore
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Change-Impact-Agent.git
```

### 2. Navigate to the Project

```bash
cd AI-Change-Impact-Agent
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Install and Start Ollama

Download Ollama:

https://ollama.com/

Pull the model:

```bash
ollama pull qwen2.5:3b
```

Make sure Ollama is running locally.

### 6. Configure Environment Variables

Create a `.env` file in the project root:

```env
GITHUB_TOKEN=your_github_token
GITHUB_OWNER=your_github_username
GITHUB_REPO=your_repository_name

LOCAL_PROJECT_PATH=your_local_java_project_path
```

Replace the values with your actual configuration.

**Important:** Never upload your `.env` file or GitHub token to GitHub.

`LOCAL_PROJECT_PATH` should point to the local Java Maven project whose tests you want to execute.

### 7. Run the Application

```bash
uvicorn App.main:app --reload
```

## API Documentation

After starting the application, open:

**Swagger UI:**

http://127.0.0.1:8000/docs

### Available Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/github/repository` | Fetch repository information |
| GET | `/github/pulls` | Fetch pull requests |
| GET | `/github/pulls/{pull_number}/files` | Get changed files |
| GET | `/github/pulls/{pull_number}/analyze` | Analyze changed methods |
| GET | `/github/pulls/{pull_number}/dependencies` | Analyze dependencies |
| GET | `/github/pulls/{pull_number}/test-cases` | Generate AI test scenarios |
| GET | `/github/pulls/{pull_number}/test-analysis` | Perform complete change-impact analysis |

## Sample Output

Example final risk report:

```json
{
  "overall_risk": "Medium",
  "code_impact": {
    "high": 2,
    "medium": 3,
    "low": 0
  },
  "test_execution_summary": {
    "total_tests": 1,
    "passed": 1,
    "failed": 0,
    "errors": 0,
    "skipped": 0
  },
  "recommendation": "Review high-impact changes and generated test scenarios."
}
```

## Current Implementation and Limitations

- Java changed-method detection uses code analysis techniques.
- Dependency analysis identifies potentially related files using source-code matching.
- AI-generated test scenarios are currently suggestions and are not automatically converted into executable JUnit tests.
- Maven executes existing JUnit tests from the configured local Java project.
- The configured local project should match the pull request version being analyzed.
- Python project test execution is planned as a future enhancement.

## Future Enhancements

- Automatically convert AI-generated scenarios into executable JUnit tests.
- Execute generated tests and analyze their results.
- Support Python projects using pytest.
- Improve dependency analysis.
- Add a web-based dashboard for visualizing code impact and test results.

## Learning Outcomes

Through this project, I gained practical experience with:

- Building REST APIs using FastAPI.
- Integrating external APIs using Python.
- Working with GitHub Pull Requests.
- Analyzing Java source code.
- Integrating locally hosted AI models using Ollama.
- Generating test scenarios using AI.
- Executing Java tests using Maven.
- Building an end-to-end AI-powered backend application.

## Author

Developed as a portfolio project to explore AI-powered software testing and automated code change-impact analysis.
