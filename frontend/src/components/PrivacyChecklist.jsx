import { useEffect, useState } from "react";
import API from "../api";
import "./PrivacyChecklist.css";

const purposes = [
  { value: "repair_handover", label: "Repair" },
  { value: "resale", label: "Resale" },
  { value: "recycling", label: "Recycling" },
  { value: "component_recovery", label: "Component Recovery" }
];

const deviceGuides = {
  android: {
    label: "Android phone",
    steps: [
      {
        id: "backup",
        title: "Back up personal data",
        instructions:
          "Open Settings > Google > Backup and choose Back up now (names vary by Android version). Check that contacts, photos and other important items are included, and verify the backup or copy before deleting anything.",
        checklistIds: { all: "backup" }
      },
      {
        id: "accounts",
        title: "Sign out and remove linked accounts",
        instructions:
          "Open Settings > Passwords & accounts or Accounts. Select each personal account and choose Remove account; also sign out of personal apps. Removing the Google account can help avoid leaving Factory Reset Protection linked to you. Menu names vary by manufacturer. Never give a technician your password or an OTP.",
        checklistIds: { all: "accounts" }
      },
      {
        id: "sensitive-info",
        title: "Review sensitive information",
        instructions:
          "After checking your backup, review Downloads, Documents, Photos, Messages, browser data, authenticator apps and any secure folders. Remove items you do not want handed over, and remove a microSD card if it is not part of the handover. Deleting files alone is not verified sanitisation.",
        checklistIds: {
          repair_handover: "sensitive_data",
          resale: "sanitisation",
          recycling: "sanitisation",
          component_recovery: "storage"
        }
      },
      {
        id: "sanitise",
        title: "Reset or arrange suitable sanitisation",
        instructions:
          "For resale, recycling or component recovery, after backup and account removal, look under Settings > System > Reset options > Erase all data (factory reset); wording varies by device. For repair, reset only if agreed and appropriate for the repair. A factory reset is not independent proof of secure data erasure. If the device is older, unencrypted, damaged or contains highly sensitive data, ask a qualified provider about an appropriate sanitisation or destruction method.",
        checklistIds: {
          repair_handover: "sensitive_data",
          resale: "sanitisation",
          recycling: "sanitisation",
          component_recovery: "sanitisation"
        }
      },
      {
        id: "readiness",
        title: "Check handover readiness",
        instructions:
          "For a reset device, turn it on only far enough to check for the initial welcome/setup screen; do not sign back in. Confirm your accounts are removed and remove your SIM and any card you are keeping. This check and the reset do not verify that data is unrecoverable.",
        checklistIds: {
          resale: "verification",
          recycling: "verification",
          component_recovery: "storage",
          repair_handover: "screen_lock"
        }
      },
      {
        id: "unavailable",
        title: "If it will not power on or storage is inaccessible",
        instructions:
          "Do not give anyone your account password, unlock code or OTP. If data matters, tell a qualified repair or data-recovery provider before work begins and ask about privacy-preserving options. If secure erasure cannot be confirmed, request suitable storage destruction or keep the storage device rather than claiming it is sanitised.",
        checklistIds: {
          repair_handover: "screen_lock",
          resale: "verification",
          recycling: "sanitisation",
          component_recovery: "storage"
        }
      }
    ]
  },
  iphone: {
    label: "iPhone",
    steps: [
      {
        id: "backup",
        title: "Back up personal data",
        instructions:
          "Open Settings > your name > iCloud > iCloud Backup, then choose Back Up Now; alternatively make a computer backup using Finder on a Mac or the Apple Devices app on Windows. Check that the backup completed and that important items are included before erasing anything.",
        checklistIds: { all: "backup" }
      },
      {
        id: "accounts",
        title: "Sign out and remove linked accounts",
        instructions:
          "Open Settings > your name > Sign Out and follow the prompts. This helps remove your Apple Account and Find My/Activation Lock association from the phone. Sign out of other personal apps and unpair a watch if needed. Never share your Apple Account password, device passcode or an OTP with a technician or recycler.",
        checklistIds: { all: "accounts" }
      },
      {
        id: "sensitive-info",
        title: "Review sensitive information",
        instructions:
          "After verifying your backup, review Photos, Files, Messages, Mail, browser data, authenticator apps and downloaded documents for information you do not want handed over. Remove your SIM and check any accessories or external storage. Deleting selected files is not verified sanitisation.",
        checklistIds: {
          repair_handover: "sensitive_data",
          resale: "sanitisation",
          recycling: "sanitisation",
          component_recovery: "storage"
        }
      },
      {
        id: "sanitise",
        title: "Erase or arrange suitable sanitisation",
        instructions:
          "For resale, recycling or component recovery, after backup and sign-out, open Settings > General > Transfer or Reset iPhone > Erase All Content and Settings. For repair, erase only if agreed and appropriate. This is the normal device erase flow, not independent verification of secure erasure. If the phone is damaged, storage cannot be accessed or stronger assurance is required, ask a qualified provider about an appropriate method.",
        checklistIds: {
          repair_handover: "sensitive_data",
          resale: "sanitisation",
          recycling: "sanitisation",
          component_recovery: "sanitisation"
        }
      },
      {
        id: "readiness",
        title: "Check handover readiness",
        instructions:
          "After erasing, check that the phone shows the initial Hello/setup screen without signing in again. Confirm your Apple Account and Find My association have been removed, and take out the SIM you are keeping. Seeing the setup screen does not prove that data is unrecoverable.",
        checklistIds: {
          resale: "verification",
          recycling: "verification",
          component_recovery: "storage",
          repair_handover: "screen_lock"
        }
      },
      {
        id: "unavailable",
        title: "If it will not power on or storage is inaccessible",
        instructions:
          "Do not disclose your Apple Account password, passcode or OTP. Tell a qualified service or data-recovery provider that privacy is a priority before authorising work. If erasure cannot be completed or confirmed, ask about appropriate storage destruction or keep the storage rather than treating the phone as sanitised.",
        checklistIds: {
          repair_handover: "screen_lock",
          resale: "verification",
          recycling: "sanitisation",
          component_recovery: "storage"
        }
      }
    ]
  },
  windows: {
    label: "Windows laptop",
    steps: [
      {
        id: "backup",
        title: "Back up personal data",
        instructions:
          "Copy important files to a trusted external drive or a cloud account you control. Check Documents, Desktop, Pictures, Downloads and any other user folders. Open a few copied files to verify the backup before removing data from the laptop.",
        checklistIds: { all: "backup" }
      },
      {
        id: "accounts",
        title: "Sign out and remove linked accounts",
        instructions:
          "Sign out of personal apps, browsers and Office. In Windows, review Settings > Accounts > Email & accounts and Settings > Accounts > Access work or school; remove personal links only when appropriate. For a work-managed device, contact your administrator before disconnecting it. Never share passwords, recovery codes or OTPs with a technician or recycler.",
        checklistIds: { all: "accounts" }
      },
      {
        id: "sensitive-info",
        title: "Review sensitive information",
        instructions:
          "After verifying your backup, review personal files, browser profiles, saved credentials, email and messaging apps, Downloads and any separate user profiles. Remove files you do not want handed over. Emptying the Recycle Bin or deleting files alone does not verify sanitisation.",
        checklistIds: {
          repair_handover: "sensitive_data",
          resale: "sanitisation",
          recycling: "sanitisation",
          component_recovery: "storage"
        }
      },
      {
        id: "sanitise",
        title: "Reset or arrange suitable sanitisation",
        instructions:
          "For resale, recycling or component recovery, after backup and account sign-out, open Settings > System > Recovery > Reset this PC and select Remove everything. If Windows offers Clean data, understand that this consumer reset option still is not independent proof of secure erasure. For repair, reset only if agreed and appropriate. SSDs, encrypted storage and older hard drives need different sanitisation methods; ask a qualified provider when stronger assurance is needed.",
        checklistIds: {
          repair_handover: "sensitive_data",
          resale: "sanitisation",
          recycling: "sanitisation",
          component_recovery: "sanitisation"
        }
      },
      {
        id: "readiness",
        title: "Check handover readiness",
        instructions:
          "After a reset, check that Windows starts at the initial setup screen without signing in or creating another personal account. Confirm personal account links are removed and take out any memory card or external drive you are keeping. A reset and setup screen do not prove that data is unrecoverable.",
        checklistIds: {
          resale: "verification",
          recycling: "verification",
          component_recovery: "storage",
          repair_handover: "screen_lock"
        }
      },
      {
        id: "unavailable",
        title: "If it will not power on or storage is inaccessible",
        instructions:
          "Do not share your Windows password, PIN, recovery key or OTP. If the files matter, tell a qualified repair or data-recovery provider before work begins. If the storage cannot be sanitised and verified, ask about suitable destruction or keep the drive rather than claiming that a reset or erasure took place.",
        checklistIds: {
          repair_handover: "screen_lock",
          resale: "verification",
          recycling: "sanitisation",
          component_recovery: "storage"
        }
      }
    ]
  }
};

const deviceOptions = Object.entries(deviceGuides).map(([value, guide]) => ({
  value,
  label: guide.label
}));

function responseErrorMessage(detail) {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg).filter(Boolean).join(", ");
  }
  return "Could not load the privacy checklist. Please try again.";
}

export default function PrivacyChecklist() {
  const [action, setAction] = useState("repair_handover");
  const [completedItems, setCompletedItems] = useState([]);
  const [checklist, setChecklist] = useState([]);
  const [checklistHeading, setChecklistHeading] = useState("");
  const [progress, setProgress] = useState(null);
  const [status, setStatus] = useState("pending");
  const [privacyNotice, setPrivacyNotice] = useState("");
  const [loading, setLoading] = useState(true);
  const [readinessLoading, setReadinessLoading] = useState(false);
  const [readinessChecked, setReadinessChecked] = useState(false);
  const [error, setError] = useState("");
  const [deviceType, setDeviceType] = useState("android");
  const [completedTutorialSteps, setCompletedTutorialSteps] = useState({});

  useEffect(() => {
    const controller = new AbortController();
    let active = true;

    async function loadChecklist() {
      setLoading(true);
      setError("");

      try {
        const response = await fetch(`${API}/privacy/checklist`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            action,
            completed_items: []
          }),
          signal: controller.signal
        });

        const data = await response.json();
        if (!response.ok) {
          throw new Error(responseErrorMessage(data.detail));
        }

        if (active) {
          setChecklist(Array.isArray(data.checklist) ? data.checklist : []);
          setChecklistHeading(data.title || "");
          setProgress(data.progress || null);
          setStatus(data.status || "pending");
          setPrivacyNotice(data.privacy_notice || "");
          setReadinessChecked(false);
        }
      } catch (requestError) {
        if (active && requestError.name !== "AbortError") {
          setError(
            requestError instanceof Error
              ? requestError.message
              : "Could not load the privacy checklist. Check your connection."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadChecklist();
    return () => {
      active = false;
      controller.abort();
    };
  }, [action]);

  const guide = deviceGuides[deviceType];
  const tutorialProgressKey = `${action}:${deviceType}`;
  const checkedTutorialSteps =
    completedTutorialSteps[tutorialProgressKey] || [];
  const selectedPercentage = checklist.length
    ? Math.round((completedItems.length / checklist.length) * 100)
    : 0;
  const progressPercentage = readinessChecked
    ? progress?.percentage ?? selectedPercentage
    : selectedPercentage;
  const completedCount = readinessChecked
    ? progress?.completed ?? completedItems.length
    : completedItems.length;
  const totalCount = readinessChecked
    ? progress?.total ?? checklist.length
    : checklist.length;
  const remainingItems = checklist.filter(
    (item) => !completedItems.includes(item.id)
  );
  const checklistComplete =
    readinessChecked && status === "checklist_complete_user_reported";
  const readinessMessage = readinessChecked
    ? completedCount === 0
      ? "No privacy preparation tasks have been marked complete yet."
      : checklistComplete
        ? "All checklist tasks have been marked complete by the user."
        : "Handover preparation is incomplete. The following tasks remain:"
    : "";

  function changeAction(event) {
    setAction(event.target.value);
    setCompletedItems([]);
    setChecklist([]);
    setChecklistHeading("");
    setProgress(null);
    setStatus("pending");
    setPrivacyNotice("");
    setReadinessChecked(false);
    setError("");
  }

  function toggleChecklistItem(itemId) {
    setReadinessChecked(false);
    setPrivacyNotice("");
    setCompletedItems((current) =>
      current.includes(itemId)
        ? current.filter((id) => id !== itemId)
        : [...current, itemId]
    );
  }

  async function checkReadiness() {
    setReadinessLoading(true);
    setReadinessChecked(false);
    setError("");

    try {
      const response = await fetch(`${API}/privacy/checklist`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          action,
          completed_items: completedItems
        })
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(responseErrorMessage(data.detail));
      }

      setChecklist(Array.isArray(data.checklist) ? data.checklist : []);
      setProgress(data.progress || null);
      setStatus(data.status || "pending");
      setPrivacyNotice(data.privacy_notice || "");
      setReadinessChecked(true);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not check readiness. Check your connection and try again."
      );
    } finally {
      setReadinessLoading(false);
    }
  }

  function toggleTutorialStep(stepId) {
    setCompletedTutorialSteps((current) => {
      const currentSteps = current[tutorialProgressKey] || [];
      const nextSteps = currentSteps.includes(stepId)
        ? currentSteps.filter((id) => id !== stepId)
        : [...currentSteps, stepId];

      return { ...current, [tutorialProgressKey]: nextSteps };
    });
  }

  return (
    <section className="privacy-dashboard">
      <header className="privacy-heading">
        <div>
          <span className="explorer-eyebrow">DATA PRIVACY</span>
          <h1>Prepare for a secure handover</h1>
          <p>
            Choose the handover purpose, follow the device-specific guide and
            track the checklist supplied for that purpose.
          </p>
        </div>
      </header>

      <section className="privacy-panel privacy-purpose">
        <label htmlFor="privacy-purpose">Handover purpose</label>
        <select
          id="privacy-purpose"
          value={action}
          onChange={changeAction}
          disabled={readinessLoading}
        >
          {purposes.map((purpose) => (
            <option key={purpose.value} value={purpose.value}>
              {purpose.label}
            </option>
          ))}
        </select>
      </section>

      <section className="privacy-readiness" aria-live="polite">
        <div className="privacy-readiness-copy">
          <span className="privacy-readiness-icon" aria-hidden="true">✓</span>
          <div>
            <h2>Handover readiness</h2>
            <p>
              {!readinessChecked
                ? "Run the readiness check for your current selections"
                : checklistComplete
                  ? "Checklist complete — user-reported, not independently verified"
                  : "Handover preparation is incomplete — user-reported"}
            </p>
          </div>
        </div>
        <div className="privacy-progress-copy">
          <strong>
            {loading
              ? "Loading checklist"
              : `${completedCount} of ${totalCount} tasks`}
          </strong>
          <span>{progressPercentage}% complete</span>
        </div>
        <div
          className="privacy-progress-track"
          role="progressbar"
          aria-label="Handover checklist progress"
          aria-valuemin="0"
          aria-valuemax="100"
          aria-valuenow={progressPercentage}
        >
          <span style={{ width: `${progressPercentage}%` }} />
        </div>
      </section>

      <aside className="privacy-critical-warning" role="note">
        <strong>Important privacy warning</strong>
        <p>
          Marking tasks complete is self-reported and does not independently
          verify secure data erasure. A normal factory reset must not be treated
          as proof that data is unrecoverable.
        </p>
      </aside>

      <section className="privacy-panel privacy-tutorial">
        <div className="privacy-section-heading">
          <div>
            <span className="explorer-eyebrow">STEP-BY-STEP GUIDE</span>
            <h2>Protect your data on this device</h2>
            <p>
              Follow the guide for the selected handover purpose. Checklist
              items below come directly from the privacy engine; tutorial
              progress is tracked separately.
            </p>
          </div>
        </div>

        <div className="privacy-device-switch" role="group" aria-label="Device tutorial">
          {deviceOptions.map((option) => (
            <button
              key={option.value}
              type="button"
              className={deviceType === option.value ? "active" : ""}
              aria-pressed={deviceType === option.value}
              onClick={() => setDeviceType(option.value)}
            >
              {option.label}
            </button>
          ))}
        </div>

        <div className="privacy-tutorial-progress">
          <div className="privacy-progress-copy">
            <strong>
              {checkedTutorialSteps.length} of {guide.steps.length} tutorial
              steps marked complete
            </strong>
            <span>
              Mark a step after you have completed it; this does not
              automatically complete a checklist task.
            </span>
          </div>
          <div
            className="privacy-progress-track"
            role="progressbar"
            aria-label="Tutorial step progress"
            aria-valuemin="0"
            aria-valuemax={guide.steps.length}
            aria-valuenow={checkedTutorialSteps.length}
          >
            <span
              style={{
                width: `${(checkedTutorialSteps.length / guide.steps.length) * 100}%`
              }}
            />
          </div>
        </div>

        <ol className="privacy-tutorial-steps">
          {guide.steps.map((step, index) => {
            const checklistId =
              step.checklistIds[action] || step.checklistIds.all;
            const linkedChecklistItem = checklist.find(
              (item) => item.id === checklistId
            );
            const checked = checkedTutorialSteps.includes(step.id);

            return (
              <li
                className={`privacy-tutorial-step ${checked ? "completed" : ""}`}
                key={step.id}
              >
                <div className="privacy-step-number">{index + 1}</div>
                <div className="privacy-step-content">
                  <h3>{step.title}</h3>
                  <p>{step.instructions}</p>
                  {linkedChecklistItem && (
                    <p className="privacy-step-link">
                      Related handover checklist item: {linkedChecklistItem.task}
                    </p>
                  )}
                  <label className="privacy-step-check">
                    <input
                      type="checkbox"
                      checked={checked}
                      onChange={() => toggleTutorialStep(step.id)}
                    />
                    Mark this tutorial step complete
                  </label>
                </div>
              </li>
            );
          })}
        </ol>
      </section>

      <aside className="privacy-storage-note">
        <h2>Sanitisation methods depend on the storage</h2>
        <p>
          SSDs use wear-levelling and should not be treated like older magnetic
          hard drives; repeated overwriting may not reach every flash cell.
          Encrypted storage may support cryptographic erasure only when
          encryption was enabled and key invalidation is handled appropriately.
          Older drives can require a different approved overwrite or destruction
          method. For sensitive data or uncertain storage, ask a qualified
          provider for a method appropriate to the device and your needs.
        </p>
      </aside>

      <section className="privacy-panel privacy-checklist">
        <div className="privacy-section-heading">
          <div>
            <span className="explorer-eyebrow">HANDOVER CHECKLIST</span>
            <h2>{checklistHeading || purposeTitle(action)}</h2>
            <p>
              Checklist tasks are provided by the E-CYCLE privacy engine.
              Selections are sent for readiness checking when you choose the
              button below.
            </p>
          </div>
          {(loading || readinessLoading) && (
            <span className="privacy-loading-label">
              {readinessLoading ? "Checking readiness..." : "Loading..."}
            </span>
          )}
        </div>

        {error && (
          <p className="privacy-error" role="alert">
            {error}
          </p>
        )}

        {checklist.length > 0 && (
          <ul className="privacy-checklist-items">
            {checklist.map((item) => (
              <li key={item.id}>
                <label>
                  <input
                    type="checkbox"
                    checked={completedItems.includes(item.id)}
                    onChange={() => toggleChecklistItem(item.id)}
                    disabled={readinessLoading}
                  />
                  <span>{item.task}</span>
                </label>
              </li>
            ))}
          </ul>
        )}

        <button
          type="button"
          className="privacy-readiness-button"
          onClick={checkReadiness}
          disabled={loading || readinessLoading || checklist.length === 0}
        >
          {readinessLoading
            ? "Checking readiness..."
            : "Finish & Check Readiness"}
        </button>

        {readinessChecked && (
          <div
            className={`privacy-readiness-result ${
              checklistComplete ? "complete" : "incomplete"
            }`}
            role="status"
            aria-live="polite"
          >
            <strong>{readinessMessage}</strong>
            <p>
              {progressPercentage}% complete — {completedCount} of {totalCount}{" "}
              tasks marked complete.
            </p>
            {!checklistComplete && remainingItems.length > 0 && (
              <>
                {completedCount === 0 && (
                  <p>
                    Handover preparation is incomplete. The following tasks
                    remain:
                  </p>
                )}
                <ul>
                  {remainingItems.map((item) => (
                    <li key={item.id}>{item.task}</li>
                  ))}
                </ul>
              </>
            )}
            <p className="privacy-user-reported">
              User-reported status only; secure data erasure has not been
              independently verified.
            </p>
          </div>
        )}

        {checklistComplete && privacyNotice && (
          <p className="privacy-engine-notice">{privacyNotice}</p>
        )}
      </section>

      <p className="privacy-credentials-warning">
        Never share your passwords, one-time passcodes (OTPs), recovery codes or
        account credentials with recyclers or technicians. If you cannot safely
        complete a step, stop and seek qualified help.
      </p>
    </section>
  );
}

function purposeTitle(action) {
  const purpose = purposes.find((item) => item.value === action);
  return purpose ? `${purpose.label} handover` : "Handover";
}
