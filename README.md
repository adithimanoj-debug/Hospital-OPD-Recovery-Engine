# 🏥 Hospital OPD Recovery Engine

### AI-Powered Patient No-Show Prediction & Appointment Recovery Management System

An intelligent healthcare analytics platform designed to predict outpatient appointment no-shows, analyze appointment patterns, and support hospital staff in improving appointment utilization through data-driven recovery strategies.

## 🎯 Problem Statement

Missed hospital appointments (no-shows) lead to:
- Wasted appointment slots and hospital resources.
- Increased patient waiting times.
- Reduced operational efficiency.
- Difficulty managing appointment schedules.

The Hospital OPD Recovery Engine uses machine learning and analytics to identify patients at risk of missing appointments and support proactive recovery management.

## 🚀 Key Features

- **Dashboard:** View overall appointment metrics and operational insights.
- **Patient No-Show Prediction:** Estimate the likelihood of a patient missing an appointment.
- **Appointment Analytics:** Analyze appointment trends and no-show patterns.
- **Recovery Management:** Support follow-up and appointment recovery decisions.
- **Data Visualization:** Present insights through interactive charts and dashboards.

## 🧠 Machine Learning

The project uses historical appointment information to develop a predictive analytics workflow.

Potential input features include:
- Patient age and gender.
- Appointment lead time.
- Appointment weekday and month.
- SMS notification status.
- Scholarship and selected medical-history indicators.

**Target variable:** Appointment No-Show (Yes/No).

The prediction workflow is designed for binary classification. Model performance should be reported using measured evaluation results such as accuracy, precision, recall, F1-score, and ROC-AUC.

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, JavaScript, Vite |
| Backend | Python, FastAPI |
| Machine Learning | Python, Scikit-learn |
| Data Processing | Pandas, NumPy |
| Database | SQLite, SQLAlchemy |
| Visualization | Dashboard charts |

## 📂 Project Structure

```text
Hospital_OPD_Recovery_Engine/
│
├── backend/
│   ├── api/
│   ├── app/
│   ├── database/
│   ├── models/
│   ├── notebooks/
│   ├── schemas/
│   ├── services/
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
└── .gitignore
```

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/adithimanoj-debug/Hospital-OPD-Recovery-Engine.git
cd Hospital-OPD-Recovery-Engine
```

### 2. Backend setup

```bash
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r backend/requirements.txt
```

Start the backend (adjust the module path if your FastAPI entry point differs):

```bash
python -m uvicorn backend.app.main:app --reload --port 8000
```

### 3. Frontend setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local frontend URL displayed in your terminal.

## 🔐 Data Privacy

Patient-level datasets and local database files are excluded from this public repository. Use appropriately authorized and de-identified data when testing or training models.

## 🌟 Project Objective

To improve outpatient department efficiency by combining machine learning, appointment analytics, and recovery management into a unified decision-support platform.

## 👩‍💻 Author

**Adithi Manoj**

GitHub: [@adithimanoj-debug](https://github.com/adithimanoj-debug)

---

*Developed as an AI and Machine Learning healthcare analytics project.*
