import { useEffect, useState } from "react";
import API from "../api";
import "./ComponentExchange.css";

const conditions = ["Working", "Untested", "For parts", "Damaged", "Unknown"];

const emptyListing = {
  component_name: "",
  source_device: "",
  specifications: "",
  condition: "Untested",
  image_urls: "",
  location: "",
  hazardous: false
};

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

function parseSpecifications(text) {
  const specifications = {};
  const lines = text.split(/\r?\n/).map((line) => line.trim()).filter(Boolean);

  for (const line of lines) {
    const separator = line.indexOf(":");
    if (separator <= 0 || !line.slice(separator + 1).trim()) {
      throw new Error("Enter each specification as a name: value pair.");
    }
    const name = line.slice(0, separator).trim();
    const value = line.slice(separator + 1).trim();
    specifications[name] = value;
  }
  return specifications;
}

function isHazardousListing(listing) {
  return listing.hazardous ||
    /\b(battery|lithium|capacitor|power supply|toner|lamp)\b/i.test(
      listing.component_name
    );
}

function compatibilityLabel(compatibility) {
  if (compatibility.status === "potential_match") {
    return `Potential specification match (${compatibility.matched_specifications.join(", ")})`;
  }
  if (compatibility.status === "mismatch") {
    return `Specification mismatch (${compatibility.conflicting_specifications.join(", ")})`;
  }
  if (compatibility.status === "unknown") {
    return "Not enough shared specifications to compare";
  }
  return "Compatibility not checked";
}

