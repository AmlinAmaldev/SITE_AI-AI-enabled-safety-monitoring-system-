import cv2
import math

from backend.config import (
    CIRCLE_ZONE_CENTER_X,
    CIRCLE_ZONE_CENTER_Y,
    CIRCLE_ZONE_RADIUS,
    RECT_ZONE_X1,
    RECT_ZONE_Y1,
    RECT_ZONE_X2,
    RECT_ZONE_Y2
)


def get_zone_coordinates(
    frame_width,
    frame_height
):

    # -----------------------------------------
    # Circular zone
    # -----------------------------------------

    circle_center_x = int(
        frame_width *
        CIRCLE_ZONE_CENTER_X
    )

    circle_center_y = int(
        frame_height *
        CIRCLE_ZONE_CENTER_Y
    )

    circle_radius = int(
        min(
            frame_width,
            frame_height
        )
        *
        CIRCLE_ZONE_RADIUS
    )


    # -----------------------------------------
    # Rectangular zone
    # -----------------------------------------

    rect_x1 = int(
        frame_width *
        RECT_ZONE_X1
    )

    rect_y1 = int(
        frame_height *
        RECT_ZONE_Y1
    )

    rect_x2 = int(
        frame_width *
        RECT_ZONE_X2
    )

    rect_y2 = int(
        frame_height *
        RECT_ZONE_Y2
    )


    return (
        circle_center_x,
        circle_center_y,
        circle_radius,
        rect_x1,
        rect_y1,
        rect_x2,
        rect_y2
    )


def check_restricted_zones(
    person_boxes,
    frame_width,
    frame_height
):

    (
        circle_center_x,
        circle_center_y,
        circle_radius,
        rect_x1,
        rect_y1,
        rect_x2,
        rect_y2
    ) = get_zone_coordinates(
        frame_width,
        frame_height
    )


    zone_violations = {}


    for person_id, box in person_boxes:

        x1, y1, x2, y2 = map(
            int,
            box
        )


        # Bottom-center of worker
        foot_x = (
            x1 + x2
        ) // 2

        foot_y = y2


        # -----------------------------------------
        # Circular zone
        # -----------------------------------------

        distance = math.hypot(
            foot_x - circle_center_x,
            foot_y - circle_center_y
        )


        inside_circle = (
            distance <= circle_radius
        )


        # -----------------------------------------
        # Rectangular zone
        # -----------------------------------------

        inside_rectangle = (
            rect_x1 <= foot_x <= rect_x2
            and
            rect_y1 <= foot_y <= rect_y2
        )


        if inside_circle:

            zone_violations[
                person_id
            ] = "Circular Zone"


        elif inside_rectangle:

            zone_violations[
                person_id
            ] = "Rectangular Zone"


    return (
        zone_violations,
        (
            circle_center_x,
            circle_center_y,
            circle_radius,
            rect_x1,
            rect_y1,
            rect_x2,
            rect_y2
        )
    )


def draw_restricted_zones(
    frame,
    zone_coordinates
):

    (
        circle_center_x,
        circle_center_y,
        circle_radius,
        rect_x1,
        rect_y1,
        rect_x2,
        rect_y2
    ) = zone_coordinates


    # -----------------------------------------
    # Circular zone
    # -----------------------------------------

    cv2.circle(
        frame,
        (
            circle_center_x,
            circle_center_y
        ),
        circle_radius,
        (0, 0, 255),
        3
    )


    cv2.putText(
        frame,
        "RESTRICTED ZONE",
        (
            max(
                circle_center_x -
                circle_radius,
                10
            ),
            max(
                circle_center_y -
                circle_radius -
                10,
                30
            )
        ),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 0, 255),
        2,
        cv2.LINE_AA
    )


    # -----------------------------------------
    # Rectangular zone
    # -----------------------------------------

    cv2.rectangle(
        frame,
        (
            rect_x1,
            rect_y1
        ),
        (
            rect_x2,
            rect_y2
        ),
        (0, 165, 255),
        3
    )


    cv2.putText(
        frame,
        "RESTRICTED ZONE",
        (
            rect_x1,
            max(
                rect_y1 - 10,
                30
            )
        ),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 165, 255),
        2,
        cv2.LINE_AA
    )


    return frame