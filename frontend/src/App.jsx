
import { useEffect, useState } from "react";
import {
  checkBackend,
  getNeighbourhoods,
  predictNoShow,
} from "./services/api";
import "./App.css";

const initialForm = {
  Age: 35,
  Gender_Encoded: 0,
  Scholarship: 0,
  Hipertension: 0,
  Diabetes: 0,
  Alcoholism: 0,
  Handcap: 0,
  Lead_Time: 15,
  Appointment_Weekday: 2,
  Appointment_Month: 6,
  Appointment_Day: 15,
  Scheduled_Weekday: 1,
  Neighbourhood: "",
};

const menuItems = [
  { id: "dashboard", label: "Dashboard", icon: "▦" },
  { id: "prediction", label: "Patient Prediction", icon: "♙" },
  { id: "analytics", label: "Appointment Analytics", icon: "◷" },
  { id: "recovery", label: "Recovery Management", icon: "✉" },
];

function App() {
  const [activePage, setActivePage] = useState("dashboard");
  const [backendStatus, setBackendStatus] = useState("Checking...");
  const [neighbourhoods, setNeighbourhoods] = useState([]);
  const [form, setForm] = useState(initialForm);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    async function initialize() {
      try {
        await checkBackend();
        setBackendStatus("Connected");

        const names = await getNeighbourhoods();
        setNeighbourhoods(names);

        if (names.length > 0) {
          setForm((previous) => ({
            ...previous,
            Neighbourhood: names.includes("JARDIM DA PENHA")
              ? "JARDIM DA PENHA"
              : names[0],
          }));
        }
      } catch (err) {
        setBackendStatus("Disconnected");
        setError(
          err.response?.data?.detail ||
          "Could not connect to backend."
        );
      }
    }

    initialize();
  }, []);

  const handleChange = (event) => {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: name === "Neighbourhood" ? value : Number(value),
    }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await predictNoShow(form);

      if (response.success) {
        setResult(response.result);
      } else {
        setError("Prediction could not be generated.");
      }
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Prediction failed. Check your backend."
      );
    } finally {
      setLoading(false);
    }
  };

  const Field = ({ label, name, min, max, step = 1 }) => (
    <label className="field">
      <span>{label}</span>
      <input
        type="number"
        name={name}
        min={min}
        max={max}
        step={step}
        value={form[name]}
        onChange={handleChange}
        required
      />
    </label>
  );

  const renderPredictionForm = () => (
    <div className="content-grid">
      <div className="panel">
        <div className="panel-heading">
          <div>
            <h2>Patient No-Show Prediction</h2>
            <p>Enter appointment details to generate a prediction.</p>
          </div>
          <span className="model-tag">RANDOM FOREST</span>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            <Field label="Age" name="Age" min="0" max="120" />
            <Field label="Gender code (0 or 1)" name="Gender_Encoded" min="0" max="1" />
            <Field label="Scholarship (0 or 1)" name="Scholarship" min="0" max="1" />
            <Field label="Hypertension (0 or 1)" name="Hipertension" min="0" max="1" />
            <Field label="Diabetes (0 or 1)" name="Diabetes" min="0" max="1" />
            <Field label="Alcoholism (0 or 1)" name="Alcoholism" min="0" max="1" />
            <Field label="Handicap (0–4)" name="Handcap" min="0" max="4" />
            <Field label="Lead time (days)" name="Lead_Time" min="0" step="any" />
            <Field label="Appointment weekday (0–6)" name="Appointment_Weekday" min="0" max="6" />
            <Field label="Appointment month (1–12)" name="Appointment_Month" min="1" max="12" />
            <Field label="Appointment day (1–31)" name="Appointment_Day" min="1" max="31" />
            <Field label="Scheduled weekday (0–6)" name="Scheduled_Weekday" min="0" max="6" />

            <label className="field full-width">
              <span>Neighbourhood</span>
              <select
                name="Neighbourhood"
                value={form.Neighbourhood}
                onChange={handleChange}
                required
                disabled={neighbourhoods.length === 0}
              >
                <option value="">Select neighbourhood</option>
                {neighbourhoods.map((name) => (
                  <option key={name} value={name}>{name}</option>
                ))}
              </select>
            </label>
          </div>

          <button
            className="predict-button"
            type="submit"
            disabled={
              loading ||
              backendStatus !== "Connected" ||
              neighbourhoods.length === 0
            }
          >
            {loading ? "Generating prediction..." : "Generate Prediction"}
          </button>
        </form>

        {error && <div className="error-message">{error}</div>}
      </div>

      <div className="panel">
        <h2>Prediction Result</h2>
        <p className="section-description">Random Forest model output</p>

        {!result ? (
          <div className="empty-result">
            <div className="empty-icon">◎</div>
            <h3>Awaiting prediction</h3>
            <p>Submit appointment details to see the result.</p>
          </div>
        ) : (
          <div className="prediction-result">
            <div className="probability">
              <strong>
                {(result.no_show_probability * 100).toFixed(2)}%
              </strong>
              <span>No-show probability</span>
            </div>

            <div className="result-row">
              <span>Attendance probability</span>
              <strong>
                {(result.attendance_probability * 100).toFixed(2)}%
              </strong>
            </div>

            <div className="result-row">
              <span>Risk level</span>
              <strong className={`risk ${result.risk_level.toLowerCase()}`}>
                {result.risk_level}
              </strong>
            </div>

            <div className="prediction-label">{result.prediction}</div>

            <p className="disclaimer">
              This is a model estimate, not a guarantee.
              Use it as decision support.
            </p>
          </div>
        )}
      </div>
    </div>
  );

  const renderDashboard = () => (
    <>
      <section className="welcome">
        <div>
          <p className="eyebrow">OPERATIONAL OVERVIEW</p>
          <h2>Welcome to OPD Recovery Engine</h2>
          <p>
            Predict appointment no-shows and support better
            appointment follow-up decisions.
          </p>
        </div>
        <div className="welcome-symbol">✚</div>
      </section>

      <section className="stats-grid">
        <div className="stat-card">
          <p>Dataset Appointments</p>
          <h2>110,521</h2>
          <span>Historical dataset records</span>
        </div>
        <div className="stat-card">
          <p>Historical No-Shows</p>
          <h2>22,314</h2>
          <span>20.19% of appointments</span>
        </div>
        <div className="stat-card">
          <p>Historical Attendance</p>
          <h2>88,207</h2>
          <span>79.81% of appointments</span>
        </div>
        <div className="stat-card">
          <p>Prediction Model</p>
          <h2 className="model-name">Random Forest</h2>
          <span>15 decision trees</span>
        </div>
      </section>

      <div className="panel">
        <h2>Quick Actions</h2>
        <p className="section-description">
          Select a module to continue working.
        </p>
        <div className="quick-actions">
          <button onClick={() => setActivePage("prediction")}>
            Patient Prediction
          </button>
          <button onClick={() => setActivePage("analytics")}>
            View Analytics
          </button>
          <button onClick={() => setActivePage("recovery")}>
            Recovery Management
          </button>
        </div>
      </div>
    </>
  );

  const renderAnalytics = () => (
    <>
      <div className="panel">
        <h2>Appointment Analytics</h2>
        <p className="section-description">
          Historical appointment distribution from your 110,521-record dataset.
        </p>

        <div className="stats-grid analytics-stats">
          <div className="stat-card">
            <p>Total Appointments</p>
            <h2>110,521</h2>
          </div>
          <div className="stat-card">
            <p>Attended</p>
            <h2>88,207</h2>
          </div>
          <div className="stat-card">
            <p>No-Shows</p>
            <h2>22,314</h2>
          </div>
          <div className="stat-card">
            <p>No-Show Rate</p>
            <h2>20.19%</h2>
          </div>
        </div>

        <h3>Attendance distribution</h3>

        <div className="analytics-bar">
          <div className="bar-attended" style={{ width: "79.81%" }} />
          <div className="bar-noshow" style={{ width: "20.19%" }} />
        </div>

        <div className="legend">
          <span>🟢 Attended — 79.81%</span>
          <span>🔴 No-show — 20.19%</span>
        </div>
      </div>

      <div className="panel">
        <h3>Dataset interpretation</h3>
        <p>
          Approximately one in five appointments in this dataset
          resulted in a no-show. This historical distribution
          provides a baseline for evaluating the prediction model.
        </p>
        <p className="disclaimer">
          These are dataset-level historical statistics, not live
          hospital operational metrics.
        </p>
      </div>
    </>
  );

  const renderRecovery = () => (
    <div className="panel">
      <h2>Recovery Management</h2>
      <p className="section-description">
        Follow-up recommendations based on the latest ML prediction.
      </p>

      {!result ? (
        <div className="empty-result">
          <div className="empty-icon">✉</div>
          <h3>No prediction available</h3>
          <p>
            Generate a patient prediction first to receive a
            risk-based follow-up recommendation.
          </p>
          <button
            className="predict-button"
            onClick={() => setActivePage("prediction")}
          >
            Go to Patient Prediction
          </button>
        </div>
      ) : (
        <>
          <div className="recovery-summary">
            <h3>Latest prediction: {result.risk_level} risk</h3>
            <p>
              Estimated no-show probability:{" "}
              {(result.no_show_probability * 100).toFixed(2)}%
            </p>
          </div>

          <h3>Suggested follow-up action</h3>

          {result.risk_level === "High" ? (
            <div className="recommendation high-recommendation">
              <h3>Priority follow-up</h3>
              <ul>
                <li>Consider a staff-reviewed reminder call.</li>
                <li>Confirm whether the patient plans to attend.</li>
                <li>Offer rescheduling information if needed.</li>
              </ul>
            </div>
          ) : result.risk_level === "Moderate" ? (
            <div className="recommendation moderate-recommendation">
              <h3>Standard follow-up</h3>
              <ul>
                <li>Consider sending an appointment reminder.</li>
                <li>Provide appointment date and time details.</li>
                <li>Offer a way to confirm or reschedule.</li>
              </ul>
            </div>
          ) : (
            <div className="recommendation low-recommendation">
              <h3>Routine follow-up</h3>
              <ul>
                <li>Continue the standard reminder process.</li>
                <li>Keep appointment details accessible.</li>
                <li>Allow the patient to request rescheduling.</li>
              </ul>
            </div>
          )}

          <p className="disclaimer">
            These are suggestions only. No SMS, WhatsApp message,
            phone call, or appointment change is performed automatically.
            Staff should review recommendations before contacting patients.
          </p>
        </>
      )}
    </div>
  );

  const pageTitles = {
    dashboard: "Hospital OPD Dashboard",
    prediction: "Patient Prediction",
    analytics: "Appointment Analytics",
    recovery: "Recovery Management",
  };

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">+</div>
          <div>
            <h2>OPD Recovery</h2>
            <p>Hospital Intelligence</p>
          </div>
        </div>

        <nav>
          {menuItems.map((item) => (
            <button
              key={item.id}
              className={`nav-item ${activePage === item.id ? "active" : ""}`}
              onClick={() => {
                setActivePage(item.id);
                setError("");
              }}
            >
              {item.icon} {item.label}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <span className={`status-dot ${backendStatus === "Connected" ? "online" : ""}`} />
          Backend: {backendStatus}
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <h1>{pageTitles[activePage]}</h1>
            <p>Hospital appointment intelligence and recovery system</p>
          </div>
          <div className="backend-badge">
            <span className={`status-dot ${backendStatus === "Connected" ? "online" : ""}`} />
            {backendStatus}
          </div>
        </header>

        {activePage === "dashboard" && renderDashboard()}
        {activePage === "prediction" && renderPredictionForm()}
        {activePage === "analytics" && renderAnalytics()}
        {activePage === "recovery" && renderRecovery()}

        <footer>
          Hospital OPD Queue & No-Show Recovery Engine
          <span>React · FastAPI · Random Forest</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
