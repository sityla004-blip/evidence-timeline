import os
from PIL import Image

os.makedirs("demo_case", exist_ok=True)

PHOTOS = [
    ("delhi_morning.jpg",  "2026:12:20 10:00:00", (28, 36, 50), (77, 12, 32)),
    ("delhi_later.jpg",    "2026:12:20 10:15:00", (28, 37, 10), (77, 13, 0)),
    ("mumbai_suspect.jpg", "2026:12:20 10:30:00", (19, 4, 33), (72, 52, 40)),
]

for name, taken, lat, lon in PHOTOS:
    img = Image.new("RGB", (200, 200), "gray")
    exif = Image.Exif()
    exif[271] = "DemoPhone"
    exif[272] = "Model X"
    exif[306] = taken
    exif[0x8769] = {36867: taken}
    exif[0x8825] = {1: "N", 2: lat, 3: "E", 4: lon}
    img.save(os.path.join("demo_case", name), exif=exif)

print("Created demo_case with 3 photos.")