export default function ComponentExchange() {
  const [displayName, setDisplayName] = useState("");
  const [area, setArea] = useState("");
  const [scope, setScope] = useState("nearby");
  const [searchText, setSearchText] = useState("");
  const [matchingSpecsText, setMatchingSpecsText] = useState("");
  const [listings, setListings] = useState([]);
  const [listingMessage, setListingMessage] = useState("");
  const [draft, setDraft] = useState(emptyListing);
  const [requests, setRequests] = useState([]);
  const [requestingListingId, setRequestingListingId] = useState(null);
  const [requestMessage, setRequestMessage] = useState("");
  const [inboxLoaded, setInboxLoaded] = useState(false);
  const [loadingListings, setLoadingListings] = useState(true);
  const [loadingRequests, setLoadingRequests] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  async function loadListings(filters) {
    setLoadingListings(true);
    try {
      const data = await requestJson("/components/search", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(filters)
      });
      setListings(data.listings);
      setListingMessage(data.message);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoadingListings(false);
    }
  }

  async function refreshListings() {
    let specifications;
    try {
      specifications = parseSpecifications(matchingSpecsText);
    } catch (parseError) {
      setError(parseError.message);
      return;
    }
    setError("");
    await loadListings({
      query: searchText,
      location: area,
      prioritize_local: scope === "nearby",
      specifications
    });
  }

  async function loadRequests() {
    if (!displayName.trim()) {
      setError("Enter your display name to view requests.");
      return;
    }
    setLoadingRequests(true);
    setError("");
    try {
      const query = new URLSearchParams({ user_name: displayName.trim() });
      const data = await requestJson(`/components/requests?${query}`);
      setRequests(data.requests);
      setInboxLoaded(true);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoadingRequests(false);
    }
  }

  async function reloadExchangeData() {
    await refreshListings();
    if (inboxLoaded && displayName.trim()) {
      await loadRequests();
    }
  }

  useEffect(() => {
    loadListings({
      query: "",
      location: "",
      prioritize_local: true,
      specifications: {}
    });
  }, []);

  function updateDraft(event) {
    const { name, value, checked, type } = event.target;
    setDraft((current) => ({
      ...current,
      [name]: type === "checkbox" ? checked : value
    }));
  }

  async function createListing(event) {
    event.preventDefault();
    if (!displayName.trim()) {
      setError("Enter your display name before creating a listing.");
      return;
    }

    let specifications;
    try {
      specifications = parseSpecifications(draft.specifications);
    } catch (parseError) {
      setError(parseError.message);
      return;
    }
    const imageUrls = draft.image_urls
      .split(/\r?\n/)
      .map((url) => url.trim())
      .filter(Boolean);

    setSaving(true);
    setError("");
    setNotice("");
    try {
      const data = await requestJson("/components/listings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          component_name: draft.component_name,
          source_device: draft.source_device,
          specifications,
          condition: draft.condition,
          image_urls: imageUrls,
          owner_name: displayName.trim(),
          location: draft.location.trim(),
          hazardous: draft.hazardous
        })
      });
      setNotice(data.message);
      setDraft(emptyListing);
      await reloadExchangeData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setSaving(false);
    }
  }

  async function submitExchangeRequest(event, listingId) {
    event.preventDefault();
    if (!displayName.trim()) {
      setError("Enter your display name before requesting an exchange.");
      return;
    }

    setSaving(true);
    setError("");
    setNotice("");
    try {
      const data = await requestJson(`/components/listings/${listingId}/requests`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          requester_name: displayName.trim(),
          message: requestMessage.trim()
        })
      });
      setNotice(data.message);
      setRequestingListingId(null);
      setRequestMessage("");
      await reloadExchangeData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setSaving(false);
    }
  }

  async function decideRequest(requestId, decision) {
    setSaving(true);
    setError("");
    setNotice("");
    try {
      const data = await requestJson(
        `/components/requests/${requestId}/decision`,
        {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            decision,
            actor_name: displayName.trim()
          })
        }
      );
      setNotice(data.message);
      await reloadExchangeData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setSaving(false);
    }
  }

  async function updateLifecycle(listingId, status) {
    setSaving(true);
    setError("");
    setNotice("");
    try {
      const data = await requestJson(`/components/listings/${listingId}/status`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status, actor_name: displayName.trim() })
      });
      setNotice(data.message);
      await reloadExchangeData();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setSaving(false);
    }
  }

  const incomingRequests = requests.filter(
    (request) =>
      request.owner_name.toLowerCase() === displayName.trim().toLowerCase() &&
      request.requester_name.toLowerCase() !== displayName.trim().toLowerCase()
  );
  const outgoingRequests = requests.filter(
    (request) =>
      request.requester_name.toLowerCase() === displayName.trim().toLowerCase()
  );

  return (
    <section className="component-exchange">
      <header className="exchange-heading">
        <div>
          <span className="explorer-eyebrow">COMMUNITY RECOVERY</span>
          <h1>Component Exchange</h1>
          <p>
            Find reusable components nearby or discover listings across the
            community. Confirm compatibility and condition directly before
            arranging a handover.
          </p>
        </div>
      </header>

      <section className="exchange-identity-panel">
        <label>
          Your display name
          <input
            value={displayName}
            onChange={(event) => setDisplayName(event.target.value)}
            maxLength="80"
            placeholder="Name used for listings and exchange requests"
          />
        </label>
        <p>
          Prototype names are self-reported and are not authenticated. Do not
          enter private contact details here or in request messages.
        </p>
      </section>

      <aside className="exchange-safety-notice">
        <strong>Battery and hazardous-component safety</strong>
        <p>
          Do not offer swollen, leaking or otherwise damaged batteries for
          ordinary exchange or shipment. Follow local rules for batteries and
          hazardous parts, and arrange a safe handover with a qualified handler
          when needed.
        </p>
      </aside>

      {error && <p className="exchange-error" role="alert">{error}</p>}
      {notice && <p className="exchange-notice" role="status">{notice}</p>}

      <section className="exchange-panel">
        <div className="exchange-section-heading">
          <div>
            <span className="explorer-eyebrow">COMMUNITY LISTINGS</span>
            <h2>Find a component</h2>
            <p>
              Enter an area to bring listings with matching area text to the
              top. This prototype does not use GPS or calculate distance.
            </p>
          </div>
          <span className="exchange-count">
            {listings.length} listing{listings.length === 1 ? "" : "s"}
          </span>
        </div>

        <form
          className="exchange-search-form"
          onSubmit={(event) => {
            event.preventDefault();
            refreshListings();
          }}
        >
          <label>
            Search name or specifications
            <input
              value={searchText}
              onChange={(event) => setSearchText(event.target.value)}
              placeholder="e.g. laptop RAM"
            />
          </label>
          <label>
            Your area
            <input
              value={area}
              onChange={(event) => setArea(event.target.value)}
              placeholder="Enter your town or area"
            />
          </label>
          <label className="exchange-spec-search">
            Match specifications
            <textarea
              value={matchingSpecsText}
              onChange={(event) => setMatchingSpecsText(event.target.value)}
              placeholder={"interface: SATA\ncapacity: 512 GB"}
              rows="2"
            />
          </label>
          <div className="exchange-scope-switch" role="group" aria-label="Listing scope">
            <button
              type="button"
              className={scope === "nearby" ? "active" : ""}
              aria-pressed={scope === "nearby"}
              onClick={() => setScope("nearby")}
            >
              Nearby first
            </button>
            <button
              type="button"
              className={scope === "community" ? "active" : ""}
              aria-pressed={scope === "community"}
              onClick={() => setScope("community")}
            >
              Community-wide
            </button>
          </div>
          <button className="primary-button exchange-action" disabled={loadingListings}>
            {loadingListings ? "Searching..." : "Find components"}
          </button>
        </form>

        {listingMessage && <p className="exchange-result-message">{listingMessage}</p>}
        <p className="exchange-match-note">
          A potential specification match only compares shared key/value fields;
          verify full compatibility before exchanging. Technician-inspected /
          Verified labels require an actual inspection record; this prototype
          creates no inspection records, so listings remain User-listed /
          Untested.
        </p>

        {loadingListings ? (
          <p className="exchange-empty">Loading component listings...</p>
        ) : listings.length > 0 ? (
          <div className="exchange-listing-grid">
            {listings.map((listing) => {
              const hazardous = isHazardousListing(listing);
              const isOwner =
                displayName.trim().toLowerCase() === listing.owner_name.toLowerCase();

              return (
                <article className="exchange-listing-card" key={listing.id}>
                  {listing.image_urls.length > 0 ? (
                    <div className="exchange-images">
                      {listing.image_urls.map((imageUrl, index) => (
                        <img
                          key={imageUrl}
                          src={imageUrl}
                          alt={`${listing.component_name}, image ${index + 1}`}
                          loading="lazy"
                        />
                      ))}
                    </div>
                  ) : (
                    <div className="exchange-image-placeholder" aria-hidden="true">
                      ◇
                    </div>
                  )}

                  <div className="exchange-card-header">
                    <span className={`exchange-status ${listing.status.toLowerCase()}`}>
                      {listing.status}
                    </span>
                    {listing.local_match && (
                      <span className="exchange-local-label">Same area</span>
                    )}
                    <span className="exchange-trust">{listing.trust_label}</span>
                  </div>
                  <h3>{listing.component_name}</h3>
                  <p className="exchange-source">
                    From: {listing.source_device}
                  </p>
                  <p className="exchange-condition">
                    Condition: <strong>{listing.condition}</strong>
                  </p>
                  <p className={`exchange-compatibility ${listing.compatibility.status}`}>
                    {compatibilityLabel(listing.compatibility)}
                  </p>

                  {Object.keys(listing.specifications).length > 0 && (
                    <dl className="exchange-specifications">
                      {Object.entries(listing.specifications).map(([name, value]) => (
                        <div key={name}>
                          <dt>{name}</dt>
                          <dd>{value}</dd>
                        </div>
                      ))}
                    </dl>
                  )}

                  <div className="exchange-listing-meta">
                    <span>Listed by {listing.owner_name}</span>
                    {listing.location && <span>{listing.location}</span>}
                  </div>

                  {hazardous && (
                    <p className="exchange-hazard-warning">
                      Potentially hazardous component. Confirm safe handling and
                      local requirements before arranging a handover.
                    </p>
                  )}

                  {isOwner ? (
                    <div className="exchange-owner-actions">
                      <span>This is your listing (display name matched).</span>
                      {listing.status === "Reserved" && (
                        <button
                          type="button"
                          className="exchange-secondary-button"
                          disabled={saving}
                          onClick={() => updateLifecycle(listing.id, "Exchanged")}
                        >
                          Mark Exchanged
                        </button>
                      )}
                      {listing.status === "Exchanged" && (
                        <button
                          type="button"
                          className="exchange-secondary-button"
                          disabled={saving}
                          onClick={() => updateLifecycle(listing.id, "Reused")}
                        >
                          Mark Reused
                        </button>
                      )}
                    </div>
                  ) : (
                    <>
                      <button
                        type="button"
                        className="exchange-request-button"
                        disabled={saving || !["Available", "Requested"].includes(listing.status)}
                        onClick={() => {
                          setError("");
                          setRequestingListingId(
                            requestingListingId === listing.id ? null : listing.id
                          );
                        }}
                      >
                        {listing.status === "Available" || listing.status === "Requested"
                          ? "Request exchange"
                          : "Not available"}
                      </button>
                      {requestingListingId === listing.id && (
                        <form
                          className="exchange-request-form"
                          onSubmit={(event) => submitExchangeRequest(event, listing.id)}
                        >
                          <label>
                            Message to the listing owner (optional)
                            <textarea
                              value={requestMessage}
                              onChange={(event) => setRequestMessage(event.target.value)}
                              maxLength="1000"
                              rows="3"
                              placeholder="Share intended use and a non-sensitive note. Do not include passwords, OTPs or private contact details."
                            />
                          </label>
                          <button className="primary-button" disabled={saving}>
                            {saving ? "Sending..." : "Send request"}
                          </button>
                        </form>
                      )}
                    </>
                  )}
                </article>
              );
            })}
          </div>
        ) : (
          <div className="exchange-empty">
            <span aria-hidden="true">◇</span>
            <strong>No component listings yet</strong>
            <p>Create a listing or broaden your search to the whole community.</p>
          </div>
        )}
      </section>

      <section className="exchange-panel">
        <div className="exchange-section-heading">
          <div>
            <span className="explorer-eyebrow">LIST A COMPONENT</span>
            <h2>Offer a reusable part</h2>
            <p>
              Describe the source and known specifications accurately. Do not
              mark a component as verified unless an inspection record exists.
            </p>
          </div>
        </div>

        <form className="exchange-listing-form" onSubmit={createListing}>
          <label>
            Component name
            <input
              name="component_name"
              value={draft.component_name}
              onChange={updateDraft}
              required
              minLength="2"
              maxLength="120"
              placeholder="e.g. Laptop SSD"
            />
          </label>
          <label>
            Source device
            <input
              name="source_device"
              value={draft.source_device}
              onChange={updateDraft}
              required
              minLength="2"
              maxLength="160"
              placeholder="e.g. 2020 notebook, model if known"
            />
          </label>
          <label>
            Condition
            <select name="condition" value={draft.condition} onChange={updateDraft}>
              {conditions.map((condition) => (
                <option key={condition} value={condition}>{condition}</option>
              ))}
            </select>
          </label>
          <label>
            Area
            <input
              name="location"
              value={draft.location}
              onChange={updateDraft}
              maxLength="120"
              placeholder="Town or neighbourhood (optional)"
            />
          </label>
          <label className="exchange-wide-field">
            Specifications (one key: value per line)
            <textarea
              name="specifications"
              value={draft.specifications}
              onChange={updateDraft}
              rows="4"
              placeholder={"interface: SATA\ncapacity: 512 GB\nform factor: M.2"}
            />
          </label>
          <label className="exchange-wide-field">
            Image URLs (one HTTP/HTTPS URL per line)
            <textarea
              name="image_urls"
              value={draft.image_urls}
              onChange={updateDraft}
              rows="2"
              placeholder="https://example.com/component-photo.jpg"
            />
          </label>
          <label className="exchange-hazard-checkbox">
            <input
              type="checkbox"
              name="hazardous"
              checked={draft.hazardous}
              onChange={updateDraft}
            />
            This is a battery or potentially hazardous component
          </label>
          <button className="primary-button exchange-create-button" disabled={saving}>
            {saving ? "Saving..." : "Create listing"}
          </button>
        </form>
      </section>

      <section className="exchange-panel exchange-requests">
        <div className="exchange-section-heading">
          <div>
            <span className="explorer-eyebrow">EXCHANGE REQUESTS</span>
            <h2>Requests and handover</h2>
            <p>
              Accepting reserves a listing; users should then coordinate
              handover directly. No private contact details are stored by this
              prototype.
            </p>
          </div>
          <button
            type="button"
            className="exchange-secondary-button"
            disabled={loadingRequests}
            onClick={loadRequests}
          >
            {loadingRequests ? "Loading..." : "Load my requests"}
          </button>
        </div>

        {inboxLoaded && (
          <div className="exchange-request-groups">
            <div>
              <h3>Requests for my listings</h3>
              {incomingRequests.length === 0 ? (
                <p className="exchange-empty-copy">No incoming requests found.</p>
              ) : (
                incomingRequests.map((request) => (
                  <article className="exchange-request-card" key={request.id}>
                    <div>
                      <strong>{request.component_name}</strong>
                      <span>{request.status} · from {request.requester_name}</span>
                      {request.message && <p>{request.message}</p>}
                    </div>
                    {request.status === "Pending" && (
                      <div className="exchange-request-actions">
                        <button
                          type="button"
                          disabled={saving}
                          onClick={() => decideRequest(request.id, "accept")}
                        >
                          Accept
                        </button>
                        <button
                          type="button"
                          disabled={saving}
                          onClick={() => decideRequest(request.id, "decline")}
                        >
                          Decline
                        </button>
                      </div>
                    )}
                  </article>
                ))
              )}
            </div>

            <div>
              <h3>My requests</h3>
              {outgoingRequests.length === 0 ? (
                <p className="exchange-empty-copy">No outgoing requests found.</p>
              ) : (
                outgoingRequests.map((request) => (
                  <article className="exchange-request-card" key={request.id}>
                    <div>
                      <strong>{request.component_name}</strong>
                      <span>
                        {request.status} · listing owner: {request.owner_name}
                      </span>
                      {request.status === "Accepted" && (
                        <p>
                          Request accepted. Coordinate the handover directly
                          with the listing owner.
                        </p>
                      )}
                      {request.status === "Declined" && (
                        <p>The listing owner declined this request.</p>
                      )}
                    </div>
                  </article>
                ))
              )}
            </div>
          </div>
        )}
      </section>
    </section>
  );
}
