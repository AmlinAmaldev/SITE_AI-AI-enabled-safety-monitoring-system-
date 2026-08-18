# ============================================================
# PPE MONITORING MODULE
# ============================================================
#
# Responsibilities:
# 1. Separate tracked objects into:
#       - Persons
#       - PPE violations
#       - Vehicles / machinery
#
# 2. Calculate IoU between bounding boxes
#
# 3. Associate PPE violations with the corresponding worker
#
# ============================================================


from backend.config import (
    VIOLATION_CLASSES,
    VEHICLE_CLASSES
)


# ============================================================
# SEPARATE TRACKED OBJECTS
# ============================================================

def separate_objects(tracked, names):
    """
    Separates tracked detections into:
        - person_boxes
        - violation_boxes
        - vehicle_boxes

    Parameters
    ----------
    tracked:
        Supervision Detections object after ByteTrack.

    names:
        YOLO class-name dictionary.

    Returns
    -------
    person_boxes:
        List of (person_id, bounding_box)

    violation_boxes:
        List of (tracker_id, class_name, bounding_box)

    vehicle_boxes:
        List of (vehicle_id, bounding_box)
    """

    person_boxes = []

    violation_boxes = []

    vehicle_boxes = []


    # --------------------------------------------------------
    # No detections
    # --------------------------------------------------------

    if tracked.class_id is None:

        return (
            person_boxes,
            violation_boxes,
            vehicle_boxes
        )


    # --------------------------------------------------------
    # No tracker IDs
    # --------------------------------------------------------

    if tracked.tracker_id is None:

        return (
            person_boxes,
            violation_boxes,
            vehicle_boxes
        )


    # --------------------------------------------------------
    # Process every tracked object
    # --------------------------------------------------------

    for cls_id, tracker_id, box in zip(
        tracked.class_id,
        tracked.tracker_id,
        tracked.xyxy
    ):

        class_name = names[int(cls_id)]


        # ====================================================
        # PERSON
        # ====================================================

        if class_name == "Person":

            person_boxes.append(
                (
                    int(tracker_id),
                    box
                )
            )


        # ====================================================
        # PPE VIOLATION
        # ====================================================

        elif class_name in VIOLATION_CLASSES:

            violation_boxes.append(
                (
                    int(tracker_id),
                    class_name,
                    box
                )
            )


        # ====================================================
        # VEHICLE / MACHINERY
        # ====================================================

        elif class_name in VEHICLE_CLASSES:

            vehicle_boxes.append(
                (
                    int(tracker_id),
                    box
                )
            )


    return (
        person_boxes,
        violation_boxes,
        vehicle_boxes
    )


# ============================================================
# INTERSECTION OVER UNION
# ============================================================

def calculate_iou(box_a, box_b):
    """
    Calculate Intersection over Union (IoU)
    between two bounding boxes.

    Box format:
        [x1, y1, x2, y2]

    Returns:
        IoU value between 0 and 1.
    """

    # --------------------------------------------------------
    # Convert coordinates to float
    # --------------------------------------------------------

    xa1, ya1, xa2, ya2 = map(
        float,
        box_a
    )

    xb1, yb1, xb2, yb2 = map(
        float,
        box_b
    )


    # --------------------------------------------------------
    # Intersection coordinates
    # --------------------------------------------------------

    intersection_x1 = max(
        xa1,
        xb1
    )

    intersection_y1 = max(
        ya1,
        yb1
    )

    intersection_x2 = min(
        xa2,
        xb2
    )

    intersection_y2 = min(
        ya2,
        yb2
    )


    # --------------------------------------------------------
    # Intersection width / height
    # --------------------------------------------------------

    intersection_width = max(
        0.0,
        intersection_x2 - intersection_x1
    )

    intersection_height = max(
        0.0,
        intersection_y2 - intersection_y1
    )


    # --------------------------------------------------------
    # Intersection area
    # --------------------------------------------------------

    intersection_area = (
        intersection_width
        *
        intersection_height
    )


    # --------------------------------------------------------
    # Area of box A
    # --------------------------------------------------------

    area_a = (
        max(
            0.0,
            xa2 - xa1
        )
        *
        max(
            0.0,
            ya2 - ya1
        )
    )


    # --------------------------------------------------------
    # Area of box B
    # --------------------------------------------------------

    area_b = (
        max(
            0.0,
            xb2 - xb1
        )
        *
        max(
            0.0,
            yb2 - yb1
        )
    )


    # --------------------------------------------------------
    # Union area
    # --------------------------------------------------------

    union_area = (
        area_a
        +
        area_b
        -
        intersection_area
    )


    # --------------------------------------------------------
    # Avoid division by zero
    # --------------------------------------------------------

    if union_area <= 0:

        return 0.0


    # --------------------------------------------------------
    # IoU
    # --------------------------------------------------------

    return (
        intersection_area
        /
        union_area
    )


# ============================================================
# ASSOCIATE PPE VIOLATIONS WITH WORKERS
# ============================================================

def associate_ppe_violations(
    person_boxes,
    violation_boxes,
    iou_threshold=0.05
):
    """
    Associates PPE violation detections with
    the most appropriate worker.

    Parameters
    ----------
    person_boxes:
        List of:
            (person_id, bounding_box)

    violation_boxes:
        List of:
            (tracker_id, class_name, bounding_box)

    iou_threshold:
        Minimum IoU required to associate a
        violation with a worker.

    Returns
    -------
    current_violations:
        Dictionary:

        {
            worker_id: {
                "NO-Hardhat",
                "NO-Safety Vest"
            }
        }
    """

    current_violations = {}


    # ========================================================
    # PROCESS EACH PPE VIOLATION
    # ========================================================

    for (
        _,
        violation_class,
        violation_box
    ) in violation_boxes:

        best_person_id = None

        best_iou = 0.0


        # ====================================================
        # COMPARE WITH EVERY WORKER
        # ====================================================

        for (
            person_id,
            person_box
        ) in person_boxes:

            overlap = calculate_iou(
                violation_box,
                person_box
            )


            # ------------------------------------------------
            # Keep worker with highest IoU
            # ------------------------------------------------

            if overlap > best_iou:

                best_iou = overlap

                best_person_id = person_id


        # ====================================================
        # ASSIGN VIOLATION TO WORKER
        # ====================================================

        if (
            best_person_id is not None
            and
            best_iou >= iou_threshold
        ):

            if best_person_id not in current_violations:

                current_violations[
                    best_person_id
                ] = set()


            current_violations[
                best_person_id
            ].add(
                violation_class
            )


    return current_violations