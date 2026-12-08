# 🚢 FreightQuote AI: Agentic AI for Maritime Freight Pricing and Route Optimization

**Infosys Springboard Internship 7.0 · Batch 4 · Mentor: Mohamedsipli M**

FreightQuote AI is an ocean-freight platform. A customer asks for a price, a team of AI agents builds the quote, the system watches the fleet for risk, and people approve the important decisions. An AI Copilot answers freight questions using exact SQL, the agents, a knowledge base and taught answers. The whole project runs in Docker with one command.

---

## 📑 Contents

1. [Problem and solution](#1-problem-and-solution)
2. [Features](#2-features)
3. [AI agents](#3-ai-agents)
4. [AI Copilot](#4-ai-copilot)
5. [Simulators](#5-simulators)
6. [Architecture](#6-architecture)
7. [Tech stack](#7-tech-stack)
8. [Folder structure](#8-folder-structure)
9. [How to run](#9-how-to-run)
10. [Roles and demo logins](#10-roles-and-demo-logins)
11. [Knowledge base and taught questions](#11-knowledge-base-and-taught-questions)
12. [Screenshots](#12-screenshots)
13. [requirements.txt](#13-requirementstxt)
14. [What was built, milestone by milestone](#14-what-was-built-milestone-by-milestone)
15. [Team and mentor](#15-team-and-mentor)
16. [Problems faced](#16-problems-faced)
17. [Future work](#17-future-work)
18. [Licence](#18-licence)

---

## 1. Problem and solution

**Problem.** An importer or freight forwarder who needs a shipping quote waits for several people: someone checks the route, someone checks the weather, someone checks customs rules, someone calculates the margin. Quotes are slow, and mistakes (a wrong HS code, a storm on the route, a missing document) cause delays and cost.

**Solution.** FreightQuote AI automates this chain.

- **Quote agents** build the price step by step.
- **Fleet watchers** keep checking routes, weather, customs and unusual quotes.
- **The Copilot** answers questions with exact numbers from the database.
- **People approve** quotes above a limit, so AI never decides alone.

## 2. Features

| Feature | What it does |
|---|---|
| Secure accounts | Sign up, login, forgot password (security question or email OTP), JWT sessions, bcrypt password hashes |
| Five roles (RBAC) | Admin, Operations Manager, Freight Broker, Auditor, Customer; blocked actions return HTTP 403 |
| Profile | See role, email, join date and last login; change username or password after checking the current password |
| Spot Quotes | Runs the 7-agent quote pipeline and gives price, margin, ETA and status |
| Approvals | Quotes above the limit wait for a person to approve or reject |
| Route AI, Carriers, Weather Risk, Margin, Customs | One page for each agent |
| Digital Twin and simulators | Test "what if" cases on a private copy of the data |
| AI Copilot | SQL answers, agent answers, knowledge-base answers with sources, taught answers, "I do not know" |
| Teach Copilot | Admin teaches new answers (single question or CSV import) |
| Data Feed Center | Upload CSV, XLSX or JSON; columns are matched and bad rows are rejected |
| Admin console | Runtime, GPU and models, users and access, audit log, Copilot insights, System check |
| Languages | Question and answer translation with NLLB-200 |

## 3. AI agents

**Quote pipeline (7 agents):**

| Agent | Job |
|---|---|
| Route | Picks a feasible sea route (Dijkstra-based routing) |
| Weather | Checks wind and waves on the route |
| Pricing | Predicts the base price with a Random Forest model, then adds fuel and port fees |
| Customs | Checks HS codes, rules and required documents |
| Margin | Calculates the margin by customer category; large quotes need approval |
| Document | Creates Bill of Lading and Packing List PDFs |
| Alert | Raises alerts or sends the quote for review |

**Fleet watchers (5):** Route, Weather, Customs, Quote and Anomaly watchers run every 60 seconds. The Anomaly watcher uses Isolation Forest to find unusual quotes.

## 4. AI Copilot

The Copilot sends each question to the best layer:

1. **Taught answers:** answers written by an admin.
2. **Exact SQL:** read-only, parameterised queries. Every number comes from the database.
3. **Agents:** explain what the agents found.
4. **RAG:** searches the knowledge base (BM25 and FAISS) and shows numbered sources.
5. **Language model:** writes the final answer when a GPU or enough CPU is available.

It also repairs typos, handles follow-up questions, and says **"I do not know"** when there is not enough evidence.

## 5. Simulators

Every agent has a simulator tab. A simulator changes an input (for example, fuel price +20%) and runs about 1,500 random cases (Monte Carlo). It shows a low, middle and high result (P10, P50, P90), a tornado chart (which input matters most), a heat map (two inputs together) and a fan chart (over time). Simulators work on a private copy of the data, so live data never changes.

## 6. Architecture

```mermaid
flowchart LR
    U[User in browser] --> W[FastAPI web app<br/>JWT and 5-role RBAC]
    W --> Q[7-agent quote pipeline<br/>LangGraph]
    W --> C[AI Copilot]
    W --> S[Simulators<br/>Monte Carlo]
    B[Background worker<br/>5 fleet watchers] --> D[(SQLite database)]
    Q --> D
    C --> D
    C --> K[Knowledge base<br/>BM25 + FAISS]
    C --> L[Language model<br/>and NLLB-200]
    W --> A[Approvals and audit log]
    A --> D
```

Everything above runs in **one Docker container**. Two Docker volumes keep the data: `app_data` (database, chats, taught answers) and `hf_cache` (downloaded models).

## 7. Tech stack

| Layer | Technology | Why |
|---|---|---|
| Web and API | FastAPI, Uvicorn | Fast Python API server |
| Database | SQLite | Simple file database, also stores RAG chunks |
| Agents | LangGraph | Runs the agents in order, with re-plan loops |
| ML | scikit-learn (Random Forest, Isolation Forest), pandas, numpy, scipy | Pricing, anomaly detection, simulators |
| Routing | Dijkstra | Shortest feasible sea route |
| RAG | BM25 and FAISS, sentence-transformers | Finds the best knowledge-base passages |
| Language model | Qwen2.5 | Writes answers from the evidence |
| Translation | NLLB-200 | Many languages |
| Charts and reports | matplotlib, ECharts, Leaflet, reportlab | Graphs, maps, PDFs |
| Security | PyJWT, bcrypt | Login tokens and password hashes |
| Packaging | Docker, Docker Compose | One command to start everything |
| Notebook | Google Colab | Build and run in the cloud with a GPU |

## 8. Folder structure

```
infosys-maritime-ai/
├── README.md                  (this file)
├── LICENSE
├── Milestone1/                Login system (Streamlit notebook, screenshots)
├── Milestone2/                Roles, profile, admin, SQL Copilot (app, tests, Docker files)
├── Milestone3/                Knowledge base, taught questions, simulators (notebook)
└── Milestone4/
    ├── Dockerfile
    ├── docker-compose.yml
    ├── docker-compose.gpu.yml
    ├── .dockerignore
    ├── entrypoint.sh
    ├── .env.example
    ├── requirements.txt
    ├── extract_app.py                 builds app/ from the notebook
    ├── FreightQuote_AI.ipynb          project notebook (source of the app code)
    ├── taught_questions.csv
    ├── Milestone4_Presentation.pptx / .pdf
    ├── README.md                      Milestone 4 details
    └── screenshots/
```

## 9. How to run

### Option A: Google Colab
1. Open `Milestone4/FreightQuote_AI.ipynb` in Google Colab.
2. For the full AI models choose **Runtime → Change runtime type → T4 GPU**.
3. Run the cells in order and give Google Drive access when asked.
4. Open the public link that the last cell prints.

### Option B: Docker (any computer)
Needs Docker Desktop (Windows: turn on WSL2), Git and Python 3.

```bash
git clone https://github.com/AlisettyThriiveni/infosys-maritime-ai.git
python infosys-maritime-ai/Milestone4/extract_app.py     # builds the app/ folder from the notebook
cd infosys-maritime-ai/Milestone4
cp .env.example .env                                     # Windows: copy .env.example .env
docker compose up -d --build
```

Open **http://localhost:8000**. Stop with `docker compose down` (keeps data) or `docker compose down -v` (deletes data).

**Tip for `.env`:** write one setting per line and no comment after a value. For a CPU-only computer set `TORCH_INDEX_URL=https://download.pytorch.org/whl/cpu`. For the demo login buttons set `DEMO_MODE=1` and `ADMIN_PASSWORD=Admin@123`.

### AI modes
Set `AI_MODE` in `.env`. The default `AUTO` follows the hardware.

| Mode | Computer | What runs |
|---|---|---|
| FULL | NVIDIA GPU with 12 GB or more | Language model and translation model on the GPU |
| LITE | GPU with 4 to 8 GB, or CPU with 16 GB RAM | A smaller or 4-bit model |
| OFF | No GPU and low RAM | No models; the Copilot answers from SQL, the knowledge base and taught answers |

GPU: `docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build`

**Tested on:** a Windows laptop with Docker Desktop and no GPU. The container was healthy, login, Admin pages, quotes, simulators and the Copilot (SQL, sources, taught answers) worked. The language model does not load without a GPU, and the app does not crash. The GPU run was done in Google Colab (T4).

More detail: [Milestone4/README.md](Milestone4/README.md)

## 10. Roles and demo logins

| Role | What it can do |
|---|---|
| Admin | Everything, including users, roles, audit log, Teach Copilot, System check |
| Operations Manager | Route, weather, customs and operations pages |
| Freight Broker | Quotes, carriers and margins |
| Auditor | Read-only access, including the audit log |
| Customer | Own quotes and own data only |

**Demo accounts only** (shown as buttons on the login page when `DEMO_MODE=1`):

| Account | Login |
|---|---|
| Admin | `admin@infosys.com` / `Admin@123` |
| Other demo roles | demo buttons on the login page, password `Demo@1234` |

Do not use these accounts in real use. Real keys and passwords stay in `.env`, never on GitHub.

## 11. Knowledge base and taught questions

- **Knowledge base:** 767 public sources (203 websites and 564 PDFs), 16,137 text chunks (built in Milestone 3).
- **Taught questions:** 220 freight questions in `Milestone4/taught_questions.csv`, imported through Admin → Teach Copilot (counter 200 / 200). Topics: Incoterms, customs and HS codes, shipping documents, container types, freight rates and surcharges, demurrage and detention, ports and congestion, weather and route risk, marine insurance, trade finance, app and KPI definitions.

## 12. Screenshots

### Milestone 1: Login system
| | |
|---|---|
| ![Login](Milestone1/screenshots/login.png) | ![Sign up](Milestone1/screenshots/signup.png) |
| *Login page* | *Sign up page* |
| ![User dashboard](Milestone1/screenshots/user_dashboard.png) | ![Admin dashboard](Milestone1/screenshots/admin_dashboard.png) |
| *User dashboard* | *Admin dashboard* |

### Milestone 2: Profile
![Profile, admin summary](Milestone2/screenshots/25_profile_admin_summary.webp)
*Admin profile: role, join date, last login and username change.*

![Profile, credential update](Milestone2/screenshots/26_profile_credential_update.webp)
*Password change after the current password is checked.*

### Milestone 4: Docker and the running app
![Docker on my laptop: containers](Milestone4/screenshots/my-docker-ps.png)
*`docker compose ps`: the container is Up and healthy on port 8000.*

![Docker images](Milestone4/screenshots/my-docker-images.png)
*`docker images`: the `freightquote-ai` image.*

![Login page from Docker](Milestone4/screenshots/my-login.png)
*Login page served from the Docker container, with demo accounts.*

![Copilot from Docker](Milestone4/screenshots/my-copilots.png.png)
*AI Copilot answering from the Docker container.*

![System check](Milestone4/screenshots/my-system-check.png)

System check in Admin: 22 checks, 0 critical. Warnings are the missing GPU model and optional Drive backup.

![Docker stats](Milestone4/screenshots/my-docker-stats.png)

`docker stats`: CPU and memory used by the running container.

![Profile page](Milestone4/screenshots/my-profile.png)
*My Profile page.*

![Admin runtime](Milestone4/screenshots/my-admin-runtime.png)
*Admin dashboard: agent runs and latency.*

![Teach Copilot](Milestone4/screenshots/Teach_copilot.png.jpeg)
*Teach Copilot with the question counter.*

![Tuned answer](Milestone4/screenshots/Tuned%20answer.jpeg)
*A Copilot answer after tuning.*

![AI status](Milestone4/screenshots/AI_status.png.jpeg)
*AI status of the models.*

![Hardware mode](Milestone4/screenshots/Hardware_mode.png.jpeg)
*Hardware mode.*

More screenshots (roles, pages, agents): [Milestone2/README.md](Milestone2/README.md) and [Milestone4/README.md](Milestone4/README.md).

## 13. requirements.txt

The full list is in [Milestone4/requirements.txt](Milestone4/requirements.txt). Packages by job:

| Group | Packages | What they are for |
|---|---|---|
| Web and security | fastapi, uvicorn, python-multipart, pyjwt, httpx, requests, dnspython | API server, file upload, login tokens, web calls |
| Data and ML | numpy, pandas, scipy, scikit-learn | Data, Random Forest, Isolation Forest, simulators |
| Agents | langgraph | Runs the agents in order |
| AI models and RAG | torch, transformers, accelerate, sentence-transformers, sentencepiece, protobuf, huggingface_hub, hf_transfer, langdetect | Language model, embeddings, translation, language detection |
| Quantisation | bitsandbytes (llama-cpp-python is installed in the Dockerfile) | Smaller models for LITE mode |
| Documents and charts | pdfplumber, reportlab, matplotlib | Read and create PDFs, charts |
| Sentiment | vaderSentiment | Review sentiment for the franchise side of the app |

## 14. What was built, milestone by milestone

| Milestone | What was built |
|---|---|
| **1** | Login system: sign up, login, forgot password (security question or OTP), user and admin dashboards, bcrypt and JWT |
| **2** | FastAPI app with five roles (RBAC), profile page, admin console, account lock, SQL Copilot, consistent design |
| **3** | RAG knowledge base (767 sources), 60 taught questions, tuned Copilot, simulators with Monte Carlo for every agent, integration of Milestones 1 and 2 |
| **4** | Docker (image, compose, GPU file, entrypoint, `.env`), 220 taught questions, tuning, 8-slide presentation, READMEs |

## 15. Team and mentor

**Mentor:** Mohamedsipli M

| Milestone | Member | What they built |
|---|---|---|
| 2 | **Alisetti Ranga Triveni** | Profile page: edit flows, validation, saved changes, role-specific views |
| 2 | Aparna Pulimoottil Jaykumar | Admin dashboard and server-side RBAC for five roles |
| 2 | Tirth Thakkar | Landing page integration and consistent role-specific UI |
| 2 | Shivam Kumar | SQL Copilot tuning, error and empty-result handling |
| 3 | Md Shahabuddin | 150+ websites and PDFs added to the RAG |
| 3 | Gollapelli Harika | 50+ unanswered questions fed to the Copilot |
| 3 | Yesaswi Sushma Peela | Further Copilot fine-tuning |
| 3 | **Alisetti Ranga Triveni** | Better simulator for every agent |
| 3 | Sneha Tripathi | Integration of Milestone 2 into the final work |
| 4 | Gollapelli Harika | System integration, bringing Milestone 4 to its final stage |
| 4 | Chetana Kulkarni | 200+ unanswered questions added to the knowledge base |
| 4 | Yesaswi Sushma Peela | User interface design and development |
| 4 | Sneha Tripathi | Model fine-tuning and performance |
| 4 | **Alisetti Ranga Triveni** | Presentation (PPT); own Docker setup (Dockerfile, compose, `.dockerignore`, `extract_app.py`) run on a Windows laptop |

## 16. Problems faced

| Problem | Cause | Fix |
|---|---|---|
| "Wrong password" and no demo buttons after `docker compose up` | Comments written after values in `.env` were read as part of the value | One setting per line, no comments; then `docker compose down -v` and `up -d` |
| `container name "/freightquote-ai" is already in use` | An older container had the same name | `docker rm -f freightquote-ai`, then `docker compose up -d` |
| Language model "failed" on a laptop | No NVIDIA GPU | The Copilot still answers from SQL, agents, RAG and taught answers; the GPU run is shown in Colab |
| Docker build needs an `app/` folder | The app code lives in notebook cells | `extract_app.py` writes the cells out as `app/` |
| Knowledge base shows only a small sample in Docker | The full chunks file is built in Colab and kept on Google Drive | Copy the chunks file into `Milestone4/kb/` (see the `./kb` volume in `docker-compose.yml`) |

## 17. Future work

- A fine-tuned freight language model.
- Live AIS vessel tracking and live port-congestion feeds.
- Kubernetes deployment and a CI pipeline.
- A LITE mode with a 4-bit or GGUF model on small GPUs and CPUs.

## 18. Licence

MIT Licence. See [LICENSE](LICENSE).

---

**🚢 FreightQuote AI: making maritime logistics smarter with agentic AI.**
