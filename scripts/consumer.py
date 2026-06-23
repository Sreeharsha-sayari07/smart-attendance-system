import face_recognition
import cv2
import pickle
import csv
import threading
import time
import os
from datetime import datetime

RECOGNITION_THRESHOLD = 0.5

class FaceConsumer(threading.Thread):
    def __init__(self, frame_queue, stop_event, stats):
        super().__init__(daemon=True)
        self.frame_queue = frame_queue
        self.stop_event = stop_event
        self.stats = stats
        self.attendance_lock = threading.Lock()
        self.marked_today = set()
        self.known_encodings, self.known_names = self._load_encodings()
        os.makedirs("logs", exist_ok=True)
        self.csv_path = os.path.join("logs", "attendance.csv")
        self._init_csv()
        self.frames_processed = 0
        self.start_time = None

    def _load_encodings(self):
        encodings_path = os.path.join("encodings", "encodings.pkl")
        if not os.path.exists(encodings_path):
            raise FileNotFoundError("encodings.pkl not found. Run register_faces.py first.")
        with open(encodings_path, "rb") as f:
            data = pickle.load(f)
        print(f"[Consumer] Loaded {len(data['encodings'])} encodings for {len(set(data['names']))} people.")
        return data["encodings"], data["names"]

    def _init_csv(self):
        if not os.path.exists(self.csv_path):
            with open(self.csv_path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["Name", "Date", "Time", "Confidence"])

    def _log_attendance(self, name, confidence):
        with self.attendance_lock:
            if name not in self.marked_today:
                self.marked_today.add(name)
                now = datetime.now()
                with open(self.csv_path, "a", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow([name, now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S"), f"{confidence:.2f}"])
                print(f"[Attendance] Marked: {name} at {now.strftime('%H:%M:%S')} (confidence: {confidence:.2f})")

    def run(self):
        self.start_time = time.time()
        print("[Consumer] Started — running face recognition...")
        while not self.stop_event.is_set():
            try:
                frame = self.frame_queue.get(timeout=1.0)
            except Exception:
                continue
            frame_start = time.time()
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame, model="hog")
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            for face_encoding in face_encodings:
                distances = face_recognition.face_distance(self.known_encodings, face_encoding)
                if len(distances) == 0:
                    continue
                best_match_index = distances.argmin()
                best_distance = distances[best_match_index]
                if best_distance < RECOGNITION_THRESHOLD:
                    confidence = 1 - best_distance
                    name = self.known_names[best_match_index]
                    self._log_attendance(name, confidence)
            self.frames_processed += 1
            latency_ms = (time.time() - frame_start) * 1000
            elapsed = time.time() - self.start_time
            self.stats["consumer_fps"] = round(self.frames_processed / elapsed, 2)
            self.stats["latency_ms"] = round(latency_ms, 2)
            self.frame_queue.task_done()
        print(f"[Consumer] Stopped. Total frames processed: {self.frames_processed}")