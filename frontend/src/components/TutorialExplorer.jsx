import { useState } from "react";
import API from "../api";
import "./TutorialExplorer.css";

const pathways = [
  {
    value: "repair",
    label: "Repair",
    description: "Start with safe, non-invasive checks and know when to stop."
  },
  {
    value: "repurpose",
    label: "Repurpose",
    description: "Find a second use for a functional device."
  },
  {
    value: "component reuse",
    label: "Component recovery",
    description: "Explore compatible reuse or professional recovery options."
  },
  {
    value: "recycling",
    label: "Responsible recycling",
    description: "Prepare a device for an appropriate local e-waste handover."
  }
];

function TutorialList({ items, emptyLabel }) {
  if (!Array.isArray(items) || items.length === 0) {
    return <p className="tutorial-not-specified">{emptyLabel}</p>;
  }

  return (
    <ul>
      {items.map((item, index) => (
        <li key={`${index}-${item}`}>{item}</li>
      ))}
    </ul>
  );
}

function TutorialSteps({ steps }) {
  if (!Array.isArray(steps) || steps.length === 0) {
    return <p className="tutorial-not-specified">No steps provided.</p>;
  }

  return (
    <ol className="tutorial-steps">
      {steps.map((step, index) => {
        const stepTitle = typeof step === "object" ? step.title : null;
        const instructions =
          typeof step === "string" ? step : step.instructions;

        return (
          <li key={step.step_number || index}>
            {stepTitle && <h4>{stepTitle}</h4>}
            <p>{instructions}</p>
            {step.completion_criteria && (
              <p className="tutorial-completion">
                <strong>Completion:</strong> {step.completion_criteria}
              </p>
            )}
          </li>
        );
      })}
    </ol>
  );
}

export default function TutorialExplorer() {
  const [deviceType, setDeviceType] = useState("mobile");
  const [skillLevel, setSkillLevel] = useState("beginner");
  const [intendedOutcome, setIntendedOutcome] = useState("");
  const [tutorials, setTutorials] = useState([]);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [hasSearched, setHasSearched] = useState(false);
  const [expandedTutorial, setExpandedTutorial] = useState(null);

  async function findTutorials(event) {
    event.preventDefault();
    if (!intendedOutcome) return;
    setLoading(true);
    setError("");
    setMessage("");
    setHasSearched(true);
    setExpandedTutorial(null);

    const requestBody = {
      device_type: deviceType,
      intended_outcome: intendedOutcome
    };
    if (intendedOutcome !== "recycling") {
      requestBody.skill_level = skillLevel;
    }

    try {
      const response = await fetch(`${API}/tutorials/recommend`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(requestBody)
      });

      let data = {};
      try {
        data = await response.json();
      } catch {
        data = {};
      }

      if (!response.ok) {
        const detail = data.detail;
        const detailMessage = Array.isArray(detail)
          ? detail.map((item) => item.msg).join(", ")
          : detail;
        throw new Error(
          detailMessage || "Could not load tutorials. Please try again."
        );
      }

      setTutorials(Array.isArray(data.tutorials) ? data.tutorials : []);
      setMessage(data.message || "Tutorial recommendations are ready.");
    } catch (requestError) {
      setTutorials([]);
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not load tutorials. Check your connection and try again."
      );
    } finally {
      setLoading(false);
    }
  }

  function toggleTutorial(tutorialKey) {
    setExpandedTutorial((current) =>
      current === tutorialKey ? null : tutorialKey
    );
  }

  return (
    <section className="tutorial-explorer">
      <header className="tutorial-heading">
        <div>
          <span className="explorer-eyebrow">SECOND-LIFE EXPLORER</span>
          <h1>Second-life &amp; recovery pathways</h1>
          <p>
            Find practical next steps for repair, reuse, component recovery or
            responsible recycling.
          </p>
        </div>
      </header>

      <form className="tutorial-filter-panel" onSubmit={findTutorials}>
        <label>
          Device
          <select
            value={deviceType}
            onChange={(event) => {
              setDeviceType(event.target.value);
              setIntendedOutcome("");
              setTutorials([]);
              setMessage("");
              setError("");
              setHasSearched(false);
              setExpandedTutorial(null);
            }}
          >
            <option value="mobile">Mobile</option>
            <option value="laptop">Laptop</option>
          </select>
        </label>
      </form>

      <section className="tutorial-pathways" aria-labelledby="tutorial-pathway-heading">
        <div>
          <h2 id="tutorial-pathway-heading">Choose a recovery pathway</h2>
          <p>Select one pathway to see guidance for your device.</p>
        </div>
        <div className="tutorial-pathway-grid">
          {pathways.map((pathway) => (
            <button
              type="button"
              key={pathway.value}
              className={`tutorial-pathway-card${intendedOutcome === pathway.value ? " is-selected" : ""}`}
              aria-pressed={intendedOutcome === pathway.value}
              onClick={() => {
                setIntendedOutcome(pathway.value);
                setTutorials([]);
                setMessage("");
                setError("");
                setHasSearched(false);
                setExpandedTutorial(null);
              }}
            >
              <span>{pathway.label}</span>
              <small>{pathway.description}</small>
            </button>
          ))}
        </div>
      </section>

      {intendedOutcome && (
        <form className="tutorial-filter-panel tutorial-refine-panel" onSubmit={findTutorials}>
          {intendedOutcome !== "recycling" && (
            <label>
              Skill level
              <select
                value={skillLevel}
                onChange={(event) => setSkillLevel(event.target.value)}
              >
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>
            </label>
          )}
          <button className="primary-button tutorial-submit" disabled={loading}>
            {loading ? "Finding guidance..." : "Show recommendations"}
          </button>
        </form>
      )}

      {error && (
        <p className="tutorial-state tutorial-error" role="alert">
          {error}
        </p>
      )}

      {loading && (
        <p className="tutorial-state" role="status">
          Loading recommendations...
        </p>
      )}

      {!loading && !error && message && (
        <p className="tutorial-state tutorial-message" aria-live="polite">
          {message}
        </p>
      )}

      {!loading && !error && hasSearched && tutorials.length === 0 && (
        <div className="tutorial-empty">
          <span aria-hidden="true">◎</span>
          <h2>No tutorials found</h2>
          <p>
            Try another device or pathway to see the available guidance.
          </p>
        </div>
      )}

      {!loading && !error && !hasSearched && (
        <div className="tutorial-empty">
          <span aria-hidden="true">↻</span>
          <h2>Ready to explore?</h2>
          <p>Choose a device and one of the four pathways above.</p>
        </div>
      )}

      {!loading && !error && tutorials.length > 0 && (
        <div className="tutorial-grid">
          {tutorials.map((tutorial, index) => {
            const tutorialKey =
              tutorial.tutorial_id || tutorial.id || `tutorial-${index}`;
            const detailsId = `tutorial-details-${index}`;
            const expanded = expandedTutorial === tutorialKey;
            const safetyRequirements =
              tutorial.safety_requirements || tutorial.safety || [];
            const expectedOutcome =
              tutorial.expected_outcome || tutorial.outcome;

            return (
              <article className="tutorial-card" key={tutorialKey}>
                <div className="tutorial-card-heading">
                  <span className="tutorial-device">
                    {tutorial.device_type || deviceType}
                  </span>
                  <h2>{tutorial.title}</h2>
                </div>

                <div className="tutorial-meta">
                  <span>
                    <strong>Difficulty</strong>
                    {tutorial.difficulty || tutorial.skill_level || "Not specified"}
                  </span>
                  <span>
                    <strong>Estimated time</strong>
                    {tutorial.estimated_time || "Not specified"}
                  </span>
                </div>

                {tutorial.description && (
                  <p className="tutorial-description">{tutorial.description}</p>
                )}

                {tutorial.issue && (
                  <div className="tutorial-card-section">
                    <h3>Issue covered</h3>
                    <p className="tutorial-description">{tutorial.issue}</p>
                  </div>
                )}

                {tutorial.compatibility && (
                  <div className="tutorial-card-section">
                    <h3>Compatibility</h3>
                    <p className="tutorial-description">{tutorial.compatibility}</p>
                  </div>
                )}

                {Array.isArray(tutorial.component_candidates) &&
                  tutorial.component_candidates.length > 0 && (
                    <div className="tutorial-card-section">
                      <h3>Components to discuss with a recovery provider</h3>
                      <TutorialList items={tutorial.component_candidates} />
                    </div>
                  )}

                <div className="tutorial-card-section">
                  <h3>Tools</h3>
                  <TutorialList
                    items={tutorial.tools}
                    emptyLabel="No tools specified."
                  />
                </div>

                {Array.isArray(tutorial.materials) &&
                  tutorial.materials.length > 0 && (
                    <div className="tutorial-card-section">
                      <h3>Materials</h3>
                      <TutorialList items={tutorial.materials} />
                    </div>
                  )}

                <div className="tutorial-outcome">
                  <h3>Expected outcome</h3>
                  <p>{expectedOutcome || "Not specified in the tutorial."}</p>
                </div>

                <div className="tutorial-safety">
                  <h3>Safety requirements</h3>
                  <TutorialList
                    items={safetyRequirements}
                    emptyLabel="No safety requirements provided."
                  />
                </div>

                <div className="tutorial-stop">
                  <h3>Stop conditions</h3>
                  <TutorialList
                    items={tutorial.stop_conditions}
                    emptyLabel="No stop conditions provided."
                  />
                </div>

                <button
                  type="button"
                  className="tutorial-view-button"
                  aria-expanded={expanded}
                  aria-controls={detailsId}
                  onClick={() => toggleTutorial(tutorialKey)}
                >
                  {expanded ? "Hide Tutorial" : "View Tutorial"}
                  <span aria-hidden="true">{expanded ? "−" : "+"}</span>
                </button>

                {expanded && (
                  <div className="tutorial-detail" id={detailsId}>
                    <h3>Step-by-step instructions</h3>
                    <TutorialSteps steps={tutorial.steps} />
                  </div>
                )}
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}
