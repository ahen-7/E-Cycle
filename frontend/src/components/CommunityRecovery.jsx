import { useEffect, useState } from "react";
import API from "../api";
import "./CommunityRecovery.css";

const participantStorageKey = "ecycle-community-participant";

const itemCategories = [
  { value: "mobile_phones", label: "Mobile phones" },
  { value: "laptops", label: "Laptops" },
  { value: "chargers_adapters", label: "Chargers and adapters" },
  { value: "cables_accessories", label: "Cables and accessories" },
  { value: "batteries", label: "Batteries" },
  { value: "other_electronics", label: "Other electronics" }
];

const knowledgeCategories = [
  "Repair",
  "Reuse",
  "Component recovery",
  "Responsible recycling"
];

const reportReasons = [
  { value: "unsafe_advice", label: "Unsafe advice" },
  { value: "personal_information", label: "Personal information" },
  { value: "spam_or_abuse", label: "Spam or abuse" },
  { value: "other", label: "Other concern" }
];

function createUuid() {
  if (window.crypto?.randomUUID) return window.crypto.randomUUID();
  return "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, (character) => {
    const randomValue = Math.floor(Math.random() * 16);
    const value = character === "x" ? randomValue : (randomValue & 0x3) | 0x8;
    return value.toString(16);
  });
}

function getParticipantId() {
  try {
    const existingId = window.localStorage.getItem(participantStorageKey);
    if (existingId) return existingId;
    const newId = createUuid();
    window.localStorage.setItem(participantStorageKey, newId);
    return newId;
  } catch {
    return createUuid();
  }
}

async function requestJson(path, options) {
  const response = await fetch(`${API}${path}`, options);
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
    throw new Error(message || `Request failed with status ${response.status}.`);
  }
  return data;
}

function jsonPost(body) {
  return {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body)
  };
}

function formatDate(value) {
  if (!value) return "Not provided";
  return new Date(`${value}T00:00:00`).toLocaleDateString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric"
  });
}

function formatQuantity(value) {
  const quantity = Number(value);
  return Number.isInteger(quantity) ? String(quantity) : String(value);
}

function getInitialDriveDraft() {
  const start = new Date(Date.now() + 14 * 24 * 60 * 60 * 1000)
    .toISOString()
    .slice(0, 10);
  return {
    name: "",
    location: "",
    starts_on: start,
    ends_on: start,
    accepted_categories: ["mobile_phones"],
    organiser_name: "",
    organiser_type: "Individual"
  };
}

const emptyContribution = {
  drive_id: "",
  category: "mobile_phones",
  quantity: "",
  unit: "items"
};

const emptyMilestone = {
  title: "",
  metric_name: "",
  metric_value: "",
  metric_unit: "items",
  evidence_note: ""
};

const emptyKnowledge = {
  category: "Repair",
  title: "",
  content: ""
};

function ContributionSummary({ label, summary }) {
  return (
    <article className="community-summary-card">
      <span className="community-status-tag">{label}</span>
      <strong>{summary.reports} report{summary.reports === 1 ? "" : "s"}</strong>
      <p>
        {formatQuantity(summary.items)} item
        {summary.items === 1 ? "" : "s"} · {formatQuantity(summary.kg)} kg
      </p>
    </article>
  );
}

