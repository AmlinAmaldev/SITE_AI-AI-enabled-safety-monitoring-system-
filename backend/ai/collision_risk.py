import math


def calculate_collision_risks(
    person_boxes,
    vehicle_boxes,
    threshold=100
):

    collision_risks = set()

    alerts = []

    distances = {}


    for person_id, person_box in (
        person_boxes
    ):

        px1, py1, px2, py2 = map(
            float,
            person_box
        )


        person_cx = (
            px1 + px2
        ) / 2

        person_cy = (
            py1 + py2
        ) / 2


        for vehicle_id, vehicle_box in (
            vehicle_boxes
        ):

            vx1, vy1, vx2, vy2 = map(
                float,
                vehicle_box
            )


            vehicle_cx = (
                vx1 + vx2
            ) / 2

            vehicle_cy = (
                vy1 + vy2
            ) / 2


            # -----------------------------------------
            # Euclidean distance
            # -----------------------------------------

            distance = math.hypot(
                person_cx - vehicle_cx,
                person_cy - vehicle_cy
            )


            pair = (
                int(person_id),
                int(vehicle_id)
            )


            distances[pair] = distance


            if distance < threshold:

                collision_risks.add(
                    pair
                )

                alerts.append(
                    (
                        int(person_id),
                        int(vehicle_id),
                        distance
                    )
                )


    return (
        collision_risks,
        alerts,
        distances
    )