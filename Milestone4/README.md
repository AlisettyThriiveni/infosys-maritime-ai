# 🚢 FreightQuote AI – Agentic AI for Maritime Freight Pricing and Route Optimization

**An intelligent maritime logistics platform powered by Agentic AI, Machine Learning, and Predictive Analytics.**

---

## 📌 1. Project Overview

FreightQuote AI is an Agentic AI-powered maritime logistics platform designed to improve freight pricing, shipping route optimization, vessel monitoring, and shipment management.

The platform integrates multiple intelligent AI agents, machine learning models, predictive analytics, and data processing to support smarter maritime logistics decisions.

It provides an integrated solution for:

- Freight rate prediction
- Shipping route optimization
- Vessel tracking and shipment monitoring
- Weather monitoring and risk assessment
- Customs compliance
- AI-powered logistics assistance
- Digital twin simulation
- Automated alerts
- Reports and analytics

The platform also features an intelligent AI Copilot that answers freight-related questions and improves its knowledge base through continuous question feeding and model tuning.

## 🎯 2. Key Features

| Feature | Description |
|---|---|
| 🚢 Intelligent Freight Pricing | Predicts freight costs and analyzes pricing trends. |
| 🗺️ Route Optimization | Identifies efficient shipping routes and alternative routes. |
| 📍 Vessel Tracking | Monitors vessel movements and shipment progress. |
| 🌦️ Weather Monitoring | Analyzes weather conditions and shipping risks. |
| 📑 Customs Compliance | Supports shipping documentation and customs requirements. |
| 🤖 Agentic AI Copilot | Answers logistics-related queries and assists users. |
| 🌐 Digital Twin Simulation | Performs scenario-based analysis and operational risk evaluation. |
| 🔔 Automated Alerts | Generates notifications for important operational events. |
| 📊 Reports and Analytics | Generates reports and analyzes logistics performance. |

## 🤖 3. Agentic AI Architecture

FreightQuote AI uses specialized AI agents to handle different maritime logistics operations.

| Agent | Responsibility |
|---|---|
| Route Agent | Shipping route optimization |
| Weather Agent | Weather monitoring and risk assessment |
| Pricing Agent | Freight price prediction |
| Customs Agent | Customs documentation and compliance |
| Margin Agent | Profit margin analysis |
| Document Agent | Document and PDF report generation |
| Alert Agent | Notifications and automated alerts |

These agents work together to support intelligent decision-making and automate maritime logistics workflows.

## 🛠️ 4. Technologies Used

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | FastAPI, Uvicorn |
| Machine Learning | Scikit-learn |
| AI Models | Qwen2.5, NLLB-200 |
| AI Framework | LangGraph |
| Data Processing | Pandas, NumPy, SciPy |
| Database | SQLite |
| Visualization | Matplotlib, ECharts, Leaflet |
| Deployment | Docker, Google Colab |
| Other Libraries | Transformers, Sentence Transformers, ReportLab |

## 🐳 5. Docker Deployment

The application is containerized using Docker to provide a consistent deployment environment.

### Prerequisites

- Python 3.10+
- Docker Desktop or Docker Engine
- Docker Compose
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/AlisettyThriiveni/infosys-maritime-ai.git

cd infosys-maritime-ai
```
### Step 2: Create the app folder from the notebook

```bash
python Milestone4/extract_app.py
```
### Step 3: Navigate to Milestone 4

```bash
cd Milestone4
```

### Step 4: Configure Environment Variables

```bash
cp .env.example .env
```

Configure the required environment variables in your local `.env` file.

**Important:** Never commit API keys, passwords, tokens, or other secrets to GitHub.

### Step 5: Build and Run Using Docker Compose

```bash
docker compose up --build
```

To run in detached mode:

```bash
docker compose up --build -d
```

### Step 6: Verify Running Containers

```bash
docker compose ps
```

### Step 7: Access the Application

Open your browser and visit:

http://localhost:8000

### GPU Deployment (Optional)

For compatible NVIDIA GPU environments:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up --build
```

### Stop the Application

```bash
docker compose down
```


## 📸 6. Application Screenshots

All screenshots are stored in the `screenshots/` directory.

### 6.1 Login Page

![Login Page](screenshots/login.png.jpeg)

### 6.2 Teach Copilot – Knowledge Base Enhancement

![Teach Copilot](screenshots/Teach_copilot.png.jpeg)

### 6.3 AI Copilot – Freight Assistance

![AI Copilot](screenshots/AI_copilot.png.jpeg)

### 6.4 Tuned Copilot Answer

![Tuned Copilot Answer](screenshots/Tuned_ans.png.jpeg)

### 6.5 AI System Status

![AI Status](screenshots/AI_status.png.jpeg)

### 6.6 Hardware Mode

![Hardware Mode](screenshots/Hardware_mode.png.jpeg)

### 6.7 Docker Deployment

![Docker Deployment](screenshots/docker.png.jpeg)



## 🏆 7. Milestone 4 – Implementation and Deliverables

Milestone 4 focuses on improving application stability, AI Copilot knowledge coverage, response accuracy, and containerized deployment.

### Key Deliverables

- Docker-based application deployment.
- Docker Compose configuration for standard deployment.
- GPU-enabled Docker Compose configuration.
- Environment configuration using `.env.example`.
- Expanded Copilot knowledge base containing 200+ freight-related questions.
- Improved Copilot responses through knowledge-base enhancement and tuning.
- AI system status monitoring.
- Hardware mode verification.
- Freight inquiry assistance with citations.
- Before-and-after Copilot performance evaluation.
- Project documentation and presentation.

### Required Submission Files

The `Milestone4/` directory contains the following deliverables:

| File | Description |
|---|---|
| `Dockerfile` | Docker image configuration |
| `docker-compose.yml` | Standard Docker deployment |
| `docker-compose.gpu.yml` | GPU-enabled deployment configuration |
| `entrypoint.sh` | Container startup script |
| `.env.example` | Example environment configuration |
| `requirements.txt` | Python dependencies |
| `README.md` | Project documentation |
| `taught_questions.csv` | Copilot question dataset |
| `.pptx` | Editable project presentation |
| `.pdf` | PDF version of the presentation |

### Evaluation Criteria

1. Successful and stable Docker deployment.
2. At least 200 questions incorporated into the Copilot knowledge base.
3. Copilot answer quality before and after tuning.
4. AI status and hardware mode verification.
5. Project presentation within the 8-slide limit.
6. Individual understanding and explanation of the implemented code.

## 🚀 8. Project Outcome

FreightQuote AI demonstrates the integration of Agentic AI, Machine Learning, and modern backend technologies to address challenges in maritime logistics.

The project aims to:

- Simplify freight pricing and cost estimation.
- Improve shipping route planning.
- Enhance vessel and shipment visibility.
- Support weather and operational risk assessment.
- Improve logistics-related question answering through an AI-powered Copilot.
- Automate important maritime logistics workflows using specialized AI agents.

The platform demonstrates how intelligent agents and predictive analytics can contribute to more efficient and data-driven maritime logistics operations.

## 👥 9. Project Collaborators

The project was developed collaboratively, with each team member contributing to different modules and project deliverables.

| S.No. | Collaborator Name | Role / Responsibility |
|---|---|---|
| 1 | Gollapelli Harika | System integration and bringing Milestone 4 to its final stage |
| 2 | Chetana Kulkarni | Identifying 200+ unanswered Copilot questions and incorporating them into the knowledge base |
| 3 | Yesaswi Sushma Peela | User Interface (UI) design and development |
| 4 | Sneha Tripathi | Model fine-tuning and performance improvement |
| 5 | Alisetti Ranga Triveni | Project presentation (PPT) preparation |


**🚢 FreightQuote AI – Making Maritime Logistics Smarter with Agentic AI.**
