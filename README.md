# Evidence Timeline

A forensic-style web app that takes photos and videos, merges everything they reveal into one sorted timeline, and flags evidence that looks edited, backdated or physically impossible.

![Web interface](docs/ui.png)
[Watch the 60-second demo](https://drive.google.com/file/d/1qIl7R8PYnXUznKGko3B8r2-7Lo0oMbpm/view?usp=drive_link)

## What it does

- Groups evidence into **cases**, like an investigator's folder
- Reads photo metadata (EXIF): device, capture time, editing-software tag, GPS location
- Watches video and logs every burst of movement as an event (computer vision with OpenCV)
- Merges all of it into one **chronological timeline** across files
- Runs **rule-based checks** and shows warnings at the top of each case
- Stores everything in a database, so results survive restarts

## Warning rules

| Rule | What it catches |
|------|-----------------|
| `impossible_travel` | Two photos whose GPS positions imply a speed above 900 km/h (haversine distance) |
| `edited_with_software` | The EXIF software tag names an editing program (Photoshop, Snapseed, Canva...) |
| `modified_before_taken` | A file's last-modified time is earlier than its capture time |

The checks are plain, deterministic rules, so the same evidence always produces the same warnings and every finding can be explained.

## Motion detection

Each video frame is converted to grayscale, blurred slightly, and compared with the previous frame. If enough of the picture changed, that frame counts as motion. An event starts when 1% of the frame changes and continues while at least 0.4% changes (hysteresis), which stops faint movement from being split into fragments. Blips under half a second are ignored. The thresholds were tuned on real phone footage.

This is classical computer vision, not machine learning.

## Run it

```
pip install -r requirements.txt
python seed_demo.py
python -m uvicorn api:app --port 8000
```

Then open http://127.0.0.1:8000

`seed_demo.py` builds five demo cases (impossible travel, edited photos, clean corridor footage, a normal road trip, a backdated file) and **resets the database**. Interactive API docs are at http://127.0.0.1:8000/docs.

## How it fits together

```
Photos / videos  ->  extractors (events.py, motion.py)  ->  events in one common format
                 ->  detectors (detect.py)              ->  flags
                 ->  SQLite database (cases.py)         ->  FastAPI (api.py)  ->  web page (static/index.html)
```

| File | Job |
|------|-----|
| `events.py` | Turns a photo into events: file times, capture time, software tag, GPS |
| `motion.py` | Turns a video into motion events |
| `detect.py` | The warning rules |
| `cases.py` | Database tables and the functions that use them |
| `api.py` | The web API: list, create and delete cases, upload evidence, fetch timelines |
| `static/index.html` | The web interface |
| `seed_demo.py` | Generates the demo cases |

## Limitations

- Video files carry no reliable recording time, so motion events are placed using the file's last-modified time.
- Motion thresholds were tuned on limited footage. Distant or very slow movement can be missed.
- Rules check metadata, which can be forged by someone careful. A clean result is not proof of authenticity.
- No user accounts or authentication; this is a local demo.
- Demo cases use synthetic data.

## Roadmap

- Plain-language case summary
- Image tampering analysis (Error Level Analysis)
- Text log files as an evidence type

## Tech

Python, FastAPI, SQLite, OpenCV, Pillow, vanilla JavaScript