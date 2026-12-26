import os
import sys
from events import extract_events
from motion import extract_motion_events
from detect import find_anomalies, find_gps_jumps

PHOTO_TYPES = (".jpg", ".jpeg")
VIDEO_TYPES = (".mp4", ".mov", ".avi", ".mkv")

folder = sys.argv[1]
all_events = []

for filename in os.listdir(folder):
    path = os.path.join(folder, filename)
    lower = filename.lower()
    if lower.endswith(PHOTO_TYPES):
        all_events.extend(extract_events(path))
    elif lower.endswith(VIDEO_TYPES):
        all_events.extend(extract_motion_events(path))

all_events.sort(key=lambda e: e["timestamp"])

for e in all_events:
    print(f"{e['timestamp']}  |  {e['source']}  |  {e['type']}  |  {e['details']}")

flags = find_anomalies(all_events) + find_gps_jumps(all_events)
print()
if flags:
    for f in flags:
        print(f"FLAG: {f['source']}  |  {f['rule']}  |  {f['details']}")
else:
    print("No anomalies found.")
