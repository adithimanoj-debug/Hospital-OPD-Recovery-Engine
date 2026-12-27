
# 🏥 Hospital OPD Recovery Engine

### AI-Powered Patient No-Show Prediction & Appointment Recovery Management System

<p align="center">

  <a href="https://hospital-opd-recovery-frontend-9e24cqj9u-adithi-s-projects1.vercel.app">
    <img src="https://img.shields.io/badge/🚀_OPEN_LIVE_DEMO-Visit_Application-success?style=for-the-badge" />
  </a>

  <a href="https://hospital-opd-recovery-engine.onrender.com/docs">
    <img src="https://img.shields.io/badge/Backend-FastAPI-blue?style=for-the-badge" />
  </a>

</p>

---

## 🌐 Live Application

**Try the application directly in your browser:**

👉 [OPEN HOSPITAL OPD RECOVERY ENGINE](https://hospital-opd-recovery-frontend-9e24cqj9u-adithi-s-projects1.vercel.app)

**Backend API Documentation:**

👉 [Explore FastAPI Swagger Documentation](https://hospital-opd-recovery-engine.onrender.com/docs)

---

## 🎯 Problem Statement

Missed hospital appointments (no-shows) lead to:

- Wasted appointment slots and hospital resources.
- Increased patient waiting times.
- Reduced operational efficiency.
- Difficulty managing appointment schedules.

The Hospital OPD Recovery Engine uses machine learning and analytics to identify patients at risk of missing appointments and support proactive recovery management.

---

## 🚀 Key Features

- **Dashboard:** View overall appointment metrics and operational insights.
- **Patient No-Show Prediction:** Estimate the likelihood of a patient missing an appointment.
- **Appointment Analytics:** Analyze appointment trends and no-show patterns.
- **Recovery Management:** Support follow-up and appointment recovery decisions.
- **Data Visualization:** Present insights through interactive charts and dashboards.

---

## 🧠 Machine Learning

The project uses historical appointment information to develop a predictive analytics workflow.

Potential input features include:

- Patient age and gender.
- Appointment lead time.
- Appointment weekday and month.
- SMS notification status.
- Scholarship and selected medical-history indicators.

**Target Variable:** Appointment No-Show (Yes/No).

The prediction workflow is designed for binary classification. Model performance should be evaluated using accuracy, precision, recall, F1-score, and ROC-AUC.

---

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, JavaScript, Vite |
| Backend | Python, FastAPI |
| Machine Learning | Python, Scikit-learn |
| Data Processing | Pandas, NumPy |
| Database | SQLite, SQLAlchemy |
| Visualization | Interactive Dashboard Charts |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |

---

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

---

## ⚙️ Local Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/adithimanoj-debug/Hospital-OPD-Recovery-Engine.git

cd Hospital-OPD-Recovery-Engine
```

### 2. Backend Setup

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r backend/requirements.txt
```

Start the backend:

```bash
python -m uvicorn backend.app.main:app --reload --port 8000
```

Backend URL:

```text
http://localhost:8000
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the frontend:

```bash
npm run dev
```

Open the local frontend URL displayed in your terminal.

---

## ☁️ Deployment

The application is deployed using:

| Service | Platform |
|---|---|
| Frontend | Vercel |
| Backend | Render |

**Live Frontend:**

https://hospital-opd-recovery-frontend-9e24cqj9u-adithi-s-projects1.vercel.app

**Live Backend:**

https://hospital-opd-recovery-engine.onrender.com

---

## 🔐 Data Privacy

Patient-level datasets and local database files are excluded from this public repository.

Use appropriately authorized and de-identified data when testing or training machine learning models.

This project is intended as a healthcare analytics and decision-support demonstration, not a substitute for clinical judgment.

---

## 🌟 Project Objective

To improve outpatient department efficiency by combining machine learning, appointment analytics, and recovery management into a unified decision-support platform.

---

## 👩‍💻 Author

**Adithi Manoj**

GitHub: [@adithimanoj-debug](https://github.com/adithimanoj-debug)

---

*Developed as an AI and Machine Learning healthcare analytics project.*
