function AlertPanel({ alerts = [] }) {
  return (
    <div className="panel">

      <div className="panel-header">

        <div>
          <div className="panel-title">
            Safety Alerts
          </div>

          <div className="panel-subtitle">
            Real-time safety violations
          </div>
        </div>

        <div className="alert-count">
          {alerts.length}
        </div>

      </div>


      <div className="alert-list">

        {alerts.length === 0 ? (

          <div className="empty-state">
            <div className="empty-icon">
              ✓
            </div>

            <div>
              No active safety alerts
            </div>
          </div>

        ) : (

          alerts.map((alert, index) => (

            <div
              className="alert-item"
              key={index}
            >

              <div className="alert-icon">
                !
              </div>

              <div className="alert-content">

                <div className="alert-message">
                  {alert.message}
                </div>

                <div className="alert-time">
                  {alert.time}
                </div>

              </div>

            </div>

          ))

        )}

      </div>

    </div>
  );
}

export default AlertPanel;