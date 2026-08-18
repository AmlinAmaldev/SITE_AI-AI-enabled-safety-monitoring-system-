function Navbar({ activePage, setActivePage }) {
  return (
    <nav className="navbar">

      <div className="navbar-brand">
        <div className="brand-icon">
          S
        </div>

        <div>
          <div className="brand-name">
            SITE AI
          </div>

          <div className="brand-subtitle">
            INDUSTRIAL SAFETY INTELLIGENCE
          </div>
        </div>
      </div>


      <div className="nav-links">

        <button
          className={`nav-link ${
            activePage === "dashboard" ? "active" : ""
          }`}
          onClick={() => setActivePage("dashboard")}
        >
          Dashboard
        </button>


        <button
          className={`nav-link ${
            activePage === "live" ? "active" : ""
          }`}
          onClick={() => setActivePage("live")}
        >
          <span className="status-dot"></span>
          Live Observe
        </button>


        <button
          className={`nav-link ${
            activePage === "video" ? "active" : ""
          }`}
          onClick={() => setActivePage("video")}
        >
          Video Observe
        </button>

      </div>


      <div className="system-status">
        <span className="online-dot"></span>

        <div>
          <div className="status-title">
            SYSTEM ONLINE
          </div>

          <div className="status-subtitle">
            AI monitoring active
          </div>
        </div>
      </div>

    </nav>
  );
}

export default Navbar;