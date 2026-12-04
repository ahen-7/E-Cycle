import { useEffect, useState } from "react";
import "./App.css";
import API from "./api";
import ComponentExplorer from "./components/ComponentExplorer";
import ComponentExchange from "./components/ComponentExchange";
import CommunityRecovery from "./components/CommunityRecovery";
import EWasteGuide from "./components/EWasteGuide";
import PrivacyChecklist from "./components/PrivacyChecklist";
import TutorialExplorer from "./components/TutorialExplorer";

const features = [
  { id: 1, icon: "▣", name: "My Devices", description: "Manage your unused and damaged electronics.", color: "green" },
  { id: 2, icon: "⌕", name: "Recovery Intelligence", description: "Explore device condition and component recovery potential.", color: "blue" },
  { id: 3, icon: "↻", name: "Second-Life Explorer", description: "Discover creative reuse ideas and DIY tutorials.", color: "purple" },
  { id: 4, icon: "♢", name: "Data Privacy", description: "Prepare your devices for secure handover.", color: "orange" },
  { id: 5, icon: "◇", name: "Component Exchange", description: "List, discover and match reusable components.", color: "teal" },
  { id: 6, icon: "♻", name: "E-Waste Guide", description: "Classify electronics and understand safe handling.", color: "green" },
  { id: 7, icon: "◎", name: "Community Recovery", description: "Discover collection drives and track contributions.", color: "blue" }
];

const emptyForm = {
  device_type: "smartphone",
  brand: "",
  model: "",
  age_years: "",
  condition: "damaged",
  status: "repairable",
  notes: ""
};

function App() {
  const [backendStatus, setBackendStatus] = useState("Checking");
  const [activePage, setActivePage] = useState("Overview");
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState(emptyForm);
  const [editingId, setEditingId] = useState(null);
  const [message, setMessage] = useState("");
  // Feature 2: Recovery Intelligence assessment
  const [assessmentDeviceType, setAssessmentDeviceType] = useState("laptop");
  const [assessmentSymptoms, setAssessmentSymptoms] = useState("");
  const [assessmentResult, setAssessmentResult] = useState(null);
  const [assessmentLoading, setAssessmentLoading] = useState(false);
  const [assessmentError, setAssessmentError] = useState("");

  async function loadDevices() {
    try {
      setLoading(true);
      const response = await fetch(`${API}/devices`);
      if (!response.ok) throw new Error("Could not load devices");
      const data = await response.json();
      setDevices(data);
    } catch (error) {
      setMessage("Unable to load devices. Check your backend.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetch(`${API}/health`)
      .then(response => {
        if (!response.ok) throw new Error("Backend unavailable");
        return response.json();
      })
      .then(data => setBackendStatus(data.status))
      .catch(() => setBackendStatus("Disconnected"));

    loadDevices();
  }, []);

  const runAssessment = async (event) => {
  event.preventDefault();

  setAssessmentLoading(true);
  setAssessmentError("");
  setAssessmentResult(null);

  try {
    const response = await fetch(`${API}/assess`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        device_type: assessmentDeviceType,
        symptoms: assessmentSymptoms,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        typeof data.detail === "string"
          ? data.detail
          : "Assessment failed. Please try again."
      );
    }

    setAssessmentResult(data);
  } catch (error) {
    setAssessmentError(error.message);
  } finally {
    setAssessmentLoading(false);
  }
};

  const openFeature = (feature) => {
    setActivePage(feature.name);
    setMessage("");
    if (feature.id === 1) loadDevices();
  };

  function handleInputChange(event) {
    const { name, value } = event.target;
    setFormData(previous => ({ ...previous, [name]: value }));
  }

  function startAdd() {
    setEditingId(null);
    setFormData(emptyForm);
    setMessage("");
    setShowForm(true);
  }

  function startEdit(device) {
    setEditingId(device.id);
    setFormData({
      device_type: device.device_type,
      brand: device.brand,
      model: device.model,
      age_years: device.age_years,
      condition: device.condition,
      status: device.status,
      notes: device.notes || ""
    });
    setMessage("");
    setShowForm(true);
  }

  async function saveDevice(event) {
    event.preventDefault();
    setMessage("");

    const payload = {
      ...formData,
      age_years: Number(formData.age_years)
    };

    try {
      const url = editingId
        ? `${API}/devices/${editingId}`
        : `${API}/devices`;

      const response = await fetch(url, {
        method: editingId ? "PUT" : "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      if (!response.ok) {
        throw new Error("Could not save device");
      }

      setShowForm(false);
      setEditingId(null);
      setFormData(emptyForm);
      setMessage(editingId ? "Device updated successfully!" : "Device added successfully!");
      await loadDevices();
    } catch (error) {
      setMessage("Something went wrong. Please check the backend.");
    }
  }

  async function deleteDevice(id) {
    if (!window.confirm("Are you sure you want to delete this device?")) return;

    try {
      const response = await fetch(`${API}/devices/${id}`, {
        method: "DELETE"
      });

      if (!response.ok) throw new Error("Delete failed");

      setMessage("Device deleted successfully.");
      await loadDevices();
    } catch (error) {
      setMessage("Could not delete device.");
    }
  }

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">♻</div>
          <div>
            <h2>E-CYCLE</h2>
            <span>RECOVERY PLATFORM</span>
          </div>
        </div>

        <p className="nav-heading">WORKSPACE</p>

        <button
          className={`nav-item ${activePage === "Overview" ? "active" : ""}`}
          onClick={() => setActivePage("Overview")}
        >
          <span>▦</span> Overview
        </button>

        <p className="nav-heading">RECOVERY TOOLS</p>

        {features.map(feature => (
          <button
            key={feature.id}
            className={`nav-item ${activePage === feature.name ? "active" : ""}`}
            onClick={() => openFeature(feature)}
          >
            <span>{feature.icon}</span>
            {feature.name}
          </button>
        ))}

        <div className="sidebar-bottom">
          <div className="connection">
            <span className={`status-dot ${backendStatus === "healthy" ? "online" : ""}`}></span>
            <div>
              <strong>Backend</strong>
              <small>{backendStatus}</small>
            </div>
          </div>
          <p>E-CYCLE Prototype · 2026</p>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace /</span>
            <strong>{activePage}</strong>
          </div>
          <div className="topbar-right">
            <span className="prototype-label">PROTOTYPE</span>
            <div className="profile">EC</div>
          </div>
        </header>

        {activePage === "Overview" && (
          <>
            <section className="welcome-section">
              <div>
                <span className="eyebrow">YOUR SUSTAINABILITY WORKSPACE</span>
                <h1>Give your electronics<br />a <span>second life.</span></h1>
                <p>
                  Understand your devices, discover recovery opportunities
                  and take meaningful action towards responsible e-waste management.
                </p>
                <button className="primary-button" onClick={() => setActivePage("My Devices")}>
                  Explore My Devices <span>→</span>
                </button>
              </div>
              <div className="welcome-art">
                <div className="art-circle">♻</div>
                <span className="art-caption">RETHINK · RECOVER · REUSE</span>
              </div>
            </section>

            <section className="stats-grid">
              <div className="stat-card">
                <span className="stat-icon">▣</span>
                <p>Registered Devices</p>
                <h2>{devices.length}</h2>
                <small>Devices in your inventory</small>
              </div>
              <div className="stat-card">
                <span className="stat-icon">⌕</span>
                <p>Recovery Assessments</p>
                <h2>0</h2>
                <small>Assessments completed</small>
              </div>
              <div className="stat-card">
                <span className="stat-icon">◇</span>
                <p>Component Listings</p>
                <h2>0</h2>
                <small>Reusable parts listed</small>
              </div>
              <div className="stat-card">
                <span className="stat-icon">◎</span>
                <p>Community Activities</p>
                <h2>0</h2>
                <small>Your participation</small>
              </div>
            </section>

            <section className="features-section">
              <div className="section-heading">
                <div>
                  <span className="eyebrow">EXPLORE THE PLATFORM</span>
                  <h2>Your recovery toolkit</h2>
                  <p>Seven connected modules. One responsible recovery journey.</p>
                </div>
                <span className="module-count">07 MODULES</span>
              </div>

              <div className="feature-grid">
                {features.map(feature => (
                  <button
                    className="feature-card"
                    key={feature.id}
                    onClick={() => openFeature(feature)}
                  >
                    <div className={`feature-icon ${feature.color}`}>{feature.icon}</div>
                    <span className="feature-number">FEATURE 0{feature.id}</span>
                    <h3>{feature.name}</h3>
                    <p>{feature.description}</p>
                    <span className="card-link">Explore module →</span>
                  </button>
                ))}
              </div>
            </section>
          </>
        )}

        {activePage === "My Devices" && (
          <section className="inventory-page">
            <div className="inventory-heading">
              <div>
                <span className="eyebrow">FEATURE 01 · PERSONAL INVENTORY</span>
                <h1>My Devices</h1>
                <p>Keep track of unused and damaged electronics at home.</p>
              </div>
              <button className="primary-button" onClick={startAdd}>
                + Add Device
              </button>
            </div>

            {message && <div className="inventory-message">{message}</div>}

            {showForm && (
              <form className="device-form" onSubmit={saveDevice}>
                <h2>{editingId ? "Edit Device" : "Register a New Device"}</h2>

                <div className="device-form-grid">
                  <label>
                    Device type
                    <select name="device_type" value={formData.device_type} onChange={handleInputChange}>
                      <option value="smartphone">Smartphone</option>
                      <option value="laptop">Laptop</option>
                      <option value="charger">Charger</option>
                      <option value="cable">Cable</option>
                      <option value="other">Other electronics</option>
                    </select>
                  </label>

                  <label>
                    Brand
                    <input name="brand" value={formData.brand} onChange={handleInputChange} placeholder="e.g. Samsung" required />
                  </label>

                  <label>
                    Model
                    <input name="model" value={formData.model} onChange={handleInputChange} placeholder="e.g. Galaxy M32" required />
                  </label>

                  <label>
                    Age (years)
                    <input name="age_years" type="number" min="0" step="0.1" value={formData.age_years} onChange={handleInputChange} placeholder="e.g. 3" required />
                  </label>

                  <label>
                    Condition
                    <select name="condition" value={formData.condition} onChange={handleInputChange}>
                      <option value="working">Working</option>
                      <option value="damaged">Damaged</option>
                      <option value="not_working">Not working</option>
                      <option value="unknown">Unknown</option>
                    </select>
                  </label>

                  <label>
                    Current status
                    <select name="status" value={formData.status} onChange={handleInputChange}>
                      <option value="unused">Unused</option>
                      <option value="damaged">Damaged</option>
                      <option value="repairable">Repairable</option>
                      <option value="beyond_repair">Beyond repair</option>
                    </select>
                  </label>
                </div>

                <label className="notes-field">
                  Notes
                  <textarea name="notes" value={formData.notes} onChange={handleInputChange} placeholder="Describe the device or its issue..." />
                </label>

                <div className="form-actions">
                  <button type="submit" className="primary-button">
                    {editingId ? "Save Changes" : "Register Device"}
                  </button>
                  <button type="button" className="secondary-button" onClick={() => setShowForm(false)}>
                    Cancel
                  </button>
                </div>
              </form>
            )}

            <div className="inventory-summary">
              <div>
                <strong>{devices.length}</strong>
                <span>Registered devices</span>
              </div>
              <div>
                <strong>{devices.filter(d => d.status === "repairable").length}</strong>
                <span>Marked repairable</span>
              </div>
              <div>
                <strong>{devices.filter(d => d.status === "beyond_repair").length}</strong>
                <span>Beyond repair</span>
              </div>
            </div>

            <div className="device-list-heading">
              <h2>Your Inventory</h2>
              <span>{devices.length} devices</span>
            </div>

            {loading ? (
              <p>Loading your devices...</p>
            ) : devices.length === 0 ? (
              <div className="empty-inventory">
                <span>▣</span>
                <h3>No devices registered yet</h3>
                <p>Add your first unused or damaged electronic device.</p>
                <button className="primary-button" onClick={startAdd}>+ Add Your First Device</button>
              </div>
            ) : (
              <div className="device-grid">
                {devices.map(device => (
                  <article className="device-card" key={device.id}>
                    <div className="device-card-top">
                      <span className="device-symbol">
                        {device.device_type === "laptop" ? "▱" : "▣"}
                      </span>
                      <span className="device-id">DEVICE #{device.id}</span>
                    </div>
                    <h3>{device.brand} {device.model}</h3>
                    <p className="device-type">{device.device_type}</p>
                    <div className="device-details">
                      <p><span>Age</span><strong>{device.age_years} years</strong></p>
                      <p><span>Condition</span><strong>{device.condition}</strong></p>
                      <p><span>Status</span><strong>{device.status.replaceAll("_", " ")}</strong></p>
                    </div>
                    {device.notes && <p className="device-notes">{device.notes}</p>}
                    <div className="device-actions">
                      <button className="secondary-button" onClick={() => startEdit(device)}>Edit</button>
                      <button className="delete-button" onClick={() => deleteDevice(device.id)}>Delete</button>
                    </div>
                  </article>
                ))}
              </div>
            )}
          </section>
        )}

        
       
{activePage === "Recovery Intelligence" && (
  <section className="recovery-page">
    <div className="assessment-panel">
      <span className="eyebrow">FEATURE 2 · RECOVERY INTELLIGENCE</span>
      <h1>Understand your device</h1>
      <p>
        Describe the problem with your device. E-CYCLE will assess
        possible fault areas and identify components worth inspecting.
      </p>

      
<form onSubmit={runAssessment} className="assessment-form">
  <div className="form-field">
    <label htmlFor="assessment-device">Device type</label>
    <select
      id="assessment-device"
      value={assessmentDeviceType}
      onChange={(e) => {
        setAssessmentDeviceType(e.target.value);
        setAssessmentResult(null);
      }}
    >
      <option value="laptop">Laptop</option>
      <option value="mobile">Mobile phone</option>
    </select>
  </div>

  <div className="form-field">
    <label htmlFor="assessment-symptoms">Describe the problem</label>
    <textarea
      id="assessment-symptoms"
      value={assessmentSymptoms}
      onChange={(e) => setAssessmentSymptoms(e.target.value)}
      placeholder="Example: My laptop is running very slowly..."
      minLength={5}
      maxLength={2000}
      required
      rows={4}
    />
  </div>

  <button
    type="submit"
    className="primary-button"
    disabled={assessmentLoading}
  >
    {assessmentLoading ? "Assessing device..." : "Assess My Device"}
  </button>
</form>

      {assessmentError && (
        <p className="assessment-error">{assessmentError}</p>
      )}

      
    
{assessmentResult && (
  <div className="assessment-results">
    {/*
      Use the detailed response generated by the backend.
      Keep the original assessment fields as fallbacks.
    */}
    {(() => {
      const detail = assessmentResult.detailed_response || {};
      const fault = detail.predicted_fault || {};
      const evidence = detail.supporting_evidence || {};
      const components =
        detail.component_insights?.components ||
        assessmentResult.component_assessment?.possible_components ||
        [];
      const pathways =
        detail.recovery_insights?.available_pathways ||
        assessmentResult.recovery_pathways ||
        [];
      const warnings =
        detail.safety_assessment?.warnings ||
        assessmentResult.safety?.safety_warnings ||
        [];
      const nextSteps = detail.recommended_next_steps || [];

      return (
        <>
          <span className="eyebrow">YOUR DEVICE RECOVERY REPORT</span>
          <h2>What we found</h2>

          <div className="report-intro">
            <h3>{detail.problem_overview?.title || "Understanding your device's condition"}</h3>

            <p>
              You reported:{" "}
              <strong>{assessmentResult.reported_symptoms}</strong>
            </p>

            <p>
              <strong>Possible problem area: </strong>
              {fault.category ||
                assessmentResult.ml_assessment?.predicted_fault_category ||
                "Not clearly identified"}
            </p>

            <p>
              {detail.problem_overview?.explanation ||
                "This is an initial assessment based on the symptoms you provided."}
            </p>

            <p>
              This assessment does not confirm that a particular component
              is faulty. Physical inspection may still be necessary.
            </p>
          </div>

          <div className="report-section">
            <h3>1. Assessment status</h3>

            <p>
              {assessmentResult.decision_status === "safety_restricted"
                ? "A safety concern has been detected. Do not continue ordinary repair, DIY or component recovery activities until the hazard has been appropriately assessed."
                : "Your device can proceed to further checks. The predicted problem areas and suggested components still need inspection."}
            </p>
          </div>

          <div className="report-section">
            <h3>2. What could be causing the problem?</h3>

            {fault.possible_causes?.length > 0 ? (
              <ul>
                {fault.possible_causes.map((cause, index) => (
                  <li key={index}>{cause}</li>
                ))}
              </ul>
            ) : (
              <p>
                The current knowledge base does not contain specific
                possible causes for this prediction.
              </p>
            )}

            {fault.observable_indicators?.length > 0 && (
              <>
                <h4>Signs worth checking</h4>
                <ul>
                  {fault.observable_indicators.map((indicator, index) => (
                    <li key={index}>{indicator}</li>
                  ))}
                </ul>
              </>
            )}
          </div>

          <div className="report-section">
            <h3>3. Evidence behind the assessment</h3>

            <p>
              {evidence.summary ||
                "The system used the reported symptoms and its training data to generate this preliminary assessment."}
            </p>

            {evidence.similar_cases?.length > 0 && (
              <>
                <h4>Similar historical cases</h4>
                <p>
                  These are examples from the training dataset. They
                  provide context, not proof of your device's fault.
                </p>

                {evidence.similar_cases.map((item, index) => (
                  <div className="suggested-component" key={index}>
                    <h4>Example {index + 1}</h4>
                    <p>
                      <strong>Reported problem: </strong>
                      {item.problem_description ||
                        item.problem ||
                        item.symptoms ||
                        item.description ||
                        "Historical symptom description"}
                    </p>
                    <p>
                      <strong>Recorded category: </strong>
                      {item.fault_category || "Not available"}
                    </p>
                  </div>
                ))}
              </>
            )}

            {detail.alternative_possibilities?.length > 0 && (
              <>
                <h4>Other possibilities considered</h4>
                <ul>
                  {detail.alternative_possibilities.map((item, index) => (
                    <li key={index}>
                      <strong>{item.category}: </strong>
                      {item.explanation}
                    </li>
                  ))}
                </ul>
              </>
            )}

            <p>
              <strong>Important: </strong>
              {evidence.interpretation_note ||
                assessmentResult.ml_assessment?.score_note ||
                "Historical text similarity does not establish a confirmed diagnosis."}
            </p>
          </div>

          {warnings.length > 0 && (
            <div className="safety-warning">
              <h3>Important safety instructions</h3>
              <p>
                Read these instructions before handling your device.
              </p>

              {warnings.map((warning, index) => (
                <div key={index}>
                  <h4>{warning.title || warning.rule_id || "Safety warning"}</h4>
                  {warning.action && <p>{warning.action}</p>}
                  {warning.instructions && (
                    <p>{warning.instructions}</p>
                  )}
                  {warning.message && <p>{warning.message}</p>}
                </div>
              ))}
            </div>
          )}

          <div className="report-section">
            <h3>4. Components worth checking</h3>
            <p>
              These components are suggested because they are associated
              with the predicted problem category. They have not been
              physically tested or confirmed as working.
            </p>

            {components.length > 0 ? (
              components.map((component) => (
                <div className="suggested-component" key={component.id}>
                  <h4>{component.name}</h4>

                  <span className="component-status">
                    AI-suggested · Not physically verified
                  </span>

                  <p>
                    <strong>What it does: </strong>
                    {component.function}
                  </p>

                  <p>
                    <strong>Why it is relevant: </strong>
                    {component.why_relevant ||
                      "This component is associated with the predicted problem category in the knowledge base."}
                  </p>

                  <p>
                    <strong>Reuse possibility: </strong>
                    {component.reuse_potential}
                  </p>

                  {component.inspection_checks?.length > 0 && (
                    <>
                      <h4>What needs inspection?</h4>
                      <ul>
                        {component.inspection_checks.map((check, index) => (
                          <li key={index}>{check}</li>
                        ))}
                      </ul>
                    </>
                  )}

                  {component.reuse_routes?.length > 0 && (
                    <>
                      <h4>Possible reuse routes</h4>
                      <ul>
                        {component.reuse_routes.map((route, index) => (
                          <li key={index}>
                            {typeof route === "string"
                              ? route
                              : route.description || route.title || JSON.stringify(route)}
                          </li>
                        ))}
                      </ul>
                    </>
                  )}

                  {component.disposal_route && (
                    <p>
                      <strong>If unsuitable for reuse: </strong>
                      {component.disposal_route}
                    </p>
                  )}

                  {component.safety_level && (
                    <p>
                      <strong>Safety level: </strong>
                      {component.safety_level}
                    </p>
                  )}
                </div>
              ))
            ) : (
              <p>
                No components are currently recommended for recovery.
                Follow the safety instructions and arrange appropriate
                inspection first.
              </p>
            )}

            {detail.component_insights?.notice && (
              <p>{detail.component_insights.notice}</p>
            )}
          </div>

          <div className="report-section">
            <h3>5. Your next steps</h3>
            <p>
              Follow the guidance below before deciding what to do
              with your device.
            </p>

            {nextSteps.length > 0 ? (
              <ol className="next-action-list">
                {nextSteps.map((step, index) => (
                  <li key={index}>
                    <strong>{step.title}</strong>

                    {step.description && <p>{step.description}</p>}
                    {step.action && <p>{step.action}</p>}

                    {step.instructions && <p>{step.instructions}</p>}

                    {step.actions?.length > 0 && (
                      <ul>
                        {step.actions.map((action, actionIndex) => (
                          <li key={actionIndex}>{action}</li>
                        ))}
                      </ul>
                    )}
                  </li>
                ))}
              </ol>
            ) : (
              <ol className="next-action-list">
                {(assessmentResult.next_actions || []).map((action, index) => (
                  <li key={index}>{action}</li>
                ))}
              </ol>
            )}
          </div>

          <div className="report-section">
            <h3>6. Possible recovery pathways</h3>
            <p>
              Depending on inspection results, your device may have
              one or more possible next lives.
            </p>

            {pathways.length > 0 ? (
              pathways.map((pathway, index) => (
                <div className="suggested-component" key={index}>
                  <h4>{pathway.title || pathway.name || "Recovery option"}</h4>
                  <p>
                    {pathway.description ||
                      pathway.explanation ||
                      "Further details will be available after inspection."}
                  </p>
                </div>
              ))
            ) : (
              <p>
                No normal recovery pathways are recommended at this stage.
                This does not rule out professional assessment or
                appropriate hazardous-waste handling.
              </p>
            )}

            {detail.recovery_insights?.summary && (
              <p>{detail.recovery_insights.summary}</p>
            )}
          </div>

          {detail.what_remains_uncertain && (
            <div className="report-section">
              <h3>7. What remains uncertain?</h3>
              <p>{detail.what_remains_uncertain}</p>
            </div>
          )}

          <div className="assessment-notice">
            <h3>Before you make a decision</h3>
            <p>
              E-CYCLE provides AI-assisted guidance to help you understand
              your device. It cannot physically test components or guarantee
              that a repair or reuse option will work. Seek qualified help
              when needed.
            </p>

            {assessmentResult.assessment_notice && (
              <p>{assessmentResult.assessment_notice}</p>
            )}

            {detail.assessment_limitations?.length > 0 && (
              <>
                <h4>Assessment limitations</h4>
                <ul>
                  {detail.assessment_limitations.map((item, index) => (
                    <li key={index}>{item}</li>
                  ))}
                </ul>
              </>
            )}
          </div>
        </>
      );
    })()}
  </div>
)}

    </div>
    <ComponentExplorer
      key={assessmentDeviceType}
      deviceType={assessmentDeviceType}
      suggestedComponents={
        assessmentResult?.component_assessment?.possible_components?.map(
          (component) => component.id
        ) || []
      }
    />
  </section>
)}


        {activePage === "Second-Life Explorer" && <TutorialExplorer />}
        {activePage === "Data Privacy" && <PrivacyChecklist />}
        {activePage === "Component Exchange" && <ComponentExchange />}
        {activePage === "Community Recovery" && <CommunityRecovery />}
        {activePage === "E-Waste Guide" && (
          <EWasteGuide onOpenPrivacy={() => setActivePage("Data Privacy")} />
        )}

        {activePage !== "Overview" &&
          activePage !== "My Devices" &&
          activePage !== "Recovery Intelligence" &&
          activePage !== "Second-Life Explorer" &&
          activePage !== "Data Privacy" &&
          activePage !== "Component Exchange" &&
          activePage !== "Community Recovery" &&
          activePage !== "E-Waste Guide" && (
            <section className="module-placeholder">
              <span className="eyebrow">E-CYCLE MODULE</span>
              <h1>{activePage}</h1>
              <p>
                This module is part of the E-CYCLE platform.
                Its working functionality will be developed in the next stages.
              </p>
              <button
                className="primary-button"
                onClick={() => setActivePage("Overview")}
              >
                ← Back to Overview
              </button>
            </section>
          )}

        <footer>
          <span>E-CYCLE — Understand. Recover. Reuse. Recycle.</span>
          <span>Building a circular electronics future.</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
