import cv2
import mediapipe as mp
import pyautogui
import time

# Disable PyAutoGUI failsafe
pyautogui.FAILSAFE = False

# Open webcam
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# MediaPipe setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

prev_time = 0

def fingers_up(hand):
    tips = [4, 8, 12, 16, 20]
    fingers = []

    # Thumb
    fingers.append(hand.landmark[tips[0]].x < hand.landmark[tips[0] - 1].x)

    # Other fingers
    for i in range(1, 5):
        fingers.append(hand.landmark[tips[i]].y < hand.landmark[tips[i] - 2].y)

    return fingers.count(True)

while True:
    success, img = cap.read()

    # IMPORTANT: check camera frame
    if not success:
        print("Camera frame not read")
        continue

    img = cv2.flip(img, 1)
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        for handLms in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

            count = fingers_up(handLms)
            curr_time = time.time()

            if curr_time - prev_time > 1:
                if count == 1:
                    pyautogui.press('right')   # Next slide
                    prev_time = curr_time
                elif count == 2:
                    pyautogui.press('left')    # Previous slide
                    prev_time = curr_time

            cv2.putText(
                img,
                f'Fingers: {count}',
                (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

    cv2.imshow("PPT Gesture Control", img)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC key
        break

cap.release()
cv2.destroyAllWindows()