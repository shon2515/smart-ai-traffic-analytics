from collections import defaultdict


class ObjectCounter:

    def __init__(
        self,
        line_position,
        orientation="horizontal",
        margin=8
    ):

        self.line_position = line_position
        self.orientation = orientation
        self.margin = margin

        self.previous_sides = {}

        self.counts = defaultdict(
            lambda: {"IN": 0, "OUT": 0}
        )

        self.events = []

    def get_side(self, center):

        x, y = center

        position = (
            y if self.orientation == "horizontal" else x
        )

        if position < self.line_position - self.margin:
            return -1

        if position > self.line_position + self.margin:
            return 1

        return 0

    def update(self, objects, timestamp):

        for obj in objects:

            track_id = obj["track_id"]
            class_name = obj["class_name"]

            current_side = self.get_side(obj["center"])

            if current_side == 0:
                continue

            previous_side = self.previous_sides.get(track_id)

            if (
                previous_side is not None
                and previous_side != current_side
            ):

                direction = (
                    "IN" if current_side == 1 else "OUT"
                )

                self.counts[class_name][direction] += 1

                self.events.append({
                    "timestamp": round(timestamp, 2),
                    "track_id": track_id,
                    "object_type": class_name,
                    "direction": direction,
                    "confidence": obj["confidence"]
                })

            self.previous_sides[track_id] = current_side

    def get_counts(self):

        return dict(self.counts)

    def get_events(self):

        return self.events

    def get_total(self):

        return sum(
            item["IN"] + item["OUT"]
            for item in self.counts.values()
        )