import os
from datetime import datetime, timedelta

import cv2

BLUR_SIZE = 21            # smooths out tiny noise
PIXEL_THRESHOLD = 25      # how different a pixel must be (0-255) to count as "changed"
START_FRACTION = 0.01     # an event STARTS when 1% of the frame changes...
KEEP_FRACTION = 0.003     # ...and CONTINUES while at least 0.4% changes
MERGE_GAP_SECONDS = 2.0   # quiet gaps shorter than this don't end an event
MIN_EVENT_SECONDS = 0.5   # ignore blips shorter than this


def find_segments(fractions, fps):
    """fractions[i] = share of the frame that changed at frame i (0.0 to 1.0)."""
    segments = []
    current = None
    for i, fraction in enumerate(fractions):
        t = i / fps
        if current is None:
            if fraction >= START_FRACTION:
                current = {"start": t, "last": t, "peak": fraction}
        elif fraction >= KEEP_FRACTION:
            current["last"] = t
            current["peak"] = max(current["peak"], fraction)
        elif t - current["last"] > MERGE_GAP_SECONDS:
            segments.append(current)
            current = None
    if current is not None:
        segments.append(current)
    return [s for s in segments if s["last"] - s["start"] >= MIN_EVENT_SECONDS]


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
    fractions = []

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (BLUR_SIZE, BLUR_SIZE), 0)

        if previous is None:
            fractions.append(0.0)
        else:
            diff = cv2.absdiff(previous, gray)
            _, mask = cv2.threshold(diff, PIXEL_THRESHOLD, 255, cv2.THRESH_BINARY)
            fractions.append(cv2.countNonZero(mask) / mask.size)
        previous = gray
    cap.release()

    events = []
    for seg in find_segments(fractions, fps):
        length = seg["last"] - seg["start"]
        events.append({
            "timestamp": start_time + timedelta(seconds=seg["start"]),
            "source": name,
            "type": "motion_detected",
            "details": f"Motion for {length:.1f}s (peak {seg['peak'] * 100:.1f}% of frame changed)",
        })
    return events