export default function CommunityRecovery() {
  const [participantId] = useState(getParticipantId);
  const [drives, setDrives] = useState([]);
  const [contributionData, setContributionData] = useState({
    summary: {
      "User-reported": { items: 0, kg: 0, reports: 0 },
      Verified: { items: 0, kg: 0, reports: 0 }
    },
    my_contributions: [],
    my_drive_registrations: 0
  });
  const [milestones, setMilestones] = useState([]);
  const [knowledgePosts, setKnowledgePosts] = useState([]);
  const [driveDraft, setDriveDraft] = useState(getInitialDriveDraft);
  const [contributionDraft, setContributionDraft] = useState(emptyContribution);
  const [milestoneDraft, setMilestoneDraft] = useState(emptyMilestone);
  const [knowledgeDraft, setKnowledgeDraft] = useState(emptyKnowledge);
  const [selectedReportReasons, setSelectedReportReasons] = useState({});
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  async function loadCommunityData(showLoading = false) {
    if (showLoading) setLoading(true);
    setError("");
    try {
      const participantQuery = new URLSearchParams({
        participant_id: participantId
      });
      const [driveResult, contributionResult, milestoneResult, knowledgeResult] =
        await Promise.all([
          requestJson(`/community/drives?${participantQuery}`),
          requestJson(`/community/contributions?${participantQuery}`),
          requestJson("/community/milestones"),
          requestJson("/community/knowledge")
        ]);
      setDrives(driveResult.drives);
      setContributionData(contributionResult);
      setMilestones(milestoneResult.milestones);
      setKnowledgePosts(knowledgeResult.posts);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not load community recovery information."
      );
    } finally {
      if (showLoading) setLoading(false);
    }
  }

  useEffect(() => {
    loadCommunityData(true);
  }, [participantId]);

  function updateDriveDraft(event) {
    const { name, value } = event.target;
    setDriveDraft((current) => ({ ...current, [name]: value }));
  }

  function toggleDriveCategory(category) {
    setDriveDraft((current) => ({
      ...current,
      accepted_categories: current.accepted_categories.includes(category)
        ? current.accepted_categories.filter((item) => item !== category)
        : [...current.accepted_categories, category]
    }));
  }

  async function submitDriveProposal(event) {
    event.preventDefault();
    setSaving("drive");
    setError("");
    setNotice("");
    try {
      const data = await requestJson("/community/drives", jsonPost(driveDraft));
      setNotice(data.message);
      setDriveDraft(getInitialDriveDraft());
      await loadCommunityData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setSaving("");
    }
  }

  async function registerInterest(driveId) {
    setSaving(`interest-${driveId}`);
    setError("");
    setNotice("");
    try {
      const data = await requestJson(
        `/community/drives/${driveId}/interest`,
        jsonPost({ participant_id: participantId })
      );
      setNotice(data.message);
      await loadCommunityData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setSaving("");
    }
  }

  async function submitContribution(event) {
    event.preventDefault();
    const rawQuantity = contributionDraft.quantity.trim();
    const quantity = Number(rawQuantity);
    if (!rawQuantity || !Number.isFinite(quantity) || quantity <= 0) {
      setError("Enter a quantity greater than zero.");
      setNotice("");
      return;
    }
    if (
      contributionDraft.unit === "items"
      && !Number.isInteger(quantity)
    ) {
      setError(
        "Item contributions must be a positive whole number. Decimals such as 4.01 are not accepted."
      );
      setNotice("");
      return;
    }

    setSaving("contribution");
    setError("");
    setNotice("");
    try {
      const data = await requestJson(
        "/community/contributions",
        jsonPost({
          participant_id: participantId,
          drive_id: contributionDraft.drive_id
            ? Number(contributionDraft.drive_id)
            : null,
          category: contributionDraft.category,
          quantity,
          unit: contributionDraft.unit
        })
      );
      setNotice(data.message);
      setContributionDraft(emptyContribution);
      await loadCommunityData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setSaving("");
    }
  }

  async function submitMilestone(event) {
    event.preventDefault();
    setSaving("milestone");
    setError("");
    setNotice("");
    try {
      const data = await requestJson(
        "/community/milestones",
        jsonPost({
          participant_id: participantId,
          ...milestoneDraft,
          metric_value: Number(milestoneDraft.metric_value)
        })
      );
      setNotice(data.message);
      setMilestoneDraft(emptyMilestone);
      await loadCommunityData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setSaving("");
    }
  }

  async function submitKnowledge(event) {
    event.preventDefault();
    setSaving("knowledge");
    setError("");
    setNotice("");
    try {
      const data = await requestJson(
        "/community/knowledge",
        jsonPost({
          participant_id: participantId,
          ...knowledgeDraft
        })
      );
      setNotice(data.message);
      setKnowledgeDraft(emptyKnowledge);
      await loadCommunityData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setSaving("");
    }
  }

  async function reportKnowledge(postId) {
    setSaving(`report-${postId}`);
    setError("");
    setNotice("");
    try {
      const data = await requestJson(
        `/community/knowledge/${postId}/report`,
        jsonPost({
          reporter_id: participantId,
          reason: selectedReportReasons[postId] || "other"
        })
      );
      setNotice(data.message);
      await loadCommunityData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setSaving("");
    }
  }

  const upcomingDrives = drives.filter(
    (drive) => drive.schedule_state === "Upcoming"
  );
  const ongoingDrives = drives.filter(
    (drive) => drive.schedule_state === "Ongoing"
  );
  const pastDrives = drives.filter((drive) => drive.schedule_state === "Past");

  function renderDriveCard(drive) {
    const registrationClosed =
      drive.schedule_state === "Past" || drive.status === "Completed";
    return (
      <article className="community-drive-card" key={drive.id}>
        <div className="community-card-tags">
          <span className={`community-status-tag ${drive.status.toLowerCase()}`}>
            {drive.status}
          </span>
          <span className="community-source-tag">
            {drive.is_demo ? "Demo — not a real drive" : "Community-submitted"}
          </span>
          <span className="community-schedule-tag">{drive.schedule_state}</span>
        </div>
        <h3>{drive.name}</h3>
        <dl className="community-drive-details">
          <div><dt>Location</dt><dd>{drive.location}</dd></div>
          <div>
            <dt>Date</dt>
            <dd>
              {formatDate(drive.starts_on)}
              {drive.ends_on !== drive.starts_on && ` – ${formatDate(drive.ends_on)}`}
            </dd>
          </div>
          <div>
            <dt>Accepted items</dt>
            <dd>{drive.accepted_category_labels.join(", ")}</dd>
          </div>
          <div>
            <dt>Organiser</dt>
            <dd>{drive.organiser_name} · {drive.organiser_type}</dd>
          </div>
        </dl>
        <div className="community-drive-footer">
          <p>
            <strong>{drive.participation_count}</strong> interested
            {drive.verification_recorded && (
              <span className="community-evidence-label">
                Verification record on file
              </span>
            )}
            {drive.completion_recorded && (
              <span className="community-evidence-label">
                Completion record on file
              </span>
            )}
          </p>
          <button
            type="button"
            className="community-secondary-button"
            disabled={
              drive.registered ||
              registrationClosed ||
              drive.is_demo ||
              saving === `interest-${drive.id}`
            }
            onClick={() => registerInterest(drive.id)}
          >
            {drive.registered
              ? "Interest registered"
              : saving === `interest-${drive.id}`
                ? "Registering..."
                : "Register interest"}
          </button>
        </div>
        {drive.status === "Proposed" && (
          <p className="community-unverified-note">
            Proposal only — this drive is not confirmed or verified.
          </p>
        )}
      </article>
    );
  }

  return (
    <section className="community-recovery">
      <header className="community-heading">
        <div>
          <span className="explorer-eyebrow">COMMUNITY ACTION</span>
          <h1>Community Recovery &amp; Participation</h1>
          <p>
            Find community-submitted drive proposals, record user-reported
            participation and share practical recovery knowledge. A proposal
            is not a confirmed event.
          </p>
        </div>
      </header>

      <aside className="community-safety-note" role="note">
        <strong>Prototype and privacy notice</strong>
        <p>
          No real drives are preloaded. This browser uses a pseudonymous local
          identifier for duplicate prevention; it is not an account or identity
          check. Do not enter contact details, passwords or one-time codes.
          Reported figures remain user-reported unless an administrator records
          evidence and verifies them.
        </p>
      </aside>

      {error && <p className="community-error" role="alert">{error}</p>}
      {notice && <p className="community-notice" role="status">{notice}</p>}
      {loading ? (
        <p className="community-loading" role="status">
          Loading community information...
        </p>
      ) : (
        <>
          <section className="community-panel">
            <div className="community-section-heading">
              <div>
                <span className="explorer-eyebrow">COLLECTION DRIVES</span>
                <h2>Upcoming and ongoing</h2>
                <p>
                  Status changes require an administrator action with a
                  recorded evidence note. Dates alone never verify a drive.
                </p>
              </div>
              <span className="community-count">{drives.length} listed</span>
            </div>

            {upcomingDrives.length > 0 && (
              <>
                <h3 className="community-subheading">Upcoming</h3>
                <div className="community-drive-grid">
                  {upcomingDrives.map(renderDriveCard)}
                </div>
              </>
            )}
            {ongoingDrives.length > 0 && (
              <>
                <h3 className="community-subheading">Ongoing by date</h3>
                <div className="community-drive-grid">
                  {ongoingDrives.map(renderDriveCard)}
                </div>
              </>
            )}
            {upcomingDrives.length === 0 && ongoingDrives.length === 0 && (
              <div className="community-empty">
                <h3>No upcoming or ongoing drives are listed yet</h3>
                <p>
                  Community proposals appear below after submission. They
                  remain unverified until explicitly reviewed.
                </p>
              </div>
            )}
            {pastDrives.length > 0 && (
              <details className="community-past-drives">
                <summary>Past and completed drives ({pastDrives.length})</summary>
                <div className="community-drive-grid">
                  {pastDrives.map(renderDriveCard)}
                </div>
              </details>
            )}
          </section>

          <div className="community-main-grid">
            <section className="community-panel">
              <div className="community-section-heading">
                <div>
                  <span className="explorer-eyebrow">PROPOSE A DRIVE</span>
                  <h2>Suggest a collection drive</h2>
                  <p>
                    Proposals are published as Proposed and are not represented
                    as authorised events.
                  </p>
                </div>
              </div>
              <form className="community-form" onSubmit={submitDriveProposal}>
                <label>
                  Drive name
                  <input
                    name="name"
                    value={driveDraft.name}
                    onChange={updateDriveDraft}
                    maxLength="120"
                    required
                  />
                </label>
                <label>
                  Proposed public location
                  <input
                    name="location"
                    value={driveDraft.location}
                    onChange={updateDriveDraft}
                    maxLength="200"
                    placeholder="Venue or general area; do not enter a private home address"
                    required
                  />
                </label>
                <div className="community-form-row">
                  <label>
                    Start date
                    <input
                      name="starts_on"
                      type="date"
                      min={new Date().toISOString().slice(0, 10)}
                      value={driveDraft.starts_on}
                      onChange={updateDriveDraft}
                      required
                    />
                  </label>
                  <label>
                    End date
                    <input
                      name="ends_on"
                      type="date"
                      min={driveDraft.starts_on}
                      value={driveDraft.ends_on}
                      onChange={updateDriveDraft}
                    />
                  </label>
                </div>
                <fieldset className="community-category-fieldset">
                  <legend>Accepted e-waste categories</legend>
                  <div className="community-category-grid">
                    {itemCategories.map((category) => (
                      <label key={category.value}>
                        <input
                          type="checkbox"
                          checked={driveDraft.accepted_categories.includes(
                            category.value
                          )}
                          onChange={() => toggleDriveCategory(category.value)}
                        />
                        {category.label}
                      </label>
                    ))}
                  </div>
                </fieldset>
                <div className="community-form-row">
                  <label>
                    Organiser display name
                    <input
                      name="organiser_name"
                      value={driveDraft.organiser_name}
                      onChange={updateDriveDraft}
                      maxLength="100"
                      required
                    />
                  </label>
                  <label>
                    Organiser type
                    <select
                      name="organiser_type"
                      value={driveDraft.organiser_type}
                      onChange={updateDriveDraft}
                    >
                      <option value="Individual">Individual</option>
                      <option value="Institution">Institution</option>
                    </select>
                  </label>
                </div>
                <button
                  className="primary-button community-submit"
                  disabled={saving === "drive"}
                >
                  {saving === "drive" ? "Submitting..." : "Submit proposal"}
                </button>
              </form>
            </section>

            <section className="community-panel">
              <div className="community-section-heading">
                <div>
                  <span className="explorer-eyebrow">CONTRIBUTION TRACKER</span>
                  <h2>Community contributions</h2>
                  <p>
                    Participation and material quantities are reported by
                    contributors; they are not environmental impact estimates.
                  </p>
                </div>
              </div>
              <div className="community-summary-grid">
                <ContributionSummary
                  label="User-reported"
                  summary={contributionData.summary["User-reported"]}
                />
                <ContributionSummary
                  label="Independently verified"
                  summary={contributionData.summary.Verified}
                />
              </div>
              <p className="community-personal-total">
                Your registered drive interests:{" "}
                <strong>{contributionData.my_drive_registrations}</strong>
              </p>
              <form
                className="community-form"
                onSubmit={submitContribution}
                noValidate
              >
                <h3>Record your contribution</h3>
                <label>
                  Collection drive (optional)
                  <select
                    value={contributionDraft.drive_id}
                    onChange={(event) => setContributionDraft((current) => ({
                      ...current,
                      drive_id: event.target.value
                    }))}
                  >
                    <option value="">Not linked to a listed drive</option>
                    {drives.filter((drive) => !drive.is_demo).map((drive) => (
                      <option key={drive.id} value={drive.id}>
                        {drive.name} · {drive.status}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  E-waste category
                  <select
                    value={contributionDraft.category}
                    onChange={(event) => setContributionDraft((current) => ({
                      ...current,
                      category: event.target.value
                    }))}
                  >
                    {itemCategories.map((category) => (
                      <option key={category.value} value={category.value}>
                        {category.label}
                      </option>
                    ))}
                  </select>
                </label>
                <div className="community-form-row">
                  <label>
                    Quantity
                    <input
                      type="number"
                      min={contributionDraft.unit === "items" ? "1" : "0.01"}
                      step={contributionDraft.unit === "items" ? "1" : "any"}
                      value={contributionDraft.quantity}
                      onChange={(event) => setContributionDraft((current) => ({
                        ...current,
                        quantity: event.target.value
                      }))}
                      required
                    />
                  </label>
                  <label>
                    Unit
                    <select
                      value={contributionDraft.unit}
                      onChange={(event) => setContributionDraft((current) => ({
                        ...current,
                        unit: event.target.value
                      }))}
                    >
                      <option value="items">Items</option>
                      <option value="kg">Kilograms</option>
                    </select>
                  </label>
                </div>
                <p className="community-unverified-note">
                  New entries are always labelled User-reported.
                </p>
                <button
                  className="primary-button community-submit"
                  disabled={saving === "contribution"}
                >
                  {saving === "contribution" ? "Recording..." : "Record contribution"}
                </button>
              </form>
              {contributionData.my_contributions.length > 0 && (
                <div className="community-personal-records">
                  <h3>Your recorded contributions</h3>
                  <ul>
                    {contributionData.my_contributions.map((item) => (
                      <li key={item.id}>
                        {formatQuantity(item.quantity)} {item.unit} ·{" "}
                        {itemCategories.find(
                          (category) => category.value === item.category
                        )?.label || item.category} · {item.status}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </section>
          </div>

          <section className="community-panel">
            <div className="community-section-heading">
              <div>
                <span className="explorer-eyebrow">MILESTONE TRACKING</span>
                <h2>Recovery milestones</h2>
                <p>
                  Values are shown as proposed or verified with an evidence
                  record. No environmental benefit is inferred from quantities.
                </p>
              </div>
              <span className="community-count">{milestones.length} recorded</span>
            </div>
            {milestones.length === 0 ? (
              <div className="community-empty">
                <h3>No milestones have been recorded</h3>
                <p>
                  A measurable milestone can be submitted below. Its value will
                  remain a proposal until an administrator records verification.
                </p>
              </div>
            ) : (
              <div className="community-milestone-grid">
                {milestones.map((milestone) => (
                  <article className="community-milestone-card" key={milestone.id}>
                    <div className="community-card-tags">
                      <span className={`community-status-tag ${
                        milestone.status === "Verified" ? "verified" : "proposed"
                      }`}>
                        {milestone.status}
                      </span>
                    </div>
                    <h3>{milestone.title}</h3>
                    <strong className="community-metric">
                      {milestone.metric_value} {milestone.metric_unit}
                    </strong>
                    <p>{milestone.metric_name}</p>
                    <small>
                      {milestone.status === "Verified" &&
                      milestone.verification_evidence_recorded
                        ? "Verification evidence recorded."
                        : "User-reported proposal; not independently verified."}
                    </small>
                  </article>
                ))}
              </div>
            )}
            <form className="community-form community-milestone-form" onSubmit={submitMilestone}>
              <h3>Propose a measurable milestone</h3>
              <div className="community-form-row">
                <label>
                  Milestone title
                  <input
                    value={milestoneDraft.title}
                    onChange={(event) => setMilestoneDraft((current) => ({
                      ...current,
                      title: event.target.value
                    }))}
                    maxLength="120"
                    required
                  />
                </label>
                <label>
                  What is measured?
                  <input
                    value={milestoneDraft.metric_name}
                    onChange={(event) => setMilestoneDraft((current) => ({
                      ...current,
                      metric_name: event.target.value
                    }))}
                    maxLength="80"
                    required
                  />
                </label>
              </div>
              <div className="community-form-row">
                <label>
                  Value
                  <input
                    type="number"
                    min="0.01"
                    step="any"
                    value={milestoneDraft.metric_value}
                    onChange={(event) => setMilestoneDraft((current) => ({
                      ...current,
                      metric_value: event.target.value
                    }))}
                    required
                  />
                </label>
                <label>
                  Unit
                  <select
                    value={milestoneDraft.metric_unit}
                    onChange={(event) => setMilestoneDraft((current) => ({
                      ...current,
                      metric_unit: event.target.value
                    }))}
                  >
                    <option value="items">Items</option>
                    <option value="kg">Kilograms</option>
                    <option value="drives">Drives</option>
                    <option value="participants">Participants</option>
                  </select>
                </label>
              </div>
              <label>
                Evidence or source description
                <textarea
                  value={milestoneDraft.evidence_note}
                  onChange={(event) => setMilestoneDraft((current) => ({
                    ...current,
                    evidence_note: event.target.value
                  }))}
                  minLength="8"
                  maxLength="1200"
                  required
                />
              </label>
              <button
                className="primary-button community-submit"
                disabled={saving === "milestone"}
              >
                {saving === "milestone" ? "Submitting..." : "Submit milestone proposal"}
              </button>
            </form>
          </section>

          <section className="community-panel">
            <div className="community-section-heading">
              <div>
                <span className="explorer-eyebrow">KNOWLEDGE SHARING</span>
                <h2>Practical community knowledge</h2>
                <p>
                  Contributions are unverified. Do not share personal
                  information or instructions for opening batteries, mains
                  adapters or other hazardous components.
                </p>
              </div>
              <span className="community-count">{knowledgePosts.length} shared</span>
            </div>
            <form className="community-form" onSubmit={submitKnowledge}>
              <div className="community-form-row">
                <label>
                  Topic
                  <select
                    value={knowledgeDraft.category}
                    onChange={(event) => setKnowledgeDraft((current) => ({
                      ...current,
                      category: event.target.value
                    }))}
                  >
                    {knowledgeCategories.map((category) => (
                      <option key={category}>{category}</option>
                    ))}
                  </select>
                </label>
                <label>
                  Contribution title
                  <input
                    value={knowledgeDraft.title}
                    onChange={(event) => setKnowledgeDraft((current) => ({
                      ...current,
                      title: event.target.value
                    }))}
                    minLength="3"
                    maxLength="120"
                    required
                  />
                </label>
              </div>
              <label>
                Practical knowledge
                <textarea
                  value={knowledgeDraft.content}
                  onChange={(event) => setKnowledgeDraft((current) => ({
                    ...current,
                    content: event.target.value
                  }))}
                  minLength="20"
                  maxLength="3000"
                  required
                />
              </label>
              <button
                className="primary-button community-submit"
                disabled={saving === "knowledge"}
              >
                {saving === "knowledge" ? "Sharing..." : "Share knowledge"}
              </button>
            </form>

            {knowledgePosts.length === 0 ? (
              <div className="community-empty">
                <h3>No community tips shared yet</h3>
                <p>Shared tips will appear here with an unverified label.</p>
              </div>
            ) : (
              <div className="community-knowledge-grid">
                {knowledgePosts.map((post) => (
                  <article className="community-knowledge-card" key={post.id}>
                    <div className="community-card-tags">
                      <span className="community-status-tag">{post.category}</span>
                      <span className="community-source-tag">{post.trust_label}</span>
                    </div>
                    <h3>{post.title}</h3>
                    <p className="community-knowledge-content">{post.content}</p>
                    <small>
                      Shared {new Date(`${post.created_at}Z`).toLocaleDateString()}
                    </small>
                    <div className="community-report-controls">
                      <label>
                        Report reason
                        <select
                          value={selectedReportReasons[post.id] || "other"}
                          onChange={(event) => setSelectedReportReasons((current) => ({
                            ...current,
                            [post.id]: event.target.value
                          }))}
                        >
                          {reportReasons.map((reason) => (
                            <option key={reason.value} value={reason.value}>
                              {reason.label}
                            </option>
                          ))}
                        </select>
                      </label>
                      <button
                        type="button"
                        className="community-text-button"
                        disabled={saving === `report-${post.id}`}
                        onClick={() => reportKnowledge(post.id)}
                      >
                        {saving === `report-${post.id}` ? "Reporting..." : "Report"}
                      </button>
                    </div>
                  </article>
                ))}
              </div>
            )}
          </section>
        </>
      )}
    </section>
  );
}
