import os
import uuid
import cv2

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse

from backend.config import (
    DEFAULT_COLLISION_THRESHOLD
)

from backend.ai.detection import ObjectDetector
from backend.ai.tracking import WorkerTracker

from backend.ai.ppe_monitor import (
    separate_objects,
    associate_ppe_violations
)

from backend.ai.restricted_zones import (
    check_restricted_zones,
    draw_restricted_zones
)

from backend.ai.collision_risk import (
    calculate_collision_risks
)


router = APIRouter()


# ============================================================
# PATHS
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

UPLOAD_DIR = os.path.join(
    BASE_DIR,
    "uploads"
)

PROCESSED_DIR = os.path.join(
    BASE_DIR,
    "processed"
)

os.makedirs(
    UPLOAD_DIR,
    exist_ok=True
)

os.makedirs(
    PROCESSED_DIR,
    exist_ok=True
)


# ============================================================
# MODEL
# ============================================================

MODEL_PATH = os.path.join(
    BASE_DIR,
    "best.pt"
)

detector = ObjectDetector(
    MODEL_PATH
)


# ============================================================
# PROCESS VIDEO
# ============================================================

def process_video(
    input_path,
    output_path
):

    tracker = WorkerTracker()

    capture = cv2.VideoCapture(
        input_path
    )

    if not capture.isOpened():

        raise RuntimeError(
            "Unable to open uploaded video."
        )

    width = int(
        capture.get(
            cv2.CAP_PROP_FRAME_WIDTH
        )
    )

    height = int(
        capture.get(
            cv2.CAP_PROP_FRAME_HEIGHT
        )
    )

    fps = capture.get(
        cv2.CAP_PROP_FPS
    )

    if fps <= 0:
        fps = 25

    fourcc = cv2.VideoWriter_fourcc(
        *"mp4v"
    )

    writer = cv2.VideoWriter(
        output_path,
        fourcc,
        fps,
        (width, height)
    )

    total_frames = 0

    total_ppe_alerts = 0
    total_zone_alerts = 0
    total_collision_risks = 0

    max_workers = 0
    max_vehicles = 0

    try:

        while True:

            success, frame = capture.read()

            if not success:
                break

            total_frames += 1

            # ------------------------------------------------
            # Detection
            # ------------------------------------------------

            detections = detector.detect(
                frame,
                confidence=0.4
            )

            # ------------------------------------------------
            # Tracking
            # ------------------------------------------------

            tracked = tracker.update(
                detections
            )

            # ------------------------------------------------
            # Separate objects
            # ------------------------------------------------

            (
                person_boxes,
                violation_boxes,
                vehicle_boxes
            ) = separate_objects(
                tracked,
                detector.names
            )

            # ------------------------------------------------
            # PPE
            # ------------------------------------------------

            violations = associate_ppe_violations(
                person_boxes,
                violation_boxes
            )

            # ------------------------------------------------
            # Restricted zones
            # ------------------------------------------------

            (
                zone_violations,
                zone_coordinates
            ) = check_restricted_zones(
                person_boxes,
                width,
                height
            )

            # ------------------------------------------------
            # Collision risk
            # ------------------------------------------------

            (
                collision_risks,
                collision_alerts,
                distances
            ) = calculate_collision_risks(
                person_boxes,
                vehicle_boxes,
                DEFAULT_COLLISION_THRESHOLD
            )

            # ------------------------------------------------
            # Statistics
            # ------------------------------------------------

            max_workers = max(
                max_workers,
                len(person_boxes)
            )

            max_vehicles = max(
                max_vehicles,
                len(vehicle_boxes)
            )

            total_ppe_alerts += sum(
                len(v)
                for v in violations.values()
            )

            total_zone_alerts += len(
                zone_violations
            )

            total_collision_risks += len(
                collision_risks
            )

            # ------------------------------------------------
            # Draw zones
            # ------------------------------------------------

            frame = draw_restricted_zones(
                frame,
                zone_coordinates
            )

            # ------------------------------------------------
            # Draw workers
            # ------------------------------------------------

            for person_id, box in person_boxes:

                color = (
                    0,
                    255,
                    0
                )

                label = (
                    f"Worker #{person_id}"
                )

                if person_id in violations:

                    color = (
                        0,
                        0,
                        255
                    )

                    violation_text = ", ".join(
                        violations[
                            person_id
                        ]
                    )

                    label = (
                        f"Worker #{person_id} | "
                        f"{violation_text}"
                    )

                if person_id in zone_violations:

                    color = (
                        0,
                        0,
                        255
                    )

                    label = (
                        f"Worker #{person_id} | "
                        f"{zone_violations[person_id]}"
                    )

                x1, y1, x2, y2 = map(
                    int,
                    box
                )

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    color,
                    2
                )

                cv2.putText(
                    frame,
                    label,
                    (
                        x1,
                        max(y1 - 8, 20)
                    ),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    color,
                    2,
                    cv2.LINE_AA
                )

            # ------------------------------------------------
            # Draw vehicles
            # ------------------------------------------------

            for vehicle_id, box in vehicle_boxes:

                x1, y1, x2, y2 = map(
                    int,
                    box
                )

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (255, 165, 0),
                    2
                )

                cv2.putText(
                    frame,
                    f"Vehicle #{vehicle_id}",
                    (
                        x1,
                        max(y1 - 8, 20)
                    ),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (255, 165, 0),
                    2,
                    cv2.LINE_AA
                )

            # ------------------------------------------------
            # Collision warning
            # ------------------------------------------------

            if collision_risks:

                cv2.putText(
                    frame,
                    "COLLISION RISK",
                    (30, 45),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.0,
                    (0, 0, 255),
                    3,
                    cv2.LINE_AA
                )

            # ------------------------------------------------
            # Write frame
            # ------------------------------------------------

            writer.write(
                frame
            )

    finally:

        capture.release()
        writer.release()

    return {
        "frames_processed": total_frames,
        "max_workers": max_workers,
        "max_vehicles": max_vehicles,
        "ppe_alerts": total_ppe_alerts,
        "zone_alerts": total_zone_alerts,
        "collision_risks": total_collision_risks
    }


# ============================================================
# UPLOAD + ANALYZE
# ============================================================

@router.post("/analyze")
def analyze_video(
    file: UploadFile = File(...)
):

    allowed_extensions = {
        ".mp4",
        ".avi",
        ".mov",
        ".mkv"
    }

    extension = os.path.splitext(
        file.filename
    )[1].lower()

    if extension not in allowed_extensions:

        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported video format. "
                "Use MP4, AVI, MOV or MKV."
            )
        )

    unique_id = uuid.uuid4().hex

    input_filename = (
        f"{unique_id}{extension}"
    )

    output_filename = (
        f"{unique_id}_processed.mp4"
    )

    input_path = os.path.join(
        UPLOAD_DIR,
        input_filename
    )

    output_path = os.path.join(
        PROCESSED_DIR,
        output_filename
    )

    # --------------------------------------------------------
    # Save uploaded video
    # --------------------------------------------------------

    with open(
        input_path,
        "wb"
    ) as buffer:

        while True:

            chunk = file.file.read(
                1024 * 1024
            )

            if not chunk:
                break

            buffer.write(
                chunk
            )

    # --------------------------------------------------------
    # Process
    # --------------------------------------------------------

    try:

        results = process_video(
            input_path,
            output_path
        )

    except Exception as error:

        if os.path.exists(
            input_path
        ):
            os.remove(
                input_path
            )

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    # --------------------------------------------------------
    # Remove original upload
    # --------------------------------------------------------

    if os.path.exists(
        input_path
    ):
        os.remove(
            input_path
        )

    return {
        "status": "completed",

        "video_url": (
            f"/api/video/result/"
            f"{output_filename}"
        ),

        "results": results
    }


# ============================================================
# PROCESSED VIDEO
# ============================================================

@router.get(
    "/result/{filename}"
)
def get_processed_video(
    filename: str
):

    file_path = os.path.join(
        PROCESSED_DIR,
        filename
    )

    if not os.path.exists(
        file_path
    ):

        raise HTTPException(
            status_code=404,
            detail="Processed video not found."
        )

    return FileResponse(
        file_path,
        media_type="video/mp4",
        filename=filename
    )