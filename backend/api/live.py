# ============================================================
# SITE AI - LIVE MONITORING API
# ============================================================

import cv2
import time
import threading

from collections import deque
from datetime import datetime

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from ultralytics import YOLO


# ============================================================
# ROUTER
# ============================================================

router = APIRouter()


# ============================================================
# MODEL
# ============================================================

MODEL_PATH = "backend/best.pt"

model = YOLO(MODEL_PATH)


# ============================================================
# CLASS DEFINITIONS
# ============================================================

WORKER_CLASS = "Person"

PPE_VIOLATION_CLASSES = {
    "NO-Hardhat",
    "NO-Mask",
    "NO-Safety Vest"
}

VEHICLE_CLASSES = {
    "vehicle",
    "machinery"
}


# ============================================================
# CAMERA STATE
# ============================================================

camera = None

camera_lock = threading.Lock()

latest_frame = None

monitoring = False

worker_thread = None

stop_event = threading.Event()


# ============================================================
# LIVE STATISTICS
# ============================================================

live_stats = {
    "workers": 0,
    "violations": 0,
    "restricted": 0,
    "collision": 0,
    "vehicles": 0,
    "ppe_alerts": 0,
    "zone_alerts": 0,
    "collision_alerts": 0,
    "timestamp": None
}


# ============================================================
# ALERTS / EVENTS
# ============================================================

alerts = deque(maxlen=20)

events = deque(maxlen=30)

last_event_time = {}

EVENT_COOLDOWN = 2.0


# ============================================================
# RESTRICTED ZONES
# ============================================================

CIRCLE_ZONE_CENTER_X = 0.20
CIRCLE_ZONE_CENTER_Y = 0.25
CIRCLE_ZONE_RADIUS = 0.13

RECT_ZONE_X1 = 0.65
RECT_ZONE_Y1 = 0.60
RECT_ZONE_X2 = 0.95
RECT_ZONE_Y2 = 0.90


# ============================================================
# RESET STATISTICS
# ============================================================

def reset_statistics():

    global live_stats

    live_stats = {
        "workers": 0,
        "violations": 0,
        "restricted": 0,
        "collision": 0,
        "vehicles": 0,
        "ppe_alerts": 0,
        "zone_alerts": 0,
        "collision_alerts": 0,
        "timestamp": None
    }


# ============================================================
# EVENT LOGGER
# ============================================================

def log_event(
    event_type,
    message,
    severity="warning"
):

    now = time.time()

    key = f"{event_type}:{message}"

    # Prevent same event every frame
    if key in last_event_time:

        if now - last_event_time[key] < EVENT_COOLDOWN:
            return

    last_event_time[key] = now

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    event = {
        "type": event_type,
        "message": message,
        "severity": severity,
        "timestamp": timestamp
    }

    events.appendleft(event)

    if severity in ["danger", "warning"]:
        alerts.appendleft(event)

    print(
        f"[EVENT] {timestamp} | "
        f"{event_type} | "
        f"{message}"
    )


# ============================================================
# ZONE CHECK
# ============================================================

def point_inside_zones(
    x,
    y,
    width,
    height
):

    nx = x / width
    ny = y / height

    # ----------------------------
    # Circle zone
    # ----------------------------

    dx = (
        nx -
        CIRCLE_ZONE_CENTER_X
    )

    dy = (
        ny -
        CIRCLE_ZONE_CENTER_Y
    )

    distance = (
        dx * dx +
        dy * dy
    ) ** 0.5

    if distance <= CIRCLE_ZONE_RADIUS:
        return True

    # ----------------------------
    # Rectangle zone
    # ----------------------------

    if (
        RECT_ZONE_X1 <= nx <= RECT_ZONE_X2
        and
        RECT_ZONE_Y1 <= ny <= RECT_ZONE_Y2
    ):
        return True

    return False


# ============================================================
# COLLISION CHECK
# ============================================================

def check_collision(
    worker_boxes,
    vehicle_boxes
):

    collision_count = 0

    threshold = 100

    for worker in worker_boxes:

        wx1, wy1, wx2, wy2 = worker

        wcx = (
            wx1 + wx2
        ) / 2

        wcy = (
            wy1 + wy2
        ) / 2

        for vehicle in vehicle_boxes:

            vx1, vy1, vx2, vy2 = vehicle

            vcx = (
                vx1 + vx2
            ) / 2

            vcy = (
                vy1 + vy2
            ) / 2

            distance = (
                (wcx - vcx) ** 2
                +
                (wcy - vcy) ** 2
            ) ** 0.5

            if distance < threshold:

                collision_count += 1

    return collision_count


# ============================================================
# PROCESS FRAME
# ============================================================

def process_frame(frame):

    global live_stats

    height, width = frame.shape[:2]

    # ========================================================
    # YOLO
    # ========================================================

    results = model(
        frame,
        verbose=False
    )

    result = results[0]

    worker_boxes = []

    vehicle_boxes = []

    worker_count = 0

    ppe_count = 0

    zone_count = 0

    vehicle_count = 0


    # ========================================================
    # DETECTIONS
    # ========================================================

    if result.boxes is not None:

        for box in result.boxes:

            cls_id = int(
                box.cls[0]
            )

            confidence = float(
                box.conf[0]
            )

            class_name = model.names[
                cls_id
            ]


            # Confidence threshold

            if confidence < 0.35:
                continue


            x1, y1, x2, y2 = map(
                int,
                box.xyxy[0]
            )


            # ====================================================
            # WORKER
            # ====================================================

            if class_name == WORKER_CLASS:

                worker_count += 1

                worker_boxes.append(
                    (
                        x1,
                        y1,
                        x2,
                        y2
                    )
                )


            # ====================================================
            # VEHICLE / MACHINERY
            # ====================================================

            if class_name in VEHICLE_CLASSES:

                vehicle_count += 1

                vehicle_boxes.append(
                    (
                        x1,
                        y1,
                        x2,
                        y2
                    )
                )


            # ====================================================
            # PPE VIOLATION
            # ====================================================

            if class_name in PPE_VIOLATION_CLASSES:

                ppe_count += 1

                log_event(
                    "PPE",
                    f"PPE violation detected: {class_name}",
                    "danger"
                )


            # ====================================================
            # DRAW DETECTION
            # ====================================================

            is_violation = (
                class_name
                in PPE_VIOLATION_CLASSES
            )

            box_color = (
                (0, 0, 255)
                if is_violation
                else
                (0, 255, 0)
            )

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                box_color,
                2
            )

            cv2.putText(
                frame,
                f"{class_name} {confidence:.2f}",
                (
                    x1,
                    max(y1 - 8, 20)
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                box_color,
                2
            )


    # ========================================================
    # RESTRICTED ZONE
    # ========================================================

    for worker_box in worker_boxes:

        x1, y1, x2, y2 = worker_box

        center_x = int(
            (x1 + x2) / 2
        )

        center_y = int(
            (y1 + y2) / 2
        )

        inside_zone = point_inside_zones(
            center_x,
            center_y,
            width,
            height
        )

        if inside_zone:

            zone_count += 1

            log_event(
                "ZONE",
                "Worker entered restricted zone",
                "danger"
            )


    # ========================================================
    # COLLISION RISK
    # ========================================================

    collision_count = check_collision(
        worker_boxes,
        vehicle_boxes
    )

    if collision_count > 0:

        log_event(
            "COLLISION",
            "Worker and vehicle are in close proximity",
            "danger"
        )


    # ========================================================
    # DRAW CIRCLE RESTRICTED ZONE
    # ========================================================

    circle_center = (
        int(
            width *
            CIRCLE_ZONE_CENTER_X
        ),
        int(
            height *
            CIRCLE_ZONE_CENTER_Y
        )
    )

    circle_radius = int(
        width *
        CIRCLE_ZONE_RADIUS
    )

    cv2.circle(
        frame,
        circle_center,
        circle_radius,
        (0, 165, 255),
        3
    )

    cv2.putText(
        frame,
        "RESTRICTED ZONE",
        (
            circle_center[0]
            - circle_radius,

            circle_center[1]
            - circle_radius
            - 10
        ),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 165, 255),
        2
    )


    # ========================================================
    # DRAW RECTANGLE RESTRICTED ZONE
    # ========================================================

    rx1 = int(
        width *
        RECT_ZONE_X1
    )

    ry1 = int(
        height *
        RECT_ZONE_Y1
    )

    rx2 = int(
        width *
        RECT_ZONE_X2
    )

    ry2 = int(
        height *
        RECT_ZONE_Y2
    )

    cv2.rectangle(
        frame,
        (rx1, ry1),
        (rx2, ry2),
        (0, 165, 255),
        3
    )

    cv2.putText(
        frame,
        "RESTRICTED ZONE",
        (
            rx1,
            ry1 - 10
        ),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 165, 255),
        2
    )


    # ========================================================
    # INFORMATION PANEL
    # ========================================================

    cv2.rectangle(
        frame,
        (20, 20),
        (410, 220),
        (20, 20, 20),
        -1
    )

    information = [

        f"Workers: {worker_count}",

        f"Vehicles: {vehicle_count}",

        f"PPE Alerts: {ppe_count}",

        f"Zone Alerts: {zone_count}",

        f"Collision Risks: {collision_count}"

    ]

    y = 55

    for text in information:

        cv2.putText(
            frame,
            text,
            (40, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.75,
            (255, 255, 255),
            2
        )

        y += 34


    # ========================================================
    # UPDATE GLOBAL STATE
    # ========================================================

    live_stats = {

        "workers":
            worker_count,

        "violations":
            ppe_count,

        "restricted":
            zone_count,

        "collision":
            collision_count,

        "vehicles":
            vehicle_count,

        "ppe_alerts":
            ppe_count,

        "zone_alerts":
            zone_count,

        "collision_alerts":
            collision_count,

        "timestamp":
            datetime.now().isoformat()
    }


    return frame


# ============================================================
# CAMERA WORKER
# ============================================================

def camera_worker():

    global camera
    global latest_frame
    global monitoring

    print(
        "SITE AI camera worker started."
    )

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():

        print(
            "ERROR: Unable to open camera."
        )

        monitoring = False

        return


    camera.set(
        cv2.CAP_PROP_FRAME_WIDTH,
        1280
    )

    camera.set(
        cv2.CAP_PROP_FRAME_HEIGHT,
        720
    )


    try:

        while not stop_event.is_set():

            success, frame = camera.read()

            if not success:

                print(
                    "Camera frame read failed."
                )

                time.sleep(0.1)

                continue


            try:

                processed_frame = process_frame(
                    frame
                )

                with camera_lock:

                    latest_frame = (
                        processed_frame.copy()
                    )


            except Exception as error:

                print(
                    "AI processing error:",
                    error
                )


            time.sleep(0.03)


    finally:

        print(
            "Releasing camera..."
        )

        camera.release()

        camera = None

        monitoring = False

        print(
            "SITE AI camera worker stopped."
        )


# ============================================================
# START MONITORING
# ============================================================

def start_monitoring():

    global monitoring
    global worker_thread
    global latest_frame

    if monitoring:

        return


    # Remove old frame

    with camera_lock:

        latest_frame = None


    stop_event.clear()

    monitoring = True


    worker_thread = threading.Thread(
        target=camera_worker,
        daemon=True
    )

    worker_thread.start()


    print(
        "SITE AI monitoring STARTED."
    )


# ============================================================
# STOP MONITORING
# ============================================================

def stop_monitoring():

    global monitoring
    global worker_thread
    global latest_frame
    global camera

    print(
        "SITE AI monitoring STOP requested."
    )

    # Signal worker thread

    stop_event.set()

    monitoring = False


    # Release camera

    if camera is not None:

        try:

            camera.release()

        except Exception as error:

            print(
                "Camera release error:",
                error
            )

        camera = None


    # Clear latest frame

    with camera_lock:

        latest_frame = None


    # Wait briefly for thread

    if (
        worker_thread is not None
        and worker_thread.is_alive()
    ):

        worker_thread.join(
            timeout=1.5
        )


    worker_thread = None


    # Reset current stats

    reset_statistics()


    print(
        "SITE AI monitoring STOPPED."
    )


# ============================================================
# FRAME GENERATOR
# ============================================================

def generate_frames():

    global latest_frame

    while True:

        # If monitoring has stopped,
        # end the stream.

        if not monitoring:

            break


        with camera_lock:

            if latest_frame is None:

                frame = None

            else:

                frame = latest_frame.copy()


        if frame is None:

            time.sleep(0.05)

            continue


        success, encoded = cv2.imencode(
            ".jpg",
            frame
        )

        if not success:

            continue


        frame_bytes = encoded.tobytes()


        yield (

            b"--frame\r\n"

            b"Content-Type: image/jpeg\r\n\r\n"

            + frame_bytes

            + b"\r\n"
        )


        time.sleep(0.03)


# ============================================================
# API: START
# ============================================================

@router.post("/start")
def start_live_monitoring():

    if monitoring:

        return {
            "success": True,
            "monitoring": True,
            "message":
                "Monitoring already active"
        }


    start_monitoring()


    return {
        "success": True,
        "monitoring": True,
        "message":
            "Live monitoring started"
    }


# ============================================================
# API: STOP
# ============================================================

@router.post("/stop")
def stop_live_monitoring():

    stop_monitoring()


    return {
        "success": True,
        "monitoring": False,
        "message":
            "Live monitoring stopped"
    }


# ============================================================
# API: STREAM
# ============================================================

@router.get("/stream")
def live_stream():

    if not monitoring:

        raise HTTPException(
            status_code=409,
            detail="Monitoring is not active"
        )


    return StreamingResponse(
        generate_frames(),
        media_type=(
            "multipart/x-mixed-replace;"
            " boundary=frame"
        )
    )


# ============================================================
# API: STATUS
# ============================================================

@router.get("/status")
def live_status():

    return {

        "monitoring":
            monitoring,

        "camera":
            "ACTIVE"
            if monitoring
            else "READY",

        "ai_engine":
            "ONLINE",

        "tracking":
            "READY",

        "stats":
            live_stats.copy(),

        "alerts":
            list(alerts),

        "events":
            list(events)
    }


# ============================================================
# API: RESET
# ============================================================

@router.post("/reset")
def reset_live():

    alerts.clear()

    events.clear()

    last_event_time.clear()

    reset_statistics()


    return {

        "success": True,

        "message":
            "Live monitoring data reset"
    }