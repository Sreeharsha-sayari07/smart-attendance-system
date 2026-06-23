import cv2
import threading
import time

class FrameProducer(threading.Thread):
    def __init__(self, frame_queue, stop_event, stats):
        super().__init__(daemon=True)
        self.frame_queue = frame_queue
        self.stop_event = stop_event
        self.stats = stats
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        if not self.cap.isOpened():
            raise RuntimeError("Could not open webcam.")
        self.frames_captured = 0
        self.start_time = None

    def run(self):
        self.start_time = time.time()
        print("[Producer] Started — capturing frames from webcam...")
        while not self.stop_event.is_set():
            ret, frame = self.cap.read()
            if not ret:
                continue
            self.frames_captured += 1
            if not self.frame_queue.full():
                self.frame_queue.put(frame)
            elapsed = time.time() - self.start_time
            if elapsed > 0:
                self.stats["producer_fps"] = round(self.frames_captured / elapsed, 2)
            time.sleep(0.033)
        self.cap.release()
        print(f"[Producer] Stopped. Total frames captured: {self.frames_captured}")