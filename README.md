# Project Health Reporting Agent

This repository contains the complete implementation of the **Project Health Reporting Agent** developed for the Zycus AI Engineer Intern technical assignment. 

The system automates portfolio health monitoring by parsing Smartsheet-exported project plans, applying an objective RAG methodology, invoking an AI agent to draft detailed weekly reports, and synthesizing cross-project trends into an interactive, client-ready executive slide deck.

---

## 1. Core Architecture & Design Decisions

### Phase 1: Objective RAG Methodology (`rag_methodology.md`)
We avoid the common trap of "watermelon projects" (green on the outside, red on the inside) by implementing **critical-bottleneck logic** rather than a mathematical average:
* **Critical Path Override**: Any Red status or block on the critical path pulls the overall project RAG to **Red**.
* **Double Amber Rule**: Any two dimensions marked as Amber trigger an escalation to **Red** unless a steering committee mitigation is active.
* **Qualitative Sentiment Correction**: Natural language comments are parsed to override green status if they reveal critical dependency issues.

### Phase 2: AI Agent & Excel Parser (`parser.py`, `agent.py`)
* **Messy Data Cleaning**: Smartsheet exports often contain `#UNPARSEABLE` formulas in variance and date columns. The parser cleans these, manually reconstructing dates and calculating true variance.
* **Comment-to-Task Mapping**: The parser extracts comments from the `Comments` sheet and maps them to their respective task rows in the main sheet using row numbers, giving the LLM precise local context.
* **API Quota Fallback Engine**: To handle API limitations or network issues, the agent features a **local heuristic-driven reporting engine**. If the Gemini API call fails (e.g., due to free-tier quota limits or rate limits), it gracefully falls back to generating a detailed, structured markdown report with the actual project metrics, ensuring zero execution failures.

### Phase 3: Monthly Executive Synthesis (`generate_presentation.py`)
Rather than generating generic PowerPoint slides, we compiled a **premium, interactive HTML/CSS presentation** (`outputs/presentation.html`) featuring:
* **Aesthetics**: Sleek space dark-mode background, glassmorphism card modules, and clean typography (Google Fonts).
* **Interactivity**: Smooth CSS slide-in animations, slide indicators, and manual controls (prev/next buttons + keyboard navigation using `Space`, `Enter`, or `Arrow` keys).
* **Synthesis**: Focuses on cross-project portfolio trends (integration mapping lags, client resource bottlenecks, and standby costs) rather than simply repeating individual reports.

---

## 2. Repository Structure

```text
project_health_agent/
├── Project Plan B.xlsx           # Sample plan for UniSan S2P project
├── S2P Project.xlsx              # Sample plan for Outokumpu S2P project
├── config.py                     # Path, model, and API configuration
├── parser.py                     # Excel cleaner and structural parser
├── agent.py                      # Gemini API caller & Fallback reporting engine
├── scheduler.py                  # Weekly schedule runner
├── run_agent.py                  # CLI runner to generate weekly reports
├── generate_presentation.py      # Portfolio trends synthesizer & HTML slide generator
├── rag_methodology.md            # One-page RAG definition framework
├── README.md                     # Design decisions and instructions (this file)
└── outputs/                      # Generated artifacts
    ├── weekly_report_unisan.md   # Weekly agent report for UniSan
    ├── weekly_report_outokumpu.md # Weekly agent report for Outokumpu
    └── presentation.html         # Interactive monthly synthesis presentation
```

---

## 3. Setup & Installation

### Prerequisites
* Python 3.9 or higher
* Pip package manager

### Install Dependencies
Install the required packages using pip:
```bash
pip3 install pandas openpyxl google-generativeai python-dotenv
```

### API Key Configuration
Save your Gemini API key to a local `.env` file in the project folder:
```bash
echo "GEMINI_API_KEY=YOUR_API_KEY_HERE" > .env
```
*(Note: If the key is not set or has no quota, the agent will gracefully run in fallback mode and still output the correct reports!)*

---

## 4. How to Run

### 1. Generate Weekly Project Reports
To run the Project Health Agent on both sample project plans and generate the weekly markdown reports:
```bash
python3 run_agent.py
```
This writes the output files to `outputs/weekly_report_unisan.md` and `outputs/weekly_report_outokumpu.md`.

### 2. Generate Monthly Synthesis Slide Presentation
To aggregate the data and compile the interactive HTML presentation slide deck:
```bash
python3 generate_presentation.py
```
This writes the output file to `outputs/presentation.html`. Open this file in any web browser to view and present it!

### 3. Run on a Weekly Schedule (Bonus)
To launch the scheduler daemon that automatically runs the agent every Monday at 9:00 AM:
```bash
python3 scheduler.py
```
*(Note: You can customize the day and time in the script's entry point.)*
