# Evidence Timeline

A forensic-style tool that reads metadata from photos, merges everything into one sorted timeline, and flags inconsistencies that suggest tampering, editing or faked locations.

![Demo](docs/demo.png)

## What it does

- Extracts EXIF metadata (device, capture time, software tag, GPS)
- Combines file-system timestamps and EXIF data into one common event format
- Sorts events chronologically across all files in a folder
- Runs anomaly rules and prints flags

## Anomaly rules

| Rule | What it catches |
|------|-----------------|
| `modified_before_taken` | A file's last-modified time is earlier than its capture time, which is impossible without clock errors or tampering |
| `edited_with_software` | The EXIF software tag names an editing program (Photoshop, Snapseed, Canva, etc.) |
| `impossible_travel` | Two photos whose GPS positions imply a speed above 900 km/h (uses the haversine distance formula) |

## Try it

```
pip install pillow
python make_demo.py
python timeline.py demo_case
```

`make_demo.py` generates three fake photos: two in Delhi 15 minutes apart, and one in Mumbai 15 minutes after that. The tool flags the Mumbai photo as impossible travel (about 1,149 km in 15 minutes).

To analyse your own photos: `python timeline.py path/to/folder`

## Project structure

- `events.py`: turns a file into events in a common format
- `detect.py`: anomaly detection rules
- `timeline.py`: command-line entry point
- `make_demo.py`: generates sample evidence for testing

## Roadmap

- Text log file support
- SQLite case storage
- Web interface with a visual timeline

## Tech

Python, Pillow
