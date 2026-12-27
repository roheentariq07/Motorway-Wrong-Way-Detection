
import cv2
import numpy as np
import pandas as pd
import math
import os
from collections import deque


def process_video(video_path, output_path,
                  direction_1="Left to Right",
                  direction_2="Left to Right"):

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        raise ValueError("Could not open video.")

    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if fps <= 0:
        fps = 30

    out = cv2.VideoWriter(
        output_path,
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height)
    )

    if not out.isOpened():
        cap.release()
        raise ValueError("Could not create output video.")

    background = cv2.createBackgroundSubtractorMOG2(
        history=150,
        varThreshold=40,
        detectShadows=False
    )

    kernel = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE, (3, 3)
    )

    objects = {}
    next_id = 1
    frame_count = 0
    detection_count = 0

    max_distance = 70
    max_disappeared = 5
    warning_ids = set()
    logs = []

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        frame_count += 1

        mask = background.apply(frame)

        mask = cv2.morphologyEx(
            mask, cv2.MORPH_OPEN, kernel
        )

        mask = cv2.morphologyEx(
            mask, cv2.MORPH_CLOSE, kernel,
            iterations=2
        )

        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        detections = []

        for contour in contours:

            if cv2.contourArea(contour) > 300:

                x, y, w, h = cv2.boundingRect(contour)

                cx = x + w // 2
                cy = y + h // 2

                detections.append({
                    "centroid": (cx, cy),
                    "box": (x, y, w, h)
                })

        detection_count += len(detections)

        # Match existing vehicles with new detections

        distances = []

        for object_id, obj in objects.items():

            if obj["disappeared"] > max_disappeared:
                continue

            old_x, old_y = obj["centroid"]

            for index, detection in enumerate(detections):

                new_x, new_y = detection["centroid"]

                distance = math.hypot(
                    new_x - old_x,
                    new_y - old_y
                )

                if distance <= max_distance:
                    distances.append(
                        (distance, object_id, index)
                    )

        distances.sort()

        matched_ids = set()
        matched_indices = set()
        detection_to_id = {}

        for distance, object_id, index in distances:

            if object_id in matched_ids:
                continue

            if index in matched_indices:
                continue

            detection = detections[index]
            cx, cy = detection["centroid"]

            obj = objects[object_id]

            obj["centroid"] = (cx, cy)
            obj["disappeared"] = 0
            obj["history"].append((cx, cy))

            matched_ids.add(object_id)
            matched_indices.add(index)

            detection_to_id[index] = object_id

        # Create new vehicle IDs

        for index, detection in enumerate(detections):

            if index in matched_indices:
                continue

            cx, cy = detection["centroid"]

            objects[next_id] = {
                "centroid": (cx, cy),
                "history": deque([(cx, cy)], maxlen=15),
                "disappeared": 0,
                "logged": False
            }

            detection_to_id[index] = next_id

            next_id += 1

        # Update disappeared vehicles

        for object_id in list(objects.keys()):

            if object_id not in matched_ids and object_id not in detection_to_id.values():

                objects[object_id]["disappeared"] += 1

            if objects[object_id]["disappeared"] > max_disappeared:
                del objects[object_id]

        # Draw detections and evaluate direction

        for index, detection in enumerate(detections):

            if index not in detection_to_id:
                continue

            object_id = detection_to_id[index]
            obj = objects[object_id]

            cx, cy = detection["centroid"]
            x, y, w, h = detection["box"]

            history = list(obj["history"])

            movement = "Calculating"

            if len(history) >= 5:

                start_x = history[0][0]
                end_x = history[-1][0]

                change = end_x - start_x

                if change >= 20:
                    movement = "Left to Right"

                elif change <= -20:
                    movement = "Right to Left"

            # Approximate carriageway assignment
            if cy < height / 2:

                carriageway = "Carriageway 1"
                allowed_direction = direction_1

            else:

                carriageway = "Carriageway 2"
                allowed_direction = direction_2

            is_wrong_way = (
                movement in ["Left to Right", "Right to Left"]
                and movement != allowed_direction
                and len(history) >= 5
            )

            if is_wrong_way:

                warning_ids.add(object_id)

                box_color = (0, 0, 255)
                label = "POTENTIAL WRONG-WAY"

                if not obj["logged"]:

                    logs.append({
                        "Vehicle_ID": object_id,
                        "Frame": frame_count,
                        "Carriageway": carriageway,
                        "Movement": movement,
                        "Allowed_Direction": allowed_direction,
                        "Alert": label
                    })

                    obj["logged"] = True

            else:

                box_color = (0, 255, 0)
                label = f"Vehicle {object_id}"

            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                box_color,
                2
            )

            cv2.circle(
                frame,
                (cx, cy),
                4,
                (255, 0, 0),
                -1
            )

            cv2.putText(
                frame,
                label,
                (x, max(20, y - 8)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                box_color,
                2
            )

            cv2.putText(
                frame,
                movement,
                (x, y + h + 18),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (255, 255, 0),
                1
            )

        cv2.putText(
            frame,
            f"Frame: {frame_count}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

        out.write(frame)

    cap.release()
    out.release()

    log_path = output_path.replace(".mp4", "_log.csv")

    pd.DataFrame(
        logs,
        columns=[
            "Vehicle_ID",
            "Frame",
            "Carriageway",
            "Movement",
            "Allowed_Direction",
            "Alert"
        ]
    ).to_csv(log_path, index=False)

    return (
        frame_count,
        detection_count,
        len(warning_ids),
        log_path
    )
