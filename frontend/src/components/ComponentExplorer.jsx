
import { useMemo, useState } from "react";
import { componentData } from "../data/componentData";
import "./ComponentExplorer.css";

const laptopPositions = {
  battery: { x: 350, y: 320 },
  ram: { x: 275, y: 205 },
  ssd: { x: 415, y: 205 },
  display: { x: 350, y: 75 },
  cooling_fan: { x: 490, y: 205 },
  keyboard: { x: 350, y: 270 },
  motherboard: { x: 350, y: 220 }
};

const mobilePositions = {
  battery: { x: 350, y: 260 },
  display: { x: 350, y: 100 },
  camera: { x: 260, y: 170 },
  speaker: { x: 440, y: 170 },
  charging_port: { x: 350, y: 370 },
  motherboard: { x: 350, y: 215 }
};

const statusLabels = {
  reusable: "Potentially reusable",
  inspection: "Inspection required",
  professional: "Professional inspection",
  restricted: "Special handling required"
};

function LaptopDiagram({ selected, onSelect, suggestedComponents = [] }) {
  const points = laptopPositions;

  return (
    <svg viewBox="0 0 700 430" className="component-svg">
      <rect x="180" y="15" width="340" height="185" rx="13"
        fill="#dce8df" stroke="#365b46" strokeWidth="5" />
      <rect x="195" y="30" width="310" height="155" rx="5"
        fill="#b8cbbd" stroke="#52745c" strokeWidth="2" />
      <circle cx="350" cy="22" r="3" fill="#52745c" />

      <path d="M150 205 L550 205 L610 350 Q615 365 595 370 L105 370 Q85 365 90 350 Z"
        fill="#d5e3d8" stroke="#365b46" strokeWidth="5" />
      <path d="M205 225 L495 225 L515 310 L185 310 Z"
        fill="#b3c9b9" stroke="#52745c" strokeWidth="2" />
      <rect x="285" y="320" width="130" height="25" rx="8"
        fill="#a0b9a6" stroke="#52745c" strokeWidth="2" />

      <g fill="#789c82" opacity="0.75">
        {Array.from({ length: 5 }).map((_, i) => (
          <rect key={i} x={215 + i * 55} y="238" width="40" height="5" rx="2" />
        ))}
        {Array.from({ length: 5 }).map((_, i) => (
          <rect key={i} x={215 + i * 55} y="253" width="40" height="5" rx="2" />
        ))}
        {Array.from({ length: 5 }).map((_, i) => (
          <rect key={i} x={215 + i * 55} y="268" width="40" height="5" rx="2" />
        ))}
      </g>

      <g>
        <rect x="235" y="160" width="230" height="90" rx="8"
          fill="#7b9b83" stroke="#365b46" strokeWidth="2" />
        <rect x="250" y="174" width="65" height="35" rx="4" fill="#dce8df" />
        <rect x="325" y="174" width="65" height="35" rx="4" fill="#dce8df" />
        <circle cx="425" cy="194" r="25" fill="#dce8df" stroke="#365b46" strokeWidth="2" />
        <circle cx="425" cy="194" r="8" fill="#7b9b83" />
        <rect x="265" y="215" width="65" height="25" rx="4" fill="#b6c9b9" />
        <rect x="345" y="215" width="65" height="25" rx="4" fill="#b6c9b9" />
        <rect x="315" y="275" width="70" height="30" rx="5" fill="#8ba993" stroke="#365b46" />
        <rect x="440" y="275" width="65" height="30" rx="5" fill="#8ba993" stroke="#365b46" />
        <rect x="240" y="275" width="65" height="30" rx="5" fill="#8ba993" stroke="#365b46" />
      </g>

      {Object.entries(points).map(([id, point]) => (
        <g key={id}
          className={`component-hotspot ${
              selected === id ? "selected" : ""
          } ${suggestedComponents.includes(id) ? "ai-suggested" : ""}`}
          onClick={() => onSelect(id)}
          role="button"
          tabIndex="0"
          aria-label={`Select ${id}`}
          onKeyDown={(event) => {
            if (event.key === "Enter" || event.key === " ") onSelect(id);
          }}
        >
          <circle cx={point.x} cy={point.y} r="16" />
          <circle cx={point.x} cy={point.y} r="5" />
        </g>
      ))}
    </svg>
  );
}

function MobileDiagram({ selected, onSelect, suggestedComponents = [] }) {
  return (
    <svg viewBox="0 0 700 430" className="component-svg">
      <rect x="240" y="15" width="220" height="400" rx="35"
        fill="#dce8df" stroke="#365b46" strokeWidth="6" />
      <rect x="255" y="45" width="190" height="335" rx="18"
        fill="#b8cbbd" stroke="#52745c" strokeWidth="2" />
      <rect x="315" y="25" width="70" height="6" rx="3" fill="#52745c" />
      <circle cx="350" cy="395" r="7" fill="#789c82" />

      <rect x="275" y="75" width="150" height="100" rx="8"
        fill="#91ae98" stroke="#365b46" strokeWidth="2" />
      <rect x="280" y="185" width="140" height="130" rx="8"
        fill="#789c82" stroke="#365b46" strokeWidth="2" />
      <circle cx="300" cy="100" r="12" fill="#dce8df" />
      <circle cx="330" cy="100" r="12" fill="#dce8df" />
      <circle cx="350" cy="250" r="35" fill="#dce8df" stroke="#365b46" strokeWidth="2" />
      <rect x="310" y="340" width="80" height="12" rx="4" fill="#789c82" />

      {Object.entries(mobilePositions).map(([id, point]) => (
        <g key={id}
          className={`component-hotspot ${
               selected === id ? "selected" : ""
          } ${suggestedComponents.includes(id) ? "ai-suggested" : ""}`}
          onClick={() => onSelect(id)}
          role="button"
          tabIndex="0"
          aria-label={`Select ${id}`}
          onKeyDown={(event) => {
            if (event.key === "Enter" || event.key === " ") onSelect(id);
          }}
        >
          <circle cx={point.x} cy={point.y} r="16" />
          <circle cx={point.x} cy={point.y} r="5" />
        </g>
      ))}
    </svg>
  );
}

export default function ComponentExplorer({
  deviceType = "laptop",
  suggestedComponents = [],
  onComponentSelect
}) {
  const [device, setDevice] = useState(deviceType);
  const [selectedId, setSelectedId] = useState("");
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("all");
  const [zoom, setZoom] = useState(1);

  const components = componentData[device] || [];

  const filteredComponents = useMemo(() => {
    return components.filter((item) => {
      const matchesSearch =
        item.name.toLowerCase().includes(search.toLowerCase()) ||
        item.category.toLowerCase().includes(search.toLowerCase());

      const matchesFilter =
        filter === "all" || item.status === filter;

      return matchesSearch && matchesFilter;
    });
  }, [components, search, filter]);

  const selectedComponent = components.find(
    (item) => item.id === selectedId
  );

  function selectComponent(id) {
    setSelectedId(id);
    const component = components.find((item) => item.id === id);
    if (component && onComponentSelect) onComponentSelect(component);
  }

  return (
    <section className="component-explorer">
      <div className="explorer-heading">
        <div>
          <span className="explorer-eyebrow">RECOVERY INTELLIGENCE</span>
          <h2>Interactive Component Explorer</h2>
          <p>Explore device components and discover their recovery potential.</p>
        </div>
      </div>

      <div className="explorer-toolbar">
        <div className="device-switch">
          <button
            className={device === "laptop" ? "active" : ""}
            onClick={() => {
              setDevice("laptop");
              setSelectedId("");
              setZoom(1);
            }}
          >
            Laptop
          </button>
          <button
            className={device === "mobile" ? "active" : ""}
            onClick={() => {
              setDevice("mobile");
              setSelectedId("");
              setZoom(1);
            }}
          >
            Smartphone
          </button>
        </div>

        <div className="zoom-controls">
          <button onClick={() => setZoom(Math.max(0.75, zoom - 0.1))}>
            −
          </button>
          <span>{Math.round(zoom * 100)}%</span>
          <button onClick={() => setZoom(Math.min(1.5, zoom + 0.1))}>
            +
          </button>
          <button onClick={() => setZoom(1)}>Reset</button>
        </div>
      </div>

      <div className="explorer-layout">
        <div className="diagram-card">
          <div className="diagram-title">
            <strong>{device === "laptop" ? "Laptop internals" : "Smartphone internals"}</strong>
            <span>Click a highlighted point to explore</span>
          </div>

          <div className="diagram-stage">
            <div
              className="diagram-zoom"
              style={{ transform: `scale(${zoom})` }}
            >
              {device === "laptop" ? (
                <LaptopDiagram selected={selectedId} onSelect={selectComponent} suggestedComponents={suggestedComponents}/>
              ) : (
                <MobileDiagram selected={selectedId} onSelect={selectComponent} suggestedComponents={suggestedComponents} />
              )}
            </div>
          </div>

          <div className="diagram-legend">
            <span><i className="legend-dot" /> Selectable component</span>
            <span><i className="legend-dot selected-dot" /> Selected component</span>
          </div>
        </div>

        <aside className="component-panel">
          <h3>Component details</h3>

          {selectedComponent ? (
            <>
              <h2>{selectedComponent.name}</h2>
              <span className={`status-pill ${selectedComponent.status}`}>
                {statusLabels[selectedComponent.status]}
              </span>

              {suggestedComponents.includes(selectedComponent.id) && (
                <p className="ai-suggestion">
                  AI-suggested component — inspection is still required.
                </p>
              )}

              <div className="detail-section">
                <strong>Function</strong>
                <p>{selectedComponent.function}</p>
              </div>

              <div className="detail-section">
                <strong>Reuse potential</strong>
                <p>{selectedComponent.reuse}</p>
              </div>

              <div className="detail-section">
                <strong>Inspection checklist</strong>
                <ul>
                  {selectedComponent.checks.map((check) => (
                    <li key={check}>{check}</li>
                  ))}
                </ul>
              </div>

              <div className="detail-section">
                <strong>Compatibility</strong>
                <p>{selectedComponent.compatibility}</p>
              </div>

              <div className="detail-section safety-section">
                <strong>Safety precautions</strong>
                <p>{selectedComponent.safety}</p>
              </div>

              <div className="detail-section">
                <strong>Suggested next route</strong>
                <p>{selectedComponent.route}</p>
              </div>
            </>
          ) : (
            <div className="empty-selection">
              <span>◎</span>
              <strong>No component selected</strong>
              <p>Choose a highlighted point on the diagram or select a component from the list.</p>
            </div>
          )}
        </aside>
      </div>

      <div className="component-library">
        <div className="library-heading">
          <div>
            <h3>Component library</h3>
            <p>{filteredComponents.length} components available</p>
          </div>
        </div>

        <input
          type="text"
          placeholder="Search components..."
          value={search}
          onChange={(event) => setSearch(event.target.value)}
        />

        <div className="filter-buttons">
          {[
            ["all", "All"],
            ["reusable", "Reusable potential"],
            ["inspection", "Inspection"],
            ["professional", "Professional"]
          ].map(([value, label]) => (
            <button
              key={value}
              className={filter === value ? "active" : ""}
              onClick={() => setFilter(value)}
            >
              {label}
            </button>
          ))}
        </div>

        <div className="component-list">
          {filteredComponents.map((item) => (
            <button
              key={item.id}
              className={`component-list-item ${selectedId === item.id ? "active" : ""}`}
              onClick={() => selectComponent(item.id)}
            >
              <span>
                <strong>{item.name}</strong>
                <small>{item.category}</small>
              </span>
              <span className={`status-dot ${item.status}`} />
            </button>
          ))}
          {filteredComponents.length === 0 && (
            <p className="no-results">No matching components found.</p>
          )}
        </div>
      </div>
    </section>
  );
}
