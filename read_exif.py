import sys
from PIL import Image
from PIL.ExifTags import TAGS

path = sys.argv[1]
img = Image.open(path)
exif = img.getexif()

if not exif:
    print("No EXIF data found.")
else:
    for tag_id, value in exif.items():
        name = TAGS.get(tag_id, tag_id)
        print(f"{name}: {value}")
