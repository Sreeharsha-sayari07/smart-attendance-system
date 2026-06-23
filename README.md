# Face Recognition Attendance System

A multi-threaded attendance system that recognizes faces in real time using a **producer-consumer architecture** — one thread continuously captures webcam frames while a separate thread runs face recognition, so the camera feed never blocks waiting on recognition to finish.

## Why producer-consumer?

A simple webcam script that reads a frame, runs recognition, then reads the next frame leaves the camera idle every time recognition is running. This system splits the two jobs across threads connected by a shared, bounded queue:

```
 Webcam ──▶ [Producer Thread] ──▶ Queue(maxsize=10) ──▶ [Consumer Thread] ──▶ logs/attendance.csv
              captures frames                              runs face_recognition,
              at ~30 fps target                             logs name + timestamp + confidence
                                                              (thread-safe via Lock)
```

- **`producer.py`** — `FrameProducer` thread grabs frames from the webcam (640x480) and pushes them onto a `queue.Queue`, dropping frames only if the queue is full so recognition lag never blocks capture.
- **`consumer.py`** — `FaceConsumer` thread pulls frames off the queue, downsizes them, generates face encodings with `face_recognition`, and compares them against registered identities using face distance (threshold `0.5`).
- **`threading.Lock`** guards every write to `attendance.csv`, and a `marked_today` set ensures the same person is only logged once per run.
- **`main.py`** starts both threads, prints live stats every 5 seconds, and prints a summary on `Ctrl+C`.
- **`benchmark.py`** runs the same producer/consumer pair for a fixed 60-second window and reports average FPS, latency, and throughput ratio.

## Features

- Real-time webcam face detection (OpenCV Haar Cascade) for enrollment, and face recognition (`face_recognition`/dlib, HOG model) for live matching
- Producer-consumer multithreading with a bounded, thread-safe queue
- Duplicate-free attendance logging (CSV) protected by a lock
- Built-in benchmarking script for FPS/latency measurement
- Flask dashboard (`/` and a `/api/attendance` JSON endpoint) showing live attendance with auto-refresh every 10 seconds

## Tech Stack

| Layer | Tools |
|---|---|
| Language | Python 3.11 (`face_recognition`/dlib is not yet compatible with 3.13) |
| Computer Vision | OpenCV, `face_recognition` (dlib) |
| Concurrency | `threading`, `queue` |
| Web Dashboard | Flask, Jinja templates |
| Data | CSV attendance log, pickled face encodings |

## Project Structure

```
smart_attendance_system/
├── data/                    # Face photos per enrolled person (gitignored — personal data)
├── encodings/
│   └── encodings.pkl        # Pickled face encodings (gitignored — auto-generated)
├── logs/
│   └── attendance.csv       # Attendance log (gitignored — auto-generated)
├── templates/
│   └── dashboard.html       # Flask dashboard UI
├── scripts/
│   ├── collect_data.py      # Webcam enrollment — captures 30 photos per person
│   ├── register_faces.py    # Builds encodings.pkl from photos in data/
│   ├── producer.py          # FrameProducer thread — webcam capture
│   ├── consumer.py          # FaceConsumer thread — recognition + logging
│   └── benchmark.py         # 60-second FPS/latency benchmark
├── main.py                  # Entry point — starts producer + consumer threads
├── app.py                   # Flask dashboard server
├── requirements.txt
└── .gitignore
```

## Setup

```bash
git clone https://github.com/<your-username>/smart_attendance_system.git
cd smart_attendance_system

# Use Python 3.11 — dlib does not yet support 3.13
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux

pip install -r requirements.txt
```

**Windows users:** `dlib` (a `face_recognition` dependency) needs to compile from source. Install [Visual C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) first, then run `pip install cmake dlib face_recognition` before the rest of `requirements.txt`.

## Usage

```bash
# 1. Enroll a person — opens webcam, saves 30 photos to data/<name>/
python scripts/collect_data.py

# 2. Build face encodings from everyone currently in data/
python scripts/register_faces.py

# 3. Run the live system (producer + consumer threads, Ctrl+C to stop)
python main.py

# 4. In a separate terminal, view the live dashboard
python app.py
# then open http://localhost:5000

# Optional — run the 60-second benchmark
python scripts/benchmark.py
```

> Run `register_faces.py` from the project root (it reads from a relative `data/` path), and run `main.py` / `app.py` from the root too, since they read/write `encodings/` and `logs/` relative to the current directory.

## Current State / Honest Notes

- Currently tested with **few enrolled identities**. The architecture (queue, threading, locking) doesn't change with more people, but FPS/latency numbers will shift once more identities are added — recognizing against more faces takes longer per frame, which is exactly what the producer/consumer split is designed to absorb.
- `collect_data.py` uses OpenCV's Haar Cascade for live face detection during enrollment (separate from `face_recognition`, which is used for the actual encoding/recognition steps).
- There is no automated test suite yet.

## Possible Extensions

- Re-run `benchmark.py` with 10+ enrolled identities and update this README with real multi-person numbers
- Replace CSV logging with SQLite for concurrent-write safety at scale
- Add a `/api/stats` endpoint so the dashboard can show live FPS/latency from `main.py` directly
- Containerize with Docker for easier setup (skips the dlib build-tools step on Windows)

## License

MIT — feel free to use this for learning or as a base for your own project.
