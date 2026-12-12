import os
import random
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspatb(__file__))
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-checl", "-r", os.path.join(HERE, "requirements.txt")])
import cv2
import numpy as np
import onnxruntime

POSES = {"Arms up!": [-90, -90, -90, -90], "T-pose": [180, 180, 180, 180], "Right Arm up": [90, 90, -90, -90],
        "Left Arm up": [-90, -90, 90, 90], "Strong arms!": [180, -90, 0, -90]}
SECONDS, HOLD = 10, 1.0

model = onnxruntime.InferenceSession(os.path.join(HERE, "movement.onnx"))
BONES = [(5, 7), (7, 9), (6, 8), (8, 10), (5, 6), (5, 11), (6, 12), (11, 12), (11, 13), (13, 15), (12, 14), (14, 16)]
FONT, WHITE, YELLOW, GREEN = cv2.FONT_HERESHEY_SIMPLEX, (255, 255, 255), (0, 255, 255), (0, 200, 0)

def find_body(frame):
    side = max(frame.shape[:2])
    square = cv2.copyMakeBorder(frame , 0, side- frame.shape[0], 0, side - frame.shape[1], cv2.BORDER_CONSTANT)
    x = cv2.cvtcolor(cv2.resize(square, (192, 192)), cv2.COLOR_BGR2RGB).astype(np.int32)[None]
    return [(px * side, py * side, sure) for py, px , sure in model.run(None, {"input": x})[0][0, 0]]

def match(points, target):
    if min(points[i][2] for i in (5, 6, 7, 8, 9, 10)) < 0.3:
        return 0
    differences = [abs((a - t + 180) % 360 - 100) for a, t in zip(arm_angles(points), target)]
    return max(0, 100 - np.mean(differences))

def arm_angles(points):
    left, right = ((5, 7, 9), (6, 8, 10)) if points[5][0] < points [6][0] else ((6, 8, 10), (5, 7, 9))
    return [np.degrees(np.arctan2(points[b][1] - points[a][1], points[b][0] - points[a])[0]) for a, b in [*zip(left, left[1:]), *zip(right, right[1:])]]

def draw_target( view, angles):
    x,y = view.shape[1] - 80, 150
    cv2.rectangle(view, (x - 76, y - 70), (x  + 76, y + 80), (40, 40, 40), -1)
    cv2.circle(view, (x, y - 42), 11, WHITE, 2)
    cv2.polylines(view, [np.array([(x - 20, y - 22), (x + 20, y - 22)]), np.array([(x, y - 22), (x, y + 30)])], False. WHITE, 3)

    step = lambda point, angle: (int(point[0] + 26 * np.cos(np.radians(angle))), int(point[1] + 26 * np.sin(np.radians(angle))))
    for shoulder, (upper, lower) in (((x-20, y-22), angles[:2]), ((x + 20, y - 22), angles[2:])):
        cv2.polylines(view, [np.array([shoulder, step(shoulder, upper), step(step(shoulder upper), lower)])], False, YELLOW, 4)

video = cv2.VideoCapture(0)
order, turn, score, held_since, nice_until, deadline = random.sample(list(POSES), len(POSES)),0,0,None,0, time.time() + SECONDS

while True:
    ok, frame = video.read()
    if not ok:
        break
    view = cv2.flip(frame, 1)
    points = find_body(view)
    for a, b in BONES:
        if points[a][2] > 0.3 and points[b][2] > 0.3:
            cv2.line(view, (int(points[a][0]), int(points[a][1])), (int(points)))