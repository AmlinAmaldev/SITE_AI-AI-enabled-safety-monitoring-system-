import streamlit as st
import cv2
import time

from detection import ObjectDetector
from tracking import WorkerTracker

from ppe_monitor import (
    separate_objects,
    associate_ppe_violations
)

from restricted_zones import (
    check_restricted_zones,
    draw_restricted_zones
)

from collision_risk import (
    calculate_collision_risks
)

from event_logger import (
    add_event
)

from config import (
    DEFAULT_COLLISION_THRESHOLD,
    MAX_EVENT_LOGS
)


# ============================================================
# PAGE
# ============================================================

st.set_page_config(
    page_title="Site AI",
    layout="wide"
)

st.title(
    "🏗️ Site AI — Construction Site Intelligence"
)


# ============================================================
# INITIALIZE COMPONENTS
# ============================================================

detector = ObjectDetector(
    "best.pt"
)


# ============================================================
# SESSION STATE
# ============================================================

if "event_log" not in st.session_state:

    st.session_state.event_log = []


if "violation_count" not in st.session_state:

    st.session_state.violation_count = 0


if "active_zone_violations" not in st.session_state:

    st.session_state.active_zone_violations = {}


if "active_collision_risks" not in st.session_state:

    st.session_state.active_collision_risks = set()


if "active_violations" not in st.session_state:

    st.session_state.active_violations = {}


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.header(
    "Controls"
)


run = st.sidebar.toggle(
    "Start camera",
    value=False
)


confidence = st.sidebar.slider(
    "Detection confidence",
    0.1,
    0.9,
    0.4,
    0.05
)


camera_index = st.sidebar.number_input(
    "Camera index",
    0,
    5,
    0
)


# ============================================================
# FEATURES
# ============================================================

st.sidebar.subheader(
    "Safety Features"
)


enable_zone = st.sidebar.toggle(
    "Restricted zones",
    value=True
)


enable_collision = st.sidebar.toggle(
    "Vehicle proximity",
    value=True
)


collision_threshold = st.sidebar.slider(
    "Collision distance",
    30,
    300,
    DEFAULT_COLLISION_THRESHOLD,
    10
)


# ============================================================
# DASHBOARD
# ============================================================

col_video, col_dashboard = (
    st.columns([2, 1])
)


with col_video:

    video_placeholder = st.empty()

    alert_placeholder = st.empty()


with col_dashboard:

    st.subheader(
        "Live Statistics"
    )

    worker_metric = st.empty()

    violation_metric = st.empty()

    zone_metric = st.empty()

    collision_metric = st.empty()

    st.subheader(
        "Event Log"
    )

    event_placeholder = st.empty()


# ============================================================
# CAMERA
# ============================================================

