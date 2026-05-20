\# 🏥 AI-First CRM - HCP Module



An AI-powered Customer Relationship Management system for healthcare sales representatives to log interactions with Healthcare Professionals (HCPs).



\## ✨ Features



\- \*\*Dual Interface\*\* - Structured form AND AI chat assistant side-by-side

\- \*\*AI Auto-Fill\*\* - Natural language understanding auto-fills the form

\- \*\*5 LangGraph Tools\*\* - Log, Edit, Insights, Schedule, and Script generation

\- \*\*Groq LLM Integration\*\* - Powered by Llama 3.3 70B model

\- \*\*Real-time Database\*\* - MySQL/SQLite storage with instant updates



\## 🛠️ Tech Stack



| Layer | Technology |

|-------|------------|

| Frontend | React + Redux |

| Backend | FastAPI (Python) |

| AI Agent | LangGraph |

| LLM | Groq (llama-3.3-70b-versatile) |

| Database | MySQL / SQLite |



\## 📦 Installation



\### Prerequisites

\- Node.js (v18+)

\- Python (3.10+)

\- XAMPP (for MySQL) or SQLite



\### Backend Setup

```bash

cd backend

python -m venv venv

venv\\Scripts\\activate  # On Windows

pip install -r requirements.txt

python -m app.main

