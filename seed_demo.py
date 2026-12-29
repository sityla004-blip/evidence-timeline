import os
from datetime import datetime

import cv2
import numpy as np
from PIL import Image

import cases

DEMO_DIR = "demo_data"

# (latitude, longitude) as degrees, minutes, seconds
DELHI = ((28, 36, 50), (77, 12, 32))
JAIPUR = ((26, 54, 44), (75, 47, 14))
MUMBAI = ((19, 4, 33), (72, 52, 40))


def make_photo(folder, name, taken, place=None, software=None, make="Samsung", model="SM-M515F"):
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name)
    exif = Image.Exif()
    exif[271] = make
    exif[272] = model
    exif[306] = taken
    exif[0x8769] = {36867: taken}
    if software:
        exif[305] = software
    if place:
        exif[0x8825] = {1: "N", 2: place[0], 3: "E", 4: place[1]}
    Image.new("RGB", (200, 200), "gray").save(path, exif=exif)
    return path


def make_video(folder, name, seconds, bursts, ended_at):
    """bursts = list of (start_second, end_second) where a white block moves through the frame."""
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name)
    w, h, fps = 320, 240, 30
    writer = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    for i in range(seconds * fps):
        t = i / fps
        frame = np.full((h, w, 3), 120, dtype=np.uint8)
        for start, end in bursts:
            if start <= t < end:
                progress = (t - start) / (end - start)
                x = int(10 + progress * 260)
                cv2.rectangle(frame, (x, 80), (x + 40, 200), (255, 255, 255), -1)
        writer.write(frame)
    writer.release()
    stamp = ended_at.timestamp()
    os.utime(path, (stamp, stamp))      # pretend the recording ended at this time
    return path


def load_case(name, description, paths):
    case_id = cases.create_case(name, description)
    for p in paths:
        cases.add_evidence(case_id, p)
    cases.analyze_case(case_id)
    return case_id


if os.path.exists(cases.DB_PATH):
    os.remove(cases.DB_PATH)            # start from a clean database
cases.init_db()

# Case 1: impossible travel
d = os.path.join(DEMO_DIR, "case1")
load_case("Case 001: Impossible travel", "Three photos; the last one claims to be in Mumbai 15 minutes after Delhi", [
    make_photo(d, "delhi_morning.jpg", "2026:12:20 10:00:00", DELHI),
    make_photo(d, "delhi_later.jpg",   "2026:12:20 10:15:00", DELHI),
    make_photo(d, "mumbai_suspect.jpg", "2026:12:20 10:30:00", MUMBAI),
])

# Case 2: edited photos
d = os.path.join(DEMO_DIR, "case2")
load_case("Case 002: Edited photos", "One untouched photo and two that went through editing apps", [
    make_photo(d, "original.jpg", "2026:12:18 14:00:00", MUMBAI, software="M515FXXS6DXE3"),
    make_photo(d, "retouched.jpg", "2026:12:18 14:05:00", MUMBAI, software="Snapseed 2.0"),
    make_photo(d, "cropped.jpg", "2026:12:18 14:07:00", MUMBAI, software="Adobe Photoshop 25.0"),
])

# Case 3: corridor footage with no problems
d = os.path.join(DEMO_DIR, "case3")
load_case("Case 003: Corridor footage", "A 15-second clip with three people passing; nothing suspicious", [
    make_video(d, "corridor.mp4", 15, [(3, 5), (8, 10), (12, 14)], datetime(2026, 12, 19, 18, 0, 15)),
    make_photo(d, "corridor_still.jpg", "2026:12:19 17:59:50", DELHI),
])

# Case 4: normal travel (shows the rule does not over-fire)
d = os.path.join(DEMO_DIR, "case4")
load_case("Case 004: Normal road trip", "Delhi to Jaipur over four hours; plausible speeds", [
    make_photo(d, "delhi_start.jpg", "2026:12:15 09:00:00", DELHI),
    make_photo(d, "jaipur_arrival.jpg", "2026:12:15 13:00:00", JAIPUR),
])

# Case 5: back-dated file
d = os.path.join(DEMO_DIR, "case5")
p = make_photo(d, "backdated.jpg", "2026:12:20 10:00:00", DELHI)
old = datetime(2026, 12, 1, 8, 0, 0).timestamp()
os.utime(p, (old, old))                 # file says it was last edited BEFORE the photo was taken
load_case("Case 005: Backdated file", "File modification date is earlier than the capture time", [p])

print(f"{'ID':<3} {'Case':<32} {'Files':>5} {'Events':>7} {'Flags':>6}")
for c in cases.list_cases():
    print(f"{c['id']:<3} {c['name']:<32} {c['files']:>5} {c['events']:>7} {c['flags']:>6}")

print()
for c in cases.list_cases():
    events, flags = cases.get_timeline(c["id"])
    for f in flags:
        print(f"Case {c['id']} FLAG: {f['source']} | {f['rule']} | {f['details']}")