if run:

    tracker = WorkerTracker()


    cap = cv2.VideoCapture(
        int(camera_index)
    )


    if not cap.isOpened():

        st.error(
            "Unable to open camera."
        )

    else:

        while run:

            ret, frame = cap.read()


            if not ret:

                st.error(
                    "Unable to read frame."
                )

                break


            # =================================================
            # DETECTION
            # =================================================

            detections = detector.detect(
                frame,
                confidence
            )


            # =================================================
            # TRACKING
            # =================================================

            tracked = tracker.update(
                detections
            )


            # =================================================
            # SEPARATE OBJECTS
            # =================================================

            (
                person_boxes,
                violation_boxes,
                vehicle_boxes
            ) = separate_objects(
                tracked,
                detector.names
            )


            # =================================================
            # FRAME ANNOTATION
            # =================================================

            annotated_frame = frame.copy()


            # =================================================
            # DRAW DETECTION BOXES
            # =================================================

            for cls_id, tid, box in zip(
                tracked.class_id,
                tracked.tracker_id,
                tracked.xyxy
            ):

                x1, y1, x2, y2 = map(
                    int,
                    box
                )

                class_name = (
                    detector.names[
                        cls_id
                    ]
                )


                cv2.rectangle(
                    annotated_frame,
                    (x1, y1),
                    (x2, y2),
                    (255, 255, 255),
                    2
                )


                cv2.putText(
                    annotated_frame,
                    f"#{tid} {class_name}",
                    (x1, max(y1 - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),
                    2
                )


            # =================================================
            # RESTRICTED ZONES
            # =================================================

            zone_violations = {}


            if enable_zone:

                (
                    zone_violations,
                    zone_coordinates
                ) = check_restricted_zones(
                    person_boxes,
                    frame.shape[1],
                    frame.shape[0]
                )


                annotated_frame = (
                    draw_restricted_zones(
                        annotated_frame,
                        zone_coordinates
                    )
                )


            # =================================================
            # COLLISION RISK
            # =================================================

            (
                collision_risks,
                collision_alerts,
                distances
            ) = calculate_collision_risks(
                person_boxes,
                vehicle_boxes,
                collision_threshold
            ) if enable_collision else (
                set(),
                [],
                {}
            )


            # =================================================
            # DRAW COLLISION WARNINGS
            # =================================================

            for (
                pid,
                vid,
                distance
            ) in collision_alerts:

                person_box = next(
                    (
                        box
                        for worker_id, box
                        in person_boxes
                        if worker_id == pid
                    ),
                    None
                )


                vehicle_box = next(
                    (
                        box
                        for vehicle_id, box
                        in vehicle_boxes
                        if vehicle_id == vid
                    ),
                    None
                )


                if (
                    person_box is None
                    or
                    vehicle_box is None
                ):

                    continue


                px1, py1, px2, py2 = map(
                    int,
                    person_box
                )


                vx1, vy1, vx2, vy2 = map(
                    int,
                    vehicle_box
                )


                pcx = (
                    px1 + px2
                ) // 2

                pcy = (
                    py1 + py2
                ) // 2


                vcx = (
                    vx1 + vx2
                ) // 2

                vcy = (
                    vy1 + vy2
                ) // 2


                cv2.line(
                    annotated_frame,
                    (pcx, pcy),
                    (vcx, vcy),
                    (0, 0, 255),
                    3
                )


                cv2.putText(
                    annotated_frame,
                    f"COLLISION RISK {distance:.0f}px",
                    (
                        px1,
                        max(
                            py1 - 15,
                            25
                        )
                    ),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 0, 255),
                    2
                )


            # =================================================
            # ZONE EVENT LOGGING
            # =================================================

            previous_zones = (
                st.session_state
                .active_zone_violations
            )


            for pid, zone in (
                zone_violations.items()
            ):

                if pid not in previous_zones:

                    st.session_state.event_log = (
                        add_event(
                            st.session_state.event_log,
                            f"🚨 {zone} Entry — Worker #{pid}",
                            MAX_EVENT_LOGS
                        )
                    )

                    st.session_state.violation_count += 1


            st.session_state.active_zone_violations = (
                zone_violations.copy()
            )


            # =================================================
            # COLLISION EVENT LOGGING
            # =================================================

            previous_collisions = (
                st.session_state
                .active_collision_risks
            )


            new_collisions = (
                collision_risks
                -
                previous_collisions
            )


            for pid, vid in new_collisions:

                st.session_state.event_log = (
                    add_event(
                        st.session_state.event_log,
                        f"🚨 Collision risk — "
                        f"Worker #{pid} near "
                        f"Vehicle #{vid}",
                        MAX_EVENT_LOGS
                    )
                )

                st.session_state.violation_count += 1


            cleared_collisions = (
                previous_collisions
                -
                collision_risks
            )


            for pid, vid in cleared_collisions:

                st.session_state.event_log = (
                    add_event(
                        st.session_state.event_log,
                        f"✅ Collision risk cleared — "
                        f"Worker #{pid} away from "
                        f"Vehicle #{vid}",
                        MAX_EVENT_LOGS
                    )
                )


            st.session_state.active_collision_risks = (
                collision_risks.copy()
            )


            # =================================================
            # PPE MONITORING
            # =================================================

            current_violations = (
                associate_ppe_violations(
                    person_boxes,
                    violation_boxes
                )
            )


            previous_violations = (
                st.session_state
                .active_violations
            )


            for pid, violations in (
                current_violations.items()
            ):

                old_violations = (
                    previous_violations
                    .get(
                        pid,
                        set()
                    )
                )


                new_violations = (
                    violations
                    -
                    old_violations
                )


                for violation in (
                    new_violations
                ):

                    st.session_state.event_log = (
                        add_event(
                            st.session_state.event_log,
                            f"{violation} — "
                            f"Worker #{pid}",
                            MAX_EVENT_LOGS
                        )
                    )

                    st.session_state.violation_count += 1


            st.session_state.active_violations = (
                current_violations.copy()
            )


            # =================================================
            # ACTIVE ALERTS
            # =================================================

            alerts = []


            for pid, zone in (
                zone_violations.items()
            ):

                alerts.append(
                    f"{zone} — Worker #{pid}"
                )


            for pid, vid, distance in (
                collision_alerts
            ):

                alerts.append(
                    f"Collision Risk — "
                    f"Worker #{pid} / "
                    f"Vehicle #{vid}"
                )


            for pid, violations in (
                current_violations.items()
            ):

                for violation in violations:

                    alerts.append(
                        f"{violation} — "
                        f"Worker #{pid}"
                    )


            # =================================================
            # DISPLAY FRAME
            # =================================================

            video_placeholder.image(
                cv2.cvtColor(
                    annotated_frame,
                    cv2.COLOR_BGR2RGB
                ),
                channels="RGB",
                use_container_width=True
            )


            # =================================================
            # ALERT DISPLAY
            # =================================================

            if alerts:

                alert_placeholder.error(
                    "⚠️ "
                    +
                    " | ".join(
                        alerts
                    )
                )

            else:

                alert_placeholder.success(
                    "✅ No active safety violations"
                )


            # =================================================
            # DASHBOARD METRICS
            # =================================================

            worker_metric.metric(
                "Workers",
                len(person_boxes)
            )


            violation_metric.metric(
                "Total Violations",
                st.session_state.violation_count
            )


            zone_metric.metric(
                "Restricted Zone Workers",
                len(zone_violations)
            )


            collision_metric.metric(
                "Collision Risks",
                len(collision_risks)
            )


            # =================================================
            # EVENT LOG
            # =================================================

            event_placeholder.write(
                "\n".join(
                    st.session_state.event_log
                )
                if st.session_state.event_log
                else "No events yet."
            )


            time.sleep(0.03)


        cap.release()


else:

    st.info(
        "Toggle 'Start camera' to begin."
    )