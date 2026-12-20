import os
import sys
from events import extract_events

folder = sys.argv[1]
all_events = []

for filename in os.listdir(folder):
    if filename.lower().endswith((".jpg", ".jpeg")):
        all_events.extend(extract_events(os.path.join(folder, filename)))

all_events.sort(key=lambda e: e["timestamp"])

for e in all_events:
    print(f"{e['timestamp']}  |  {e['source']}  |  {e['type']}  |  {e['details']}")
