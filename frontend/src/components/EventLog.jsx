function EventLog({ events = [] }) {
  return (
    <div className="panel">

      <div className="panel-header">

        <div>
          <div className="panel-title">
            Event Log
          </div>

          <div className="panel-subtitle">
            Recent system events
          </div>
        </div>

        <div className="live-label">
          LIVE
        </div>

      </div>


      <div className="event-list">

        {events.length === 0 ? (

          <div className="empty-state">
            No events recorded yet.
          </div>

        ) : (

          events.map((event, index) => (

            <div
              className="event-item"
              key={index}
            >

              <div className="event-indicator"></div>

              <div className="event-content">

                <div className="event-message">
                  {event.message}
                </div>

                <div className="event-time">
                  {event.time}
                </div>

              </div>

            </div>

          ))

        )}

      </div>

    </div>
  );
}

export default EventLog;