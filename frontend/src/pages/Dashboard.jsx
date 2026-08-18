import { useEffect, useState } from "react";

import StatCard from "../components/StatCard";
import AlertPanel from "../components/AlertPanel";
import EventLog from "../components/EventLog";


function Dashboard() {

  // ==========================================================
  // API
  // ==========================================================

  const API =
    "http://127.0.0.1:8000/api/live";


  // ==========================================================
  // STATE
  // ==========================================================

  const [stats, setStats] = useState({

    workers: 0,

    violations: 0,

    restricted: 0,

    collision: 0

  });


  const [alerts, setAlerts] = useState([]);

  const [events, setEvents] = useState([]);

  const [monitoring, setMonitoring] =
    useState(false);


  // ==========================================================
  // FETCH LIVE DATA
  // ==========================================================

  const fetchStatus = async () => {

    try {

      const response = await fetch(
        `${API}/status`,
        {
          cache: "no-store"
        }
      );


      if (!response.ok) {

        console.log(
          "Status request failed:",
          response.status
        );

        return;
      }


      const data =
        await response.json();


      console.log(
        "LIVE STATUS:",
        data
      );


      // ------------------------------------------------------
      // MONITORING
      // ------------------------------------------------------

      setMonitoring(
        Boolean(data.monitoring)
      );


      // ------------------------------------------------------
      // STATISTICS
      // ------------------------------------------------------

      if (data.stats) {

        setStats({

          workers:
            Number(
              data.stats.workers ?? 0
            ),

          violations:
            Number(
              data.stats.violations ??
              data.stats.ppe_alerts ??
              0
            ),

          restricted:
            Number(
              data.stats.restricted ??
              data.stats.zone_alerts ??
              0
            ),

          collision:
            Number(
              data.stats.collision ??
              data.stats.collision_alerts ??
              0
            )

        });

      }


      // ------------------------------------------------------
      // ALERTS
      // ------------------------------------------------------

      setAlerts(
        Array.isArray(data.alerts)
          ? data.alerts
          : []
      );


      // ------------------------------------------------------
      // EVENTS
      // ------------------------------------------------------

      setEvents(
        Array.isArray(data.events)
          ? data.events
          : []
      );


    } catch (error) {

      console.log(
        "Backend status unavailable:",
        error
      );

    }

  };


  // ==========================================================
  // POLLING
  // ==========================================================

  useEffect(() => {

    // Fetch immediately

    fetchStatus();


    // Then continuously update

    const interval = setInterval(
      fetchStatus,
      500
    );


    return () => {

      clearInterval(
        interval
      );

    };

  }, []);


  // ==========================================================
  // UI
  // ==========================================================

  return (

    <div className="page">


      {/* ======================================================
          HERO
      ====================================================== */}

      <section className="hero">

        <div>

          <div className="eyebrow">
            AI-POWERED INDUSTRIAL SAFETY
          </div>

          <h1>
            SITE AI
          </h1>

          <p>
            Intelligent computer vision for
            safer industrial environments.
          </p>

        </div>


        <div className="hero-status">

          <div
            className="hero-status-dot"
            style={{
              background:
                monitoring
                  ? "#16a36a"
                  : "#94a3b8"
            }}
          ></div>


          <div>

            <strong>

              {monitoring
                ? "Monitoring Active"
                : "Monitoring Ready"}

            </strong>

            <span>

              {monitoring
                ? "AI safety systems operational"
                : "Start Live Observe to begin"}

            </span>

          </div>

        </div>

      </section>


      {/* ======================================================
          STAT CARDS
      ====================================================== */}

      <section className="stats-grid">


        <StatCard

          title="Workers"

          value={
            stats.workers
          }

          description="Currently detected"

          icon="◉"

        />


        <StatCard

          title="PPE Violations"

          value={
            stats.violations
          }

          description="Safety equipment violations"

          icon="!"

          type="warning"

        />


        <StatCard

          title="Restricted Zones"

          value={
            stats.restricted
          }

          description="Zone violations"

          icon="⌖"

          type="danger"

        />


        <StatCard

          title="Collision Risks"

          value={
            stats.collision
          }

          description="Vehicle proximity alerts"

          icon="⚠"

          type="danger"

        />

      </section>


      {/* ======================================================
          OBSERVATION MODES
      ====================================================== */}

      <section className="section">

        <div className="section-heading">

          <div>

            <h2>
              Observation Modes
            </h2>

            <p>
              Select how you want to monitor
              the industrial environment.
            </p>

          </div>

        </div>


        <div className="mode-grid">


          <div className="mode-card">

            <div className="mode-icon live">
              ◉
            </div>

            <div className="mode-content">

              <h3>
                Live Observe
              </h3>

              <p>
                Monitor a live camera feed with
                real-time AI safety detection.
              </p>

              <div className="mode-features">

                <span>
                  ✓ Worker Tracking
                </span>

                <span>
                  ✓ PPE Detection
                </span>

                <span>
                  ✓ Collision Risk
                </span>

              </div>

            </div>

          </div>


          <div className="mode-card">

            <div className="mode-icon video">
              ▶
            </div>

            <div className="mode-content">

              <h3>
                Video Observe
              </h3>

              <p>
                Upload recorded footage and
                perform complete AI safety analysis.
              </p>

              <div className="mode-features">

                <span>
                  ✓ Video Analysis
                </span>

                <span>
                  ✓ Restricted Zones
                </span>

                <span>
                  ✓ Safety Events
                </span>

              </div>

            </div>

          </div>

        </div>

      </section>


      {/* ======================================================
          ALERTS + EVENTS
      ====================================================== */}

      <section className="dashboard-grid">

        <AlertPanel
          alerts={alerts}
        />


        <EventLog
          events={events}
        />

      </section>

    </div>

  );

}


export default Dashboard;