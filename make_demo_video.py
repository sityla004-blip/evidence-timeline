import os
import cv2
import numpy as np

os.makedirs("demo_case", exist_ok=True)
path = os.path.join("demo_case", "demo_video.mp4")

W, H, FPS = 320, 240, 30
writer = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))

for i in range(300):                       # 10 seconds
    frame = np.full((H, W, 3), 120, dtype=np.uint8)   # still grey room
    if 60 <= i < 120:                      # moving "person": 2s to 4s
        x = 20 + (i - 60) * 4
        cv2.rectangle(frame, (x, 80), (x + 40, 200), (255, 255, 255), -1)
    if 210 <= i < 240:                     # second burst: 7s to 8s
        x = 280 - (i - 210) * 6
        cv2.rectangle(frame, (x, 100), (x + 40, 200), (255, 255, 255), -1)
    writer.write(frame)

writer.release()
print("Created", path)
