
# 🥗 FoodGene

**An AI-powered nutrition and personalized meal-planning platform.**

FoodGene is a full-stack application that helps users explore personalized meal plans based on their dietary preferences, nutritional goals, allergies, and lifestyle requirements.

Built using React, TypeScript, FastAPI, and generative AI, FoodGene combines an interactive user experience with backend API services and intelligent meal-planning workflows.

---

## 🎯 Problem Statement

Planning balanced meals while considering individual dietary preferences, calorie requirements, allergies, and lifestyle goals can be time-consuming.

FoodGene aims to simplify this experience by bringing personalized nutrition planning, dietary profiling, and AI-assisted meal recommendations into a centralized platform.

---

## ✨ Key Features

### Personalized Nutrition

- User registration and login
- Personalized dietary profiles
- Interactive nutrition questionnaire
- Dietary preferences and allergy management
- Calorie and macronutrient targets

### AI-Powered Meal Planning

- Personalized seven-day meal plans
- OpenAI-powered meal generation
- Individual meal replacement
- Calorie and macronutrient breakdown
- Categorized grocery lists
- Sample meal plans for local exploration

### User Experience

- Interactive nutrition dashboard
- Responsive web interface
- Multi-step onboarding questionnaire
- Downloadable meal plans
- Email-based meal-plan sharing

### Additional Exploratory Workflows

- Food scanning
- Food and meal requests
- Crop-yield information
- Research summaries

---

## 🛠️ Technology Stack

### Frontend

<p>
<img src="https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB"/>
<img src="https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white"/>
<img src="https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white"/>
<img src="https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white"/>
</p>

### Backend

<p>
<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white"/>
<img src="https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge"/>
<img src="https://img.shields.io/badge/Uvicorn-203A43?style=for-the-badge"/>
</p>

### Database & Authentication

<p>
<img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white"/>
<img src="https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge"/>
<img src="https://img.shields.io/badge/JWT-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white"/>
<img src="https://img.shields.io/badge/Argon2-203A43?style=for-the-badge"/>
</p>

### AI & Integrations

<p>
<img src="https://img.shields.io/badge/OpenAI-412991?style=for-the-badge&logo=openai&logoColor=white"/>
<img src="https://img.shields.io/badge/REST_APIs-0A66C2?style=for-the-badge"/>
<img src="https://img.shields.io/badge/SMTP-EA4335?style=for-the-badge"/>
<img src="https://img.shields.io/badge/SendGrid-1A82E2?style=for-the-badge"/>
</p>

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User] --> B[React + TypeScript Frontend]
    B -->|HTTP / REST APIs| C[FastAPI Backend]

    C --> D[Authentication Workflows]
    C --> E[Profile and Questionnaire]
    C --> F[Meal Planning]
    C --> G[Email Services]

    F --> H[OpenAI Integration]
    F --> I[Sample Meal Plans]

    C --> J[Application State]
    C --> K[SQLAlchemy / SQLite Layer]

    G --> L[SMTP / SendGrid]
```

The application follows a client-server architecture with a React frontend and a Python-based REST API backend.

- **Frontend:** User interactions, onboarding, dashboards, and meal-plan visualization.
- **Backend:** API routing, request validation, authentication workflows, and application logic.
- **AI integration:** Personalized meal generation and meal replacement.
- **Application state:** In-memory storage for current user profiles and meal plans.
- **Database layer:** SQLite initialization and SQLAlchemy models.
- **External integrations:** Optional AI and email services.

---

## 🔄 Application Workflow

```mermaid
flowchart LR
    A[Registration] --> B[Dietary Questionnaire]
    B --> C[Nutrition Profile]
    C --> D[Calorie and Macro Targets]
    D --> E[Meal Generation]
    E --> F[Personalized Meal Plan]
    F --> G[Meal Customization]
    G --> H[Download or Share]
```

---

## 📁 Project Structure

```text
foodgene/
│
├── backend/
│   ├── api/                 # API modules
│   ├── core/                # Authentication and core logic
│   ├── services/            # Application services
│   ├── tests/               # Backend tests
│   ├── app.py               # FastAPI application
│   ├── db.py                # Database configuration
│   ├── schemas.py           # Request and response schemas
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/      # Reusable UI components
│   │   ├── pages/           # Application pages
│   │   ├── context/         # React context
│   │   └── services/        # API integration
│   ├── tests/
│   └── package.json
│
├── ml/                      # Experimental ML modules
├── examples/                # Example data
├── scripts/                 # Utility scripts
├── tests/                   # Project tests
│
├── .env.example
├── run_backend.py
├── START.bat
├── START.ps1
├── setup.bat
├── setup.sh
└── README.md
```

---

## ⚙️ Getting Started

### Prerequisites

Ensure the following tools are installed:

- Python 3.11
- Node.js 20.19+ or 22.12+
- npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/FoodGene/foodgene.git
cd foodgene
```

### 2. Backend Setup

#### Windows

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt

Copy-Item .env.example .env
```

#### macOS / Linux

```bash
python3.11 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt

cp .env.example .env
```

### 3. Frontend Setup

```bash
cd frontend
npm ci
```

Create the frontend environment file.

**Windows:**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux:**

```bash
cp .env.example .env
```

Return to the project root:

```bash
cd ..
```

---

## 🔐 Environment Configuration

Configure the local environment using the provided `.env.example` templates.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | JWT signing configuration |
| `ENV` | Application environment |
| `DATABASE_URL` | Database connection configuration |
| `CORS_ORIGINS` | Allowed frontend origins |
| `OPENAI_API_KEY` | Optional AI meal generation |
| `EMAIL_PROVIDER` | Email service configuration |
| `VITE_API_URL` | Frontend API base URL |

Additional email integration settings are available in the environment template.

Generate a unique application secret using:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Keep environment-specific configuration and credentials in local environment files.

---

## 🚀 Running the Application

### Start the Backend

From the project root, with the virtual environment activated:

```bash
python run_backend.py
```

Alternatively:

```bash
python -m uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000
```

### Start the Frontend

Open a second terminal:

```bash
cd frontend
npm run dev
```

### Application URLs

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |
| Health Check | http://localhost:8000/health |

Windows users can also use `START.bat` or `START.ps1` to launch the application.

---

## 📡 API Overview

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application health check |
| POST | `/api/auth/signup` | User registration |
| POST | `/api/auth/login` | User login |
| POST | `/api/questionnaire/submit` | Submit dietary questionnaire |
| GET | `/api/user/profile` | Retrieve user profile |
| POST | `/api/generate-plan` | Generate a meal plan |
| POST | `/api/swap-meal` | Replace an individual meal |
| POST | `/api/email-plan` | Share a meal plan via email |
| GET | `/api/v1/features` | Retrieve application features |

Interactive API documentation is available through FastAPI Swagger UI at `/docs`.

---

## 🤖 AI Integration

FoodGene integrates generative AI into its meal-planning workflow.

The meal generation process considers:

- Dietary preferences
- Allergy information
- Daily calorie targets
- Protein, carbohydrate, and fat targets
- Individual nutrition requirements

The application processes these inputs to generate structured meal plans and grocery lists.

A sample meal-plan mode is available for exploring the application without configuring an external AI service.

---

## 💻 Engineering Highlights

- Full-stack application development
- REST API design and integration
- Pydantic-based request validation
- JWT-based authentication workflows
- Argon2 password hashing
- Modular application services
- React state management
- Environment-based configuration
- CORS configuration
- External AI service integration
- Email service integration
- Structured JSON data processing
- Interactive API documentation

---

## 🧪 Development Checks

Backend tests:

```bash
python -m pytest backend/tests
```

Frontend production build:

```bash
cd frontend
npm run build
```

---

## 🌱 Future Development

- Persistent user and meal-plan storage
- Authentication and authorization enhancements
- Expanded nutritional recommendation capabilities
- Food recognition and image-based analysis
- Agricultural prediction workflows
- Improved AI response validation
- Expanded automated test coverage
- Deployment and scalability improvements

---

## 📌 Project Scope

FoodGene is a full-stack academic prototype exploring the intersection of software engineering, artificial intelligence, and personalized nutrition.

The project focuses on building interactive user experiences, integrating backend services, and exploring AI-assisted food-planning workflows.

Nutrition-related outputs are informational and are not intended to replace professional medical or dietary advice.

---

<p align="center">
  <b>FoodGene — Bringing technology and intelligent nutrition planning together.</b>
</p>
