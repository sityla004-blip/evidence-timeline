import os
from datetime import datetime
from PIL import Image


def parse_exif_time(text):
    return datetime.strptime(text, "%Y:%m:%d %H:%M:%S")


def get_gps(exif):
    gps = exif.get_ifd(0x8825)
    if not gps or 2 not in gps or 4 not in gps:
        return None

    def to_degrees(dms, ref):
        deg = float(dms[0]) + float(dms[1]) / 60 + float(dms[2]) / 3600
        return -deg if ref in ("S", "W") else deg

    lat = to_degrees(gps[2], gps.get(1, "N"))
    lon = to_degrees(gps[4], gps.get(3, "E"))
    return lat, lon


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
            coords = get_gps(exif)
            if coords:
                events.append({
                    "timestamp": taken,
                    "source": name,
                    "type": "gps_location",
                    "details": f"{coords[0]:.5f},{coords[1]:.5f}",
                })
    except Exception:
        pass

    return events
