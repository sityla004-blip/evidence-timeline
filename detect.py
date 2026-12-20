from collections import defaultdict

EDITORS = ["photoshop", "lightroom", "gimp", "snapseed", "canva", "picsart"]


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
