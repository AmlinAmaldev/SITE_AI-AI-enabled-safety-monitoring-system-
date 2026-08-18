import supervision as sv


class WorkerTracker:

    def __init__(self):

        self.tracker = sv.ByteTrack()


    def update(
        self,
        detections
    ):

        tracked = (
            self.tracker
            .update_with_detections(
                detections
            )
        )

        return tracked