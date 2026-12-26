import os
from datetime import datetime, timedelta

import cv2

BLUR_SIZE = 21          # smooths out tiny noise
PIXEL_THRESHOLD = 25    # how different a pixel must be (0-255) to count as "changed"
MIN_MOTION_FRACTION = 0.01   # at least 1% of the frame must change
MERGE_GAP_SECONDS = 1.0      # motion bursts closer than this count as one event


def extract_motion_events(path, start_time=None):
    name = os.path.basename(path)
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return []

    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    total_frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    duration = total_frames / fps

    if start_time is None:
        end_time = datetime.fromtimestamp(os.stat(path).st_mtime)
        start_time = end_time - timedelta(seconds=duration)

    previous = None
    motion_frames = []   # list of (seconds, fraction_changed)
    frame_number = 0

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (BLUR_SIZE, BLUR_SIZE), 0)

        if previous is not None:
            diff = cv2.absdiff(previous, gray)
            _, mask = cv2.threshold(diff, PIXEL_THRESHOLD, 255, cv2.THRESH_BINARY)
            fraction = cv2.countNonZero(mask) / mask.size
            if fraction >= MIN_MOTION_FRACTION:
                motion_frames.append((frame_number / fps, fraction))

        previous = gray
        frame_number += 1
    cap.release()

    # group neighbouring motion frames into segments
    segments = []
    for seconds, fraction in motion_frames:
        if segments and seconds - segments[-1]["end"] <= MERGE_GAP_SECONDS:
            segments[-1]["end"] = seconds
            segments[-1]["peak"] = max(segments[-1]["peak"], fraction)
        else:
            segments.append({"start": seconds, "end": seconds, "peak": fraction})

    events = []
    for seg in segments:
        length = seg["end"] - seg["start"]
        events.append({
            "timestamp": start_time + timedelta(seconds=seg["start"]),
            "source": name,
            "type": "motion_detected",
            "details": f"Motion for {length:.1f}s (peak {seg['peak'] * 100:.1f}% of frame changed)",
        })
    return events
