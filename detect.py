import math
from collections import defaultdict

EDITORS = ["photoshop", "lightroom", "gimp", "snapseed", "canva", "picsart"]


def distance_km(a, b):
    lat1, lon1 = map(math.radians, a)
    lat2, lon2 = map(math.radians, b)
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371 * math.asin(math.sqrt(h))


def find_anomalies(events):
    times = defaultdict(dict)
    details = defaultdict(dict)
    for e in events:
        times[e["source"]][e["type"]] = e["timestamp"]
        details[e["source"]][e["type"]] = e["details"]

    flags = []
    for source, t in times.items():
        taken = t.get("photo_taken")
        modified = t.get("file_modified")
        if taken and modified and modified < taken:
            flags.append({
                "source": source,
                "rule": "modified_before_taken",
                "details": "File was last modified before the photo was taken",
            })

        software = details[source].get("software_tag", "").lower()
        if any(editor in software for editor in EDITORS):
            flags.append({
                "source": source,
                "rule": "edited_with_software",
                "details": f"Software tag suggests editing: {details[source]['software_tag']}",
            })
    return flags


def find_gps_jumps(events, max_speed_kmh=900):
    points = []
    for e in events:
        if e["type"] == "gps_location":
            lat, lon = map(float, e["details"].split(","))
            points.append((e["timestamp"], e["source"], (lat, lon)))
    points.sort()

    flags = []
    for (t1, s1, p1), (t2, s2, p2) in zip(points, points[1:]):
        hours = (t2 - t1).total_seconds() / 3600
        km = distance_km(p1, p2)
        if hours > 0 and km / hours > max_speed_kmh:
            flags.append({
                "source": f"{s1} -> {s2}",
                "rule": "impossible_travel",
                "details": f"{km:.0f} km in {hours * 60:.0f} minutes",
            })
    return flags
