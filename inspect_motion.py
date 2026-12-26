import sys
import cv2

path = sys.argv[1]
cap = cv2.VideoCapture(path)
fps = cap.get(cv2.CAP_PROP_FPS) or 30
total = cap.get(cv2.CAP_PROP_FRAME_COUNT)
print(f"Video length: {total / fps:.1f}s at {fps:.0f} fps")
print()
print("second | peak % of frame changed")

previous = None
peaks = {}
n = 0
while True:
    ok, frame = cap.read()
    if not ok:
        break
    gray = cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (21, 21), 0)
    if previous is not None:
        mask = cv2.threshold(cv2.absdiff(previous, gray), 25, 255, cv2.THRESH_BINARY)[1]
        sec = int(n / fps)
        peaks[sec] = max(peaks.get(sec, 0), cv2.countNonZero(mask) / mask.size * 100)
    previous = gray
    n += 1

for sec in sorted(peaks):
    bar = "#" * int(peaks[sec] * 4)
    print(f"{sec:>6} | {peaks[sec]:5.1f}%  {bar}")
