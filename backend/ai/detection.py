from ultralytics import YOLO
import supervision as sv


class ObjectDetector:

    def __init__(self, model_path):

        self.model = YOLO(
            model_path
        )

        self.names = self.model.names


    def detect(
        self,
        frame,
        confidence=0.4
    ):

        results = self.model(
            frame,
            conf=confidence,
            verbose=False
        )

        detections = (
            sv.Detections
            .from_ultralytics(
                results[0]
            )
        )

        return detections