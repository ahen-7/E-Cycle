import { useEffect, useState } from "react";
import API from "../api";
import "./EWasteGuide.css";

async function loadOptions() {
  const response = await fetch(`${API}/ewaste/options`);
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Could not load item problem options.");
  }
  return data.categories;
}

async function classifyItem(itemType, condition) {
  const response = await fetch(`${API}/ewaste/classify`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ item_type: itemType, condition })
  });

  let data = {};
  try {
    data = await response.json();
  } catch {
    data = {};
  }

  if (!response.ok) {
    const detail = data.detail;
    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg).filter(Boolean).join(", ")
      : detail;
    throw new Error(message || "Could not load safe disposal guidance.");
  }
  return data;
}

function GuidanceList({ title, items }) {
  if (!Array.isArray(items) || items.length === 0) return null;

  return (
    <section className="ewaste-guidance-section">
      <h3>{title}</h3>
      <ul>
        {items.map((item, index) => (
          <li key={`${title}-${index}`}>{item}</li>
        ))}
      </ul>
    </section>
  );
}

export default function EWasteGuide({ onOpenPrivacy }) {
  const [itemType, setItemType] = useState("mobile_phone");
  const [condition, setCondition] = useState("normal");
  const [categories, setCategories] = useState([]);
  const [optionsLoading, setOptionsLoading] = useState(true);
  const [optionsError, setOptionsError] = useState("");
  const [guidance, setGuidance] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    loadOptions()
      .then((loadedCategories) => {
        if (active) setCategories(loadedCategories);
      })
      .catch((requestError) => {
        if (active) {
          setOptionsError(
            requestError instanceof Error
              ? requestError.message
              : "Could not load item problem options."
          );
        }
      })
      .finally(() => {
        if (active) setOptionsLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const selectedCategory = categories.find(
    (category) => category.item_type === itemType
  );
  const problems = selectedCategory?.problems || [];

  async function submitClassification(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setGuidance(null);
    try {
      const result = await classifyItem(itemType, condition);
      setGuidance(result);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not load safe disposal guidance. Check your connection."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="ewaste-guide">
      <header className="ewaste-heading">
        <div>
          <span className="explorer-eyebrow">RESPONSIBLE RECOVERY</span>
          <h1>E-Waste Classification &amp; Safe Disposal</h1>
          <p>
            Choose an item to see practical handling, recovery and authorised
            handover guidance. Advice is rule-based and does not endorse a
            particular recycler.
          </p>
        </div>
      </header>

      <aside className="ewaste-general-safety" role="note">
        <strong>General safety</strong>
        <p>
          Do not dismantle electronics or attempt repairs on exposed wiring or
          mains-powered equipment. Stop using items that are unusually hot,
          smoking, sparking or visibly unsafe, and seek qualified help when
          unsure. Follow the item-specific guidance below.
        </p>
      </aside>

      {optionsError && (
        <p className="ewaste-error" role="alert">{optionsError}</p>
      )}
      {optionsLoading && (
        <p className="ewaste-loading" role="status">
          Loading item categories and problem options...
        </p>
      )}

      <form className="ewaste-classifier" onSubmit={submitClassification}>
        <label>
          Item type
          <select
            value={itemType}
            disabled={optionsLoading || Boolean(optionsError)}
            onChange={(event) => {
              const nextItemType = event.target.value;
              const nextCategory = categories.find(
                (category) => category.item_type === nextItemType
              );
              setItemType(nextItemType);
              setCondition(nextCategory?.problems[0]?.value || "");
              setGuidance(null);
              setError("");
            }}
          >
            {categories.map((category) => (
              <option key={category.item_type} value={category.item_type}>
                {category.title}
              </option>
            ))}
          </select>
        </label>

        <label>
          Problem or condition
          <select
            value={condition}
            disabled={optionsLoading || Boolean(optionsError) || !problems.length}
            onChange={(event) => {
              setCondition(event.target.value);
              setGuidance(null);
              setError("");
            }}
          >
            {problems.map((problem) => (
              <option key={problem.value} value={problem.value}>
                {problem.label}
              </option>
            ))}
          </select>
        </label>

        <button
          className="primary-button ewaste-submit"
          disabled={loading || optionsLoading || Boolean(optionsError)}
        >
          {loading ? "Preparing guidance..." : "Classify item"}
        </button>
      </form>

      {error && <p className="ewaste-error" role="alert">{error}</p>}
      {loading && (
        <p className="ewaste-loading" role="status">
          Loading item-specific guidance...
        </p>
      )}

      {!loading && !error && !guidance && (
        <div className="ewaste-empty">
          <span aria-hidden="true">♻</span>
          <h2>Choose an item to get started</h2>
          <p>
            The guide will identify common hazards and appropriate next steps
            for that item type.
          </p>
        </div>
      )}

      {!loading && !error && guidance && (
        <div className="ewaste-results">
          <section className="ewaste-result-heading">
            <div>
              <span className="ewaste-item-condition">
                {guidance.condition_label}
              </span>
              <h2>{guidance.title}</h2>
            </div>
            <span className="ewaste-classified">Rule-based guidance</span>
          </section>

          {guidance.battery_alert && (
            <section className="ewaste-battery-alert" role="alert">
              <h3>{guidance.battery_alert.title}</h3>
              <h4>Do not</h4>
              <ul>
                {guidance.battery_alert.do_not.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
              <h4>Next steps</h4>
              <ul>
                {guidance.battery_alert.next_steps.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </section>
          )}

          {guidance.safety_warnings?.map((warning) => (
            <section className="ewaste-rule-warning" key={warning.id}>
              <h3>{warning.title}</h3>
              <p>{warning.action}</p>
              <ul>
                {warning.instructions.map((instruction) => (
                  <li key={instruction}>{instruction}</li>
                ))}
              </ul>
            </section>
          ))}

          <section className="ewaste-assessment">
            <h3>Possible issue and hazards</h3>
            <p>
              This selection describes a possible issue, not a confirmed
              diagnosis or safety inspection.
            </p>
            <div className="ewaste-guidance-grid">
              <GuidanceList
                title="Possible issue"
                items={guidance.possible_issues}
              />
              <GuidanceList title="Potential hazards" items={guidance.hazards} />
            </div>
          </section>

          {guidance.recommended_pathway && (
            <section
              className={`ewaste-pathway ${
                guidance.recommended_pathway.type === "professional_handover"
                  ? "is-professional"
                  : guidance.recommended_pathway.type === "cautious_handling"
                    ? "is-cautious"
                    : "is-user-preparation"
              }`}
              aria-labelledby="ewaste-pathway-title"
            >
              <div className="ewaste-pathway-heading">
                <div>
                  <span className="ewaste-pathway-label">
                    Recommended pathway
                  </span>
                  <h2 id="ewaste-pathway-title">
                    {guidance.recommended_pathway.title}
                  </h2>
                </div>
                <span className="ewaste-pathway-type">
                  {guidance.recommended_pathway.type === "professional_handover"
                    ? "Qualified handling"
                    : guidance.recommended_pathway.type === "cautious_handling"
                      ? "Use caution"
                      : "Conditional preparation"}
                </span>
              </div>
              <p className="ewaste-pathway-reason">
                {guidance.recommended_pathway.reason}
              </p>
              <div className="ewaste-guidance-grid">
                <GuidanceList
                  title="What you can safely do"
                  items={guidance.recommended_pathway.steps}
                />
                <GuidanceList
                  title="What not to do"
                  items={guidance.recommended_pathway.what_not_to_do}
                />
                <GuidanceList
                  title="Temporary storage"
                  items={guidance.recommended_pathway.temporary_storage}
                />
                <GuidanceList
                  title="Potentially recoverable materials"
                  items={guidance.recommended_pathway.recoverable_materials}
                />
                <GuidanceList
                  title="Recycling and handover"
                  items={guidance.recommended_pathway.recycling_handover}
                />
              </div>
            </section>
          )}

          <div className="ewaste-guidance-grid">
            <section className="ewaste-guidance-section">
              <h3>Common hazards</h3>
              <ul>
                {guidance.hazards.map((item) => <li key={item}>{item}</li>)}
              </ul>
            </section>
            <GuidanceList title="Safe handling" items={guidance.safe_handling} />
            <GuidanceList
              title="Possible causes or issues (not a diagnosis)"
              items={guidance.possible_issues}
            />
            <GuidanceList
              title="Repair or reuse possibilities"
              items={guidance.repair_reuse}
            />
            <GuidanceList
              title="Component recovery possibilities"
              items={guidance.component_recovery}
            />
            <GuidanceList
              title="Responsible disposal and recovery"
              items={guidance.responsible_disposal}
            />
            <GuidanceList title="What to do next" items={guidance.next_steps} />
            <GuidanceList title="What to avoid" items={guidance.avoid} />
            <GuidanceList
              title="Prepare for handover"
              items={guidance.handover_preparation}
            />
          </div>

          <aside className="ewaste-awareness">
            <h3>Why handling differs</h3>
            <p>{guidance.awareness}</p>
          </aside>

          <aside className="ewaste-authorisation-notice">
            <strong>Check before handover</strong>
            <p>{guidance.authorisation_notice}</p>
          </aside>

          {onOpenPrivacy &&
            ["mobile_phone", "laptop"].includes(guidance.item_type) && (
              <button
                type="button"
                className="ewaste-privacy-link"
                onClick={onOpenPrivacy}
              >
                Open the Data Privacy handover checklist
              </button>
            )}
        </div>
      )}
    </section>
  );
}
