import { useEffect, useState } from "react";

function LiveObserve() {

  const [monitoring, setMonitoring] = useState(false);

  const [starting, setStarting] = useState(false);

  const [stopping, setStopping] = useState(false);


  const API = "http://127.0.0.1:8000/api/live";


  // ==========================================================
  // GET CURRENT STATUS
  // ==========================================================

  const fetchStatus = async () => {

    try {

      const response = await fetch(
        `${API}/status`
      );

      if (!response.ok) {
        return;
      }

      const data =
        await response.json();

      setMonitoring(
        Boolean(data.monitoring)
      );

    } catch (error) {

      console.log(
        "Status unavailable:",
        error
      );

    }

  };


  // ==========================================================
  // START MONITORING
  // ==========================================================

  const startMonitoring = async () => {

    if (starting) {
      return;
    }

    setStarting(true);

    try {

      const response = await fetch(
        `${API}/start`,
        {
          method: "POST"
        }
      );

      if (!response.ok) {

        console.error(
          "Unable to start monitoring"
        );

        return;
      }

      const data =
        await response.json();

      console.log(
        "Monitoring started:",
        data
      );

      setMonitoring(true);

    } catch (error) {

      console.error(
        "Start monitoring error:",
        error
      );

    } finally {

      setStarting(false);

    }

  };


  // ==========================================================
  // STOP MONITORING
  // ==========================================================

  const stopMonitoring = async () => {

    if (stopping) {
      return;
    }

    setStopping(true);

    try {

      const response = await fetch(
        `${API}/stop`,
        {
          method: "POST"
        }
      );

      if (!response.ok) {

        console.error(
          "Unable to stop monitoring"
        );

        return;
      }

      const data =
        await response.json();

      console.log(
        "Monitoring stopped:",
        data
      );

      setMonitoring(false);

    } catch (error) {

      console.error(
        "Stop monitoring error:",
        error
      );

    } finally {

      setStopping(false);

    }

  };


  // ==========================================================
  // INITIAL STATUS
  // ==========================================================

  useEffect(() => {

    fetchStatus();

  }, []);


  // ==========================================================
  // CLEANUP WHEN LEAVING PAGE
  // ==========================================================

  useEffect(() => {

    return () => {

      // IMPORTANT:
      // When leaving Live Observe,
      // tell backend to stop camera.

      fetch(
        `${API}/stop`,
        {
          method: "POST",
          keepalive: true
        }
      ).catch(() => {});

    };

  }, []);


  return (

    <div className="page">

      {/* ======================================================
          HEADER
      ====================================================== */}

      <div className="page-header">

        <div>

          <div className="eyebrow">
            REAL-TIME MONITORING
          </div>

          <h1>
            Live Observe
          </h1>

          <p>
            Monitor industrial safety conditions
            using a live camera feed.
          </p>

        </div>


        <div
          className={
            `monitoring-badge ${
              monitoring
                ? "active"
                : ""
            }`
          }
        >

          <span></span>

          {monitoring
            ? "MONITORING ACTIVE"
            : "MONITORING READY"}

        </div>

      </div>


      {/* ======================================================
          MAIN LAYOUT
      ====================================================== */}

      <div className="live-layout">


        {/* ====================================================
            VIDEO
        ==================================================== */}

        <div className="video-panel">

          <div className="video-header">

            <span>
              LIVE CAMERA
            </span>

            {monitoring && (

              <span className="recording">
                ● LIVE
              </span>

            )}

          </div>


          <div className="video-container">

            {monitoring ? (

              <img
                key="live-stream"
                src={
                  `${API}/stream`
                }
                alt="Live AI monitoring stream"
              />

            ) : (

              <div className="camera-placeholder">

                <div className="camera-icon">
                  ◉
                </div>

                <h3>
                  Live Monitoring Ready
                </h3>

                <p>
                  Start monitoring to view
                  the AI-processed camera feed.
                </p>

              </div>

            )}

          </div>


          {/* ==================================================
              CONTROLS
          ================================================== */}

          <div className="video-controls">

            {!monitoring ? (

              <button
                className="primary-button"
                onClick={
                  startMonitoring
                }
                disabled={starting}
              >

                {starting
                  ? "Starting..."
                  : "Start Live Observation"}

              </button>

            ) : (

              <button
                className="danger-button"
                onClick={
                  stopMonitoring
                }
                disabled={stopping}
              >

                {stopping
                  ? "Stopping..."
                  : "Stop Observation"}

              </button>

            )}

          </div>

        </div>


        {/* ====================================================
            RIGHT SIDE
        ==================================================== */}

        <div className="live-info">


          {/* ==================================================
              AI MONITORING
          ================================================== */}

          <div className="panel">

            <div className="panel-title">
              AI Monitoring
            </div>

            <div className="panel-subtitle">
              Active safety modules
            </div>


            <div className="module-list">

              <div className="module-item">
                <span>✓</span>
                Object Detection
              </div>

              <div className="module-item">
                <span>✓</span>
                Worker Tracking
              </div>

              <div className="module-item">
                <span>✓</span>
                PPE Monitoring
              </div>

              <div className="module-item">
                <span>✓</span>
                Restricted Zones
              </div>

              <div className="module-item">
                <span>✓</span>
                Collision Risk
              </div>

            </div>

          </div>


          {/* ==================================================
              SYSTEM STATUS
          ================================================== */}

          <div className="panel">

            <div className="panel-title">
              System Status
            </div>


            <div className="system-stat">

              <span>
                Camera
              </span>

              <strong>
                {monitoring
                  ? "ACTIVE"
                  : "READY"}
              </strong>

            </div>


            <div className="system-stat">

              <span>
                AI Engine
              </span>

              <strong className="success">
                ONLINE
              </strong>

            </div>


            <div className="system-stat">

              <span>
                Tracking
              </span>

              <strong className="success">
                READY
              </strong>

            </div>

          </div>

        </div>

      </div>

    </div>

  );

}

export default LiveObserve;