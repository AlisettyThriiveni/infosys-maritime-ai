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
flowchart TB
    U["Browser<br/>Admin, Operations Manager, Freight Broker, Auditor, Customer"]

    subgraph DOCKER["One Docker container: freightquote-ai, port 8000"]
        API["FastAPI server<br/>JWT login, 5-role RBAC, audit log"]
        QP["Quote pipeline (LangGraph)<br/>Route, Weather, Pricing, Customs,<br/>Margin, Document, Alert<br/>Random Forest pricing"]
        WK["5 fleet watchers, every 60 s<br/>Route, Weather, Customs, Quote, Anomaly<br/>Isolation Forest anomalies"]
        SIM["Simulators and Digital Twin<br/>Monte Carlo on a private copy"]
        APR["Approvals, Teach Copilot,<br/>Data Feed Center, System check"]
        COP["AI Copilot<br/>1 Taught answers, 2 Exact SQL, 3 Agents,<br/>4 RAG (BM25 + FAISS),<br/>5 Language model Qwen2.5 + NLLB-200"]
        EP["entrypoint.sh<br/>AI_MODE: FULL, LITE or OFF"]
        API --> QP
        API --> SIM
        API --> APR
        API --> COP
        API -. "starts" .-> WK
        EP -. "loads or skips the models" .-> COP
    end

    DB[("SQLite database<br/>users, quotes, tickets, chats,<br/>taught answers, RAG chunks")]
    V1[("Volume app_data<br/>database, chats, taught answers")]
    V2[("Volume hf_cache<br/>downloaded models")]

    U -->|"HTTP + JWT"| API
    DOCKER ==> DB
    DB --- V1
    COP --- V2
```

Everything inside the yellow box runs in **one Docker container**. Two Docker volumes keep the data: `app_data` (database, chats, taught answers) and `hf_cache` (downloaded models, so they download only once). `entrypoint.sh` reads the hardware and sets the AI mode (FULL, LITE or OFF). In OFF mode the language and translation models are skipped and the Copilot still answers from taught answers, SQL, agents and RAG.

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

![Home](Milestone1/screenshots/home.png)

**Home.**

![Login](Milestone1/screenshots/login.png)

**Login.**

![Signup](Milestone1/screenshots/signup.png)

**Signup.**

![Forgot Password – Security Question](Milestone1/screenshots/forgot_security_question.png)

**Forgot Password – Security Question.**

![Forgot Password – OTP](Milestone1/screenshots/forgot_otp.png)

**Forgot Password – OTP.**

![Password reset successful](Milestone1/screenshots/password_reset_success.png)

**Password reset successful.**

![OTP Email](Milestone1/screenshots/otp_email.png)

**OTP Email.**

![User Dashboard](Milestone1/screenshots/user_dashboard.png)

**User Dashboard.**

![Settings – Change Password](Milestone1/screenshots/settings_change_password.png)

**Settings – Change Password.**

![Settings – Security Question](Milestone1/screenshots/settings_security_question.png)

**Settings – Security Question.**

![Admin Dashboard](Milestone1/screenshots/admin_dashboard.png)

**Admin Dashboard.**

### Milestone 2: Roles, profile, admin and SQL Copilot

Open a group to see its screenshots.

<details>
<summary><strong>Landing page</strong> (7 screenshots)</summary>

![Landing - hero](Milestone2/screenshots/01_landing_hero.webp)

**Landing - hero.** The public homepage introduces the platform and provides Login/Create Account navigation.

![Landing - quote illustration](Milestone2/screenshots/02_landing_quote_illustration.webp)

**Landing - quote illustration.** A clearly labelled illustrative quote explains how routing, carrier selection, cost and margin can contribute to a quote. Figures shown are demo values.

![Landing - feature cards](Milestone2/screenshots/03_landing_feature_cards.webp)

**Landing - feature cards.** Feature cards introduce the SQL Copilot and the six operations modules: routing, quotes, carriers, weather, margin and customs.

![Landing - four-step journey](Milestone2/screenshots/04_landing_four_step_journey.webp)

**Landing - four-step journey.** The visitor workflow is summarized as entering requirements, agent review, pricing and reviewing a quote.

![Landing - target users](Milestone2/screenshots/05_landing_target_users.webp)

**Landing - target users.** Freight forwarders, shippers/exporters and analysts are shown as three audiences for the platform.

![Landing - security](Milestone2/screenshots/06_landing_security.webp)

**Landing - security.** Highlights bcrypt password hashes, signed JWT sessions and email verification. Passwords are hashed, not reversibly encrypted.

![Landing - FAQ](Milestone2/screenshots/07_landing_faq.webp)

**Landing - FAQ.** Frequently asked questions clarify basic use, roles, recovery and account creation before visitors sign in.

</details>

<details>
<summary><strong>Authentication and security</strong> (7 screenshots)</summary>

![Sign-in - assigned role](Milestone2/screenshots/08_sign_in_assigned_role.webp)

**Sign-in - assigned role.** Sign-in accepts username or email, the administrator-assigned role and password. Choosing a role does not assign or elevate permissions.

![Registration - customer](Milestone2/screenshots/45_registration_customer.webp)

**Registration - customer.** Public self-registration collects username, email, strong password and security question/answer. New accounts are Customers by default.

![Registration - email verification](Milestone2/screenshots/46_registration_email_verification.webp)

**Registration - email verification.** A six-digit email code verifies a new account before first sign-in. The example email is redacted.

![Recovery - email OTP](Milestone2/screenshots/47_recovery_email_otp.webp)

**Recovery - email OTP.** Forgot-password supports time-limited email OTP recovery and resend throttling; the example email is redacted.

![Recovery - security question](Milestone2/screenshots/48_recovery_security_question.webp)

**Recovery - security question.** The alternative recovery path displays the saved question and checks the answer without revealing it. The account identifier is redacted.

![Recovery - rate limiting](Milestone2/screenshots/49_recovery_rate_limiting.webp)

**Recovery - rate limiting.** Rate limiting protects repeated OTP attempts; the submitted email and test code are redacted.

![Locked account - clear error](Milestone2/screenshots/50_locked_account_clear_error.webp)

**Locked account - clear error.** Locked users receive the explicit account-locked message rather than a misleading session-expired error. The login identifier is redacted.

</details>

<details>
<summary><strong>SQL Copilot</strong> (3 screenshots)</summary>

![Copilot - example prompts](Milestone2/screenshots/09_copilot_example_prompts.webp)

**Copilot - example prompts.** The administrator-facing Copilot shows suggested freight questions, a text field and a microphone input button.

![Copilot - SQL answers](Milestone2/screenshots/13_copilot_sql_answers.webp)

**Copilot - SQL answers.** Examples show a zero-row carrier lookup and a weather query with visible SQL/row counts and optional text-to-speech.

![Customer - scoped Copilot](Milestone2/screenshots/30_customer_scoped_copilot.webp)

**Customer - scoped Copilot.** Customer prompts focus on that customer’s shipments, recent quotes and cargo location; answers must respect account scope.

</details>

<details>
<summary><strong>Freight agents</strong> (14 screenshots)</summary>

![Route AI - fleet map](Milestone2/screenshots/10_route_ai_fleet_map.webp)

**Route AI - fleet map.** A route analysis page displays ports, vessels, congestion and storm indicators on the world map.

![Route AI - route planner](Milestone2/screenshots/11_route_ai_route_planner.webp)

**Route AI - route planner.** The planner accepts origin, destination and cargo; Plan Route computes options using the existing routing system.

![Spot Quotes - new quote](Milestone2/screenshots/12_spot_quotes_new_quote.webp)

**Spot Quotes - new quote.** An authorized operator selects origin, destination, cargo, weight, HS code and customer for the quote pipeline.

![Spot Quotes - results](Milestone2/screenshots/14_spot_quotes_results.webp)

**Spot Quotes - results.** After quoting, the module displays quote counts and statuses, including approved and on-hold records.

![Spot Quotes - history and tickets](Milestone2/screenshots/15_spot_quotes_history_and_tickets.webp)

**Spot Quotes - history and tickets.** Users can review recent quotes and open tickets describing holds that need attention.

![Carriers - ranking](Milestone2/screenshots/16_carriers_ranking.webp)

**Carriers - ranking.** The carrier league table compares scores, on-time performance, cost index, risk and shipment counts.

![Weather Risk - overview](Milestone2/screenshots/17_weather_risk_overview.webp)

**Weather Risk - overview.** The module summarizes weather provider freshness, monitored ports, storms and vessel/port risk.

![Weather Risk - world map](Milestone2/screenshots/18_weather_risk_world_map.webp)

**Weather Risk - world map.** Interactive weather and maritime markers are color-coded by wind and storm risk.

![Weather Risk - data sources](Milestone2/screenshots/19_weather_risk_data_sources.webp)

**Weather Risk - data sources.** Port weather is sourced from Open-Meteo; the page distinguishes that feed from simulated vessel positions and modeled congestion.

![Weather Risk - storm test](Milestone2/screenshots/20_weather_risk_storm_test.webp)

**Weather Risk - storm test.** Inject Storm adds a *simulation* for testing reroute behavior; it is not a real weather alert.

![Margin - overview](Milestone2/screenshots/21_margin_overview.webp)

**Margin - overview.** Pricing totals and thresholds show average margin, low-margin quotes, high-value quotes and revenue represented in quotes.

![Margin - cost build-up](Milestone2/screenshots/22_margin_cost_build_up.webp)

**Margin - cost build-up.** The chosen quote is broken into base cost, fuel, customs, insurance, margin and total, with an accompanying chart.

![Customs - held shipments](Milestone2/screenshots/23_customs_held_shipments.webp)

**Customs - held shipments.** Customs shows active rules and a list of shipments or quotes on hold because documents are missing.

![Customs - rules and documents](Milestone2/screenshots/24_customs_rules_and_documents.webp)

**Customs - rules and documents.** HS-chapter rules identify required documents; the attachment UI supports submitting relevant documents against a hold.

</details>

<details>
<summary><strong>Profiles and role-specific views</strong> (16 screenshots)</summary>

![Profile - admin summary](Milestone2/screenshots/25_profile_admin_summary.webp)

**Profile - admin summary.** The administrator profile displays role, joined date and last login, as well as an authenticated username-change form.

![Profile - credential update](Milestone2/screenshots/26_profile_credential_update.webp)

**Profile - credential update.** Profile security settings permit password changes after confirmation of the current password.

![Customer - My Quotes](Milestone2/screenshots/31_customer_my_quotes.webp)

**Customer - My Quotes.** Customers see only linked quote records and corresponding statuses in the My Quotes view.

![Customer - profile](Milestone2/screenshots/32_customer_profile.webp)

**Customer - profile.** A Customer profile shows its assigned customer identifier and account settings. Personal email is redacted.

![Freight Broker - carriers](Milestone2/screenshots/33_freight_broker_carriers.webp)

**Freight Broker - carriers.** Freight Broker access includes carrier comparison and risk metrics, without admin controls.

![Freight Broker - margins](Milestone2/screenshots/34_freight_broker_margins.webp)

**Freight Broker - margins.** Freight Broker can review pricing breakdowns and profit-margin information according to its role permissions.

![Freight Broker - profile](Milestone2/screenshots/35_freight_broker_profile.webp)

**Freight Broker - profile.** The profile reflects the assigned Freight Broker role. Personal email is redacted.

![Freight Broker - quotations](Milestone2/screenshots/36_freight_broker_quotations.webp)

**Freight Broker - quotations.** The freight quotation entry form is available to the Freight Broker with a role-appropriate sidebar.

![Operations Manager - route](Milestone2/screenshots/37_operations_manager_route.webp)

**Operations Manager - route.** Operations Manager sees Route AI and can examine the modeled congestion and live-fleet view.

![Operations Manager - weather](Milestone2/screenshots/38_operations_manager_weather.webp)

**Operations Manager - weather.** The operations-focused Weather Risk view includes port and storm information without pricing screens.

![Operations Manager - customs](Milestone2/screenshots/39_operations_manager_customs.webp)

**Operations Manager - customs.** Customs review is available in Operations Manager’s navigation, with customs rule and held-shipment data.

![Operations Manager - profile](Milestone2/screenshots/40_operations_manager_profile.webp)

**Operations Manager - profile.** The profile confirms Operations Manager access and supports username/password maintenance. Personal email is redacted.

![Auditor - route view](Milestone2/screenshots/41_auditor_route_view.webp)

**Auditor - route view.** Auditor can inspect route data without a Run Analysis action, illustrating read-only access.

![Auditor - customs view](Milestone2/screenshots/42_auditor_customs_view.webp)

**Auditor - customs view.** Auditor sees customs status and document requirements for review purposes.

![Auditor - documents](Milestone2/screenshots/43_auditor_documents.webp)

**Auditor - documents.** The document tab lists generated PDFs and an upload/extraction interface; authorization still controls whether actions are accepted.

![Auditor - profile](Milestone2/screenshots/44_auditor_profile.webp)

**Auditor - profile.** An Auditor account is labelled read-only in the access model; profile credentials can still be maintained. Personal email is redacted.

</details>

<details>
<summary><strong>Administration and RBAC</strong> (3 screenshots)</summary>

![Admin - account statistics](Milestone2/screenshots/27_admin_account_statistics.webp)

**Admin - account statistics.** The Admin Dashboard summarizes total, active and locked accounts, and provides a create-user form with role assignment.

![Admin - account management](Milestone2/screenshots/28_admin_account_management.webp)

**Admin - account management.** The user table contains role, state, customer mapping and login metadata with controls for permitted management actions. Email column is redacted.

![Admin - audit log and role matrix](Milestone2/screenshots/29_admin_audit_log_and_role_matrix.webp)

**Admin - audit log and role matrix.** The audit log records administrative events; the role matrix shows per-module permissions. Email fragments are redacted.

</details>

### Milestone 3: Copilot, anomaly detection and approvals

![AI Copilot - Ask the Agents](https://github.com/user-attachments/assets/6c0c32f6-e655-48f9-b722-1b0cba401ac2)

**AI Copilot - Ask the Agents.** The Copilot chat with saved conversations and answer language selection. It lists what it can do (rank, count and average, explain, operations, overview) and understands typos and follow-ups.

![AI Copilot - Document Translator](https://github.com/user-attachments/assets/62a07e8f-0f5b-4732-b1a6-0924bfacd7c1)

**AI Copilot - Document Translator.** Any text or PDF is auto-detected and translated with Facebook **NLLB-200**, sentence-chunked so long documents are translated completely (here: English → Hindi).

![Command Center - Anomaly Detection](https://github.com/user-attachments/assets/0ef3136d-3b8a-4d9d-a7b2-81b6229534d3)

**Command Center - Anomaly Detection.** An **IsolationForest** model checks quote economics (price ÷ base cost, margin, fuel share) and flags unusual quotes in red; click a dot to open the quote.

![Command Center - Live Knowledge Graph](https://github.com/user-attachments/assets/5e09a5d5-c339-43fb-b2e2-bd02c110906e)

**Command Center - Live Knowledge Graph.** Agent → ticket type → entity graph built from the agents' tickets in real time. Nodes can be dragged and zoomed, and clicking an entity opens it.

![Approvals - Awaiting Decision](https://github.com/user-attachments/assets/d7976b15-b567-4045-adf6-c3acfbe9b64b)

**Approvals - Awaiting Decision.** Everything that needs a human: agent proposals (e.g. weather re-routes), quote approvals, ML second opinions and Digital Twin recommendations. Each item shows severity, owner, due time and approval chain, with **Approve & execute**, **Reject**, **Resolve** and **Assign** actions.

![Approvals - Who Approves What (Hindi interface)](https://github.com/user-attachments/assets/858f184a-7045-4384-9c5a-b4e76724ab62)

**Approvals - Who Approves What (Hindi interface).** Each decision type with the agent that raises it, its mode (auto / approval), sign-off chain and owner. The whole page is translated into the selected language.

![Approvals - Decisions & Shipment Detail](https://github.com/user-attachments/assets/0a8dcbcf-4909-4306-b566-c0e9b8007c06)

**Approvals - Decisions & Shipment Detail.** Recent decisions in the audit trail. Opening a shipment shows progress, wind, wave height, weather risk and the planned voyage route against storm cells on the map.

![Approvals - Autonomy Policy & Approval Chains](https://github.com/user-attachments/assets/f6d63490-6dfe-4222-8fa7-ff820e851cde)

**Approvals - Autonomy Policy & Approval Chains.** The Admin chooses which agent actions run automatically and which wait for a human, and who signs off each kind (e.g. Operations Manager → Admin). Changes apply to the next agent cycle and are written to the audit log.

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

![Docker start in LITE mode](Milestone4/screenshots/docker.png.jpeg)

**Docker start in LITE mode.** Team run: `AI_MODE=LITE` forced on a computer with no GPU and 10.7 GB RAM; the entrypoint prints the hardware and chooses the GGUF backend.

![Copilot on Colab T4 GPU](Milestone4/screenshots/AI%20Copilot.jpeg)

**Copilot on the Colab T4 GPU.** Language model and NLLB ready (12.2 tokens per second); the answer comes from SQL with a chart and the exact query.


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
