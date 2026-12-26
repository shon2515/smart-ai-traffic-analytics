from src.detector import ObjectDetector


class ObjectTracker(ObjectDetector):

    def track(self, frame, confidence=0.35, image_size=640):

        results = self.model.track(
            source=frame,
            persist=True,
            tracker="bytetrack.yaml",
            conf=confidence,
            imgsz=image_size,
            classes=list(self.classes.keys()),
            device=self.device,
            verbose=False
        )

        return results[0]

    def extract_objects(self, result):

        objects = []

        if result.boxes is None or result.boxes.id is None:
            return objects

        boxes = result.boxes.xyxy.cpu().numpy()
        track_ids = result.boxes.id.int().cpu().tolist()
        class_ids = result.boxes.cls.int().cpu().tolist()
        scores = result.boxes.conf.cpu().tolist()

        for box, track_id, class_id, score in zip(
            boxes, track_ids, class_ids, scores
        ):

            x1, y1, x2, y2 = map(int, box)

            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2

            objects.append({
                "track_id": track_id,
                "class_id": class_id,
                "class_name": self.classes[class_id],
                "confidence": round(score, 4),
                "bbox": (x1, y1, x2, y2),
                "center": (center_x, center_y)
            })

        return objects