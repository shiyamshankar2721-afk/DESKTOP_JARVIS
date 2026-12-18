import cv2
import mediapipe as mp
import pyautogui
import math
import time

class HandMouse:
    """Index fingertip moves cursor; thumb-index pinch clicks. Press Q to quit."""
    def __init__(self):
        self.screen_w, self.screen_h = pyautogui.size()
        self.last_click = 0
        self.click_cooldown = 0.7

    def run(self):
        hands_module = mp.solutions.hands
        drawing = mp.solutions.drawing_utils
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            raise RuntimeError("Could not open webcam. Close other camera apps and check Windows camera permissions.")
        with hands_module.Hands(max_num_hands=1, min_detection_confidence=0.65,
                                min_tracking_confidence=0.6) as hands:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = hands.process(rgb)
                if result.multi_hand_landmarks:
                    hand = result.multi_hand_landmarks[0]
                    drawing.draw_landmarks(frame, hand, hands_module.HAND_CONNECTIONS)
                    index = hand.landmark[8]
                    thumb = hand.landmark[4]
                    x = int(index.x * self.screen_w)
                    y = int(index.y * self.screen_h)
                    pyautogui.moveTo(x, y, duration=0.02)
                    distance = math.hypot(index.x-thumb.x, index.y-thumb.y)
                    if distance < 0.045 and time.time()-self.last_click > self.click_cooldown:
                        pyautogui.click()
                        self.last_click = time.time()
                    cv2.putText(frame, "Index: move | Pinch: click | Q: quit",
                                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, .58, (80,230,255), 2)
                else:
                    cv2.putText(frame, "Show one hand to camera",
                                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, .7, (80,230,255), 2)
                cv2.imshow("SHIYAM'S JARVIS - Hand Mouse (Q to quit)", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
        cap.release()
        cv2.destroyAllWindows()
