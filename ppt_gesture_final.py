import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import time

pyautogui.FAILSAFE = False

# Camera
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# Canvas for drawing
canvas = np.zeros((480, 640, 3), dtype=np.uint8)
prev_x, prev_y = 0, 0

# Timing
prev_action_time = 0
save_time = 0
mode_toggle_time = 0

# Mode
mode = "PPT"   # "PPT" or "DRAW"

def fingers_up(hand):
    tips = [4, 8, 12, 16, 20]
    fingers = []
    # Thumb
    fingers.append(hand.landmark[4].x < hand.landmark[3].x)
    # Other fingers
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
            curr_time = time.time()

            # Index finger position
            x = int(handLms.landmark[8].x * 640)
            y = int(handLms.landmark[8].y * 480)

            # ✋ Open palm → toggle mode
            if all(fingers) and curr_time - mode_toggle_time > 1.2:
                mode = "DRAW" if mode == "PPT" else "PPT"
                mode_toggle_time = curr_time
                prev_x, prev_y = 0, 0
                print("Mode:", mode)

            # ---------------- PPT MODE ----------------
            if mode == "PPT":
                # ✊ Next slide
                if fingers == [0,0,0,0,0] and curr_time - prev_action_time > 1:
                    pyautogui.press('right')
                    prev_action_time = curr_time

                # ✌ Previous slide
                elif fingers == [0,1,1,0,0] and curr_time - prev_action_time > 1:
                    pyautogui.press('left')
                    prev_action_time = curr_time

                # 🖐 Zoom In (4 fingers, no pinky)
                elif fingers[1] and fingers[2] and fingers[3] and not fingers[4] and curr_time - prev_action_time > 1:
                    pyautogui.hotkey('ctrl', '+')
                    prev_action_time = curr_time

                # ✋ Zoom Out (5 fingers)
                elif all(fingers) and curr_time - prev_action_time > 1:
                    pyautogui.hotkey('ctrl', '-')
                    prev_action_time = curr_time

            # ---------------- DRAW MODE ----------------
            if mode == "DRAW":
                # ✍ Draw (index only)
                if fingers[1] and not fingers[2]:
                    if prev_x == 0 and prev_y == 0:
                        prev_x, prev_y = x, y
                    cv2.line(canvas, (prev_x, prev_y), (x, y), (0, 0, 255), 5)
                    prev_x, prev_y = x, y
                else:
                    prev_x, prev_y = 0, 0

                # 🧹 Clear (3 fingers)
                if fingers[1] and fingers[2] and fingers[3]:
                    canvas[:] = 0
                    prev_x, prev_y = 0, 0

                # 👍 Save (thumb hold)
                if fingers[0] and not any(fingers[1:]):
                    if curr_time - save_time > 2:
                        cv2.imwrite(f"annotation_{int(curr_time)}.png", canvas)
                        save_time = curr_time
                        print("Saved annotation")

    # Merge canvas
    img = cv2.add(img, canvas)
    cv2.putText(img, f"MODE: {mode}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow("PPT Gesture Control", img)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()