import time


def create_event(
    message
):

    timestamp = time.strftime(
        "%H:%M:%S"
    )

    return (
        f"{timestamp} — {message}"
    )


def add_event(
    event_log,
    message,
    max_events=15
):

    event = create_event(
        message
    )

    event_log.insert(
        0,
        event
    )

    return event_log[
        :max_events
    ]