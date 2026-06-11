import cv2
import keyboard
import ctypes
from bodyTracking import BodyTracker
# from handTracking import HandTracker

# --- Toggle tracking mode by commenting/uncommenting ---
USE_BODY = True  # Or use hand if False

JUMP_THRESHOLD = 0.5
CAMERA_FEED_SCALE = 2.2  # Scale of the displayed camera window (0.5 = 50% of capture res)
CAMERA_RES_W = 80 # 320  # Capture resolution width
CAMERA_RES_H = 60 # 240  # Capture resolution height
CAMERA_BUFFER_SIZE = 1  # Lower = less latency, not all cameras support this
CAMERA_BOTTOM_OFFSET = 0.05  # Push window up by this fraction of window height
WINDOW_NAME = "Tracker"


def remove_title_bar(window_name):
    """Remove the title bar from an OpenCV window using Win32 API."""
    import win32gui
    import win32con
    hwnd = win32gui.FindWindow(None, window_name)
    style = win32gui.GetWindowLong(hwnd, win32con.GWL_STYLE)
    style &= ~(win32con.WS_CAPTION | win32con.WS_THICKFRAME)
    win32gui.SetWindowLong(hwnd, win32con.GWL_STYLE, style)
    win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0,
                          win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_FRAMECHANGED)


def get_screen_height():
    user32 = ctypes.windll.user32
    return user32.GetSystemMetrics(1)


def main():
    if USE_BODY:
        tracker = BodyTracker(res_w=CAMERA_RES_W, res_h=CAMERA_RES_H, buffer_size=CAMERA_BUFFER_SIZE)
    else:
        from handTracking import HandTracker
        tracker = HandTracker(res_w=CAMERA_RES_W, res_h=CAMERA_RES_H, buffer_size=CAMERA_BUFFER_SIZE)

    # Read one frame to get native resolution
    ret, frame = tracker.cap.read()
    if not ret:
        return
    native_h, native_w = frame.shape[:2]
    win_w = int(native_w * CAMERA_FEED_SCALE)
    win_h = int(native_h * CAMERA_FEED_SCALE)

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, win_w, win_h)
    cv2.imshow(WINDOW_NAME, frame)
    cv2.waitKey(1)

    remove_title_bar(WINDOW_NAME)

    # Anchor bottom-left corner to bottom-left of screen
    screen_h = get_screen_height()
    offset = int(win_h * CAMERA_BOTTOM_OFFSET)
    cv2.moveWindow(WINDOW_NAME, 0, screen_h - win_h - offset)

    jumping = False

    while tracker.cap.isOpened():
        ret, frame = tracker.cap.read()
        if not ret:
            break

        tracker.update(frame)

        # y < threshold means above halfway (0 is top of frame)
        should_jump = tracker.y < JUMP_THRESHOLD and tracker.y > 0.0

        if should_jump and not jumping:
            keyboard.press('space')
            jumping = True
        elif not should_jump and jumping:
            keyboard.release('space')
            jumping = False

        # Draw dot and info
        h, w, _ = frame.shape
        px, py = int(tracker.x * w), int(tracker.y * h)
        color = (0, 255, 0) if jumping else (0, 0, 255)
        cv2.circle(frame, (px, py), 10, color, -1)

        # Threshold line
        cv2.line(frame, (0, int(JUMP_THRESHOLD * h)), (w, int(JUMP_THRESHOLD * h)), (255, 255, 0), 1)

        label = "JUMP" if jumping else "idle"
        cv2.putText(frame, f"y={tracker.y:.2f} {label}",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        cv2.imshow(WINDOW_NAME, frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    if jumping:
        keyboard.release('space')
    tracker.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
