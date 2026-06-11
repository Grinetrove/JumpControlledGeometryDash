import cv2
import mediapipe as mp


class BodyTracker:
    def __init__(self, camera_index=0, res_w=320, res_h=240, buffer_size=1):
        self.cap = cv2.VideoCapture(camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, res_w)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, res_h)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, buffer_size)
        self.pose = mp.solutions.pose.Pose(model_complexity=0)
        self.x = 0.0
        self.y = 0.0

    def update(self, frame):
        results = self.pose.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        if results.pose_landmarks:
            # Use the nose landmark as the single body position
            nose = results.pose_landmarks.landmark[mp.solutions.pose.PoseLandmark.NOSE]
            self.x = nose.x
            self.y = nose.y

    def release(self):
        self.cap.release()
        self.pose.close()

    def run(self):
        while self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                break

            self.update(frame)

            h, w, _ = frame.shape
            px, py = int(self.x * w), int(self.y * h)
            cv2.circle(frame, (px, py), 10, (0, 0, 255), -1)
            cv2.putText(frame, f"x={self.x:.2f} y={self.y:.2f}",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            cv2.imshow("Body Tracking", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        self.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    BodyTracker().run()
