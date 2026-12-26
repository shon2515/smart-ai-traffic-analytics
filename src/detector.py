from ultralytics import YOLO
import torch


class ObjectDetector:

    def __init__(self, model_path="yolo11n.pt"):

        self.device = 0 if torch.cuda.is_available() else "cpu"

        self.model = YOLO(model_path)

        self.classes = {
            0: "Person",
            1: "Bicycle",
            2: "Car",
            3: "Motorcycle",
            5: "Bus",
            7: "Truck"
        }

    def detect(self, frame, confidence=0.35, image_size=640):

        results = self.model.predict(
            source=frame,
            conf=confidence,
            imgsz=image_size,
            classes=list(self.classes.keys()),
            device=self.device,
            verbose=False
        )

        return results[0]

    def get_device_info(self):

        if torch.cuda.is_available():
            return torch.cuda.get_device_name(0)

        return "CPU"