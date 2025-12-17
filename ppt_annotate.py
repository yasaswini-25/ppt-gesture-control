import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import time

pyautogui.FAILSAFE = False

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

canvas = np.zeros((480, 640, 3), dtype=np.uint8)

prev_x, prev_y = 0, 0
draw_mode = False

def fingers_up(hand):
    tips = [4, 8, 12, 16, 20]
    fingers = []

    fingers.append(hand.landmark[4].x < hand.landmark[3].x)

    for i in range(1, 5):
        fingers.append(hand.landmark[tips[i]].y < hand.landmark[tips[i] - 2].y)

    return fingers

while True:
    success, img = cap.read()
    if not success:
        continue

    img = cv2.flip(img, 1)
    img = cv2.resize(img, (640, 480))
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        for handLms in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

            fingers = fingers_up(handLms)

            x = int(handLms.landmark[8].x * 640)
            y = int(handLms.landmark[8].y * 480)

            # ☝ Draw mode (index finger only)
            if fingers[1] and not fingers[2]:
                if prev_x == 0 and prev_y == 0:
                    prev_x, prev_y = x, y
                cv2.line(canvas, (prev_x, prev_y), (x, y), (0, 0, 255), 5)
                prev_x, prev_y = x, y

            # ✌ Stop drawing
            elif fingers[1] and fingers[2]:
                prev_x, prev_y = 0, 0

            # ✋ Clear canvas
            # ✋ Clear canvas (4 fingers open – ignore thumb)
           elif fingers[1] and fingers[2] and fingers[3] and fingers[4]:
        canvas = np.zeros((480, 640, 3), dtype=np.uint8)
    prev_x, prev_y = 0, 0

    while True:
    # all camera + gesture code here

        img = cv2.add(img, canvas)
         cv2.imshow("PPT Annotation Control", img)

            if cv2.waitKey(1) & 0xFF == 27:
        break

                   cap.release()
         .destroyAllWindows()