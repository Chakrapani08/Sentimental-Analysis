function FileIcon() {
  return (
    <svg className="chrome-tab-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" />
      <polyline points="14 2 14 8 20 8" />
      <line x1="16" y1="13" x2="8" y2="13" />
      <line x1="16" y1="17" x2="8" y2="17" />
      <polyline points="10 9 9 9 8 9" />
    </svg>
  );
}

function PlusTabIcon() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round">
      <line x1="12" y1="5" x2="12" y2="19" />
      <line x1="5" y1="12" x2="19" y2="12" />
    </svg>
  );
}

export default function DatasetTabs({ tabs, activeTabId, onSelectTab, onCloseTab, onNewUpload }) {
  if (!tabs || tabs.length === 0) return null;

  return (
    <div className="chrome-tab-bar">
      <div className="chrome-tabs-row">
        {tabs.map((tab, idx) => {
          const isActive = tab.id === activeTabId;
          const nextIsActive = tabs[idx + 1]?.id === activeTabId;
          return (
            <div key={tab.id} style={{ display: "flex", alignItems: "center", position: "relative" }}>
              <div
                className={`chrome-tab ${isActive ? "is-active" : ""}`}
                onClick={() => onSelectTab(tab.id)}
                title={tab.fileName}
              >
                <FileIcon />
                <span className="chrome-tab-title">{tab.fileName || "Dataset"}</span>
                
                <button
                  type="button"
                  className="chrome-tab-close"
                  onClick={(e) => {
                    e.stopPropagation();
                    onCloseTab(tab.id);
                  }}
                  title="Close Tab"
                >
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
                    <line x1="18" y1="6" x2="6" y2="18" />
                    <line x1="6" y1="6" x2="18" y2="18" />
                  </svg>
                </button>
              </div>

              {/* Chrome tab separator line */}
              {!isActive && !nextIsActive && idx < tabs.length - 1 && (
                <div className="chrome-tab-separator" />
              )}
            </div>
          );
        })}

        {/* Plus New Tab Button */}
        <button
          type="button"
          className="chrome-new-tab-btn"
          onClick={onNewUpload}
          title="New Tab"
        >
          <PlusTabIcon />
        </button>
      </div>
    </div>
  );
}
