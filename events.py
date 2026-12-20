import os
from datetime import datetime
from PIL import Image


def parse_exif_time(text):
    return datetime.strptime(text, "%Y:%m:%d %H:%M:%S")


def extract_events(path):
    events = []
    name = os.path.basename(path)
    stat = os.stat(path)

    events.append({
        "timestamp": datetime.fromtimestamp(stat.st_ctime),
        "source": name,
        "type": "file_created",
        "details": "File created on this computer",
    })
    events.append({
        "timestamp": datetime.fromtimestamp(stat.st_mtime),
        "source": name,
        "type": "file_modified",
        "details": "File last modified",
    })

    try:
        exif = Image.open(path).getexif()
        raw = exif.get_ifd(0x8769).get(36867) or exif.get(306)
        if raw:
            taken = parse_exif_time(raw)
            camera = f"{exif.get(271, '?')} {exif.get(272, '?')}"
            events.append({
                "timestamp": taken,
                "source": name,
                "type": "photo_taken",
                "details": f"Photo taken with {camera}",
            })
            software = exif.get(305)
            if software:
                events.append({
                    "timestamp": taken,
                    "source": name,
                    "type": "software_tag",
                    "details": str(software),
                })
    except Exception:
        pass

    return events
