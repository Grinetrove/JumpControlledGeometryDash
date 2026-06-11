import cv2
import mediapipe as mp


class HandTracker:
    def __init__(self, camera_index=0, res_w=320, res_h=240, buffer_size=1):
        self.cap = cv2.VideoCapture(camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, res_w)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, res_h)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, buffer_size)
        self.hands = mp.solutions.hands.Hands(max_num_hands=1, model_complexity=0)
        self.x = 0.0
        self.y = 0.0

    def update(self, frame):
        results = self.hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        if results.multi_hand_landmarks:
            # Use landmark 9 (middle finger base) as palm center
            palm = results.multi_hand_landmarks[0].landmark[9]
            self.x = palm.x
            self.y = palm.y

    def release(self):
        self.cap.release()
        self.hands.close()

    def run(self):
        while self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                break

            self.update(frame)

            h, w, _ = frame.shape
            px, py = int(self.x * w), int(self.y * h)
            cv2.circle(frame, (px, py), 10, (0, 255, 0), -1)
            cv2.putText(frame, f"x={self.x:.2f} y={self.y:.2f}",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            cv2.imshow("Hand Tracking", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        self.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    HandTracker().run()
