from collections import defaultdict


def find_anomalies(events):
    by_source = defaultdict(dict)
    for e in events:
        by_source[e["source"]][e["type"]] = e["timestamp"]

    flags = []
    for source, times in by_source.items():
        taken = times.get("photo_taken")
        modified = times.get("file_modified")
        if taken and modified and modified < taken:
            flags.append({
                "source": source,
                "rule": "modified_before_taken",
                "details": "File was last modified before the photo was taken",
            })
    return flags
