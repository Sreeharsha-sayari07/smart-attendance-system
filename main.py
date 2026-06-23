import threading
import queue
import time
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "scripts"))

from producer import FrameProducer
from consumer import FaceConsumer

def main():
    print("=" * 50)
    print("  Face Recognition Attendance System")
    print("  Producer-Consumer Architecture")
    print("=" * 50)

    frame_queue = queue.Queue(maxsize=10)
    stop_event = threading.Event()
    stats = {
        "producer_fps": 0,
        "consumer_fps": 0,
        "latency_ms": 0,
        "queue_size": 0
    }

    try:
        producer = FrameProducer(frame_queue, stop_event, stats)
        consumer = FaceConsumer(frame_queue, stop_event, stats)

        producer.start()
        consumer.start()

        print("\nSystem running. Press Ctrl+C to stop.\n")

        while True:
            time.sleep(5)
            stats["queue_size"] = frame_queue.qsize()
            print(f"[Stats] Producer FPS: {stats['producer_fps']} | "
                  f"Consumer FPS: {stats['consumer_fps']} | "
                  f"Latency: {stats['latency_ms']}ms | "
                  f"Queue size: {stats['queue_size']}/10")

    except KeyboardInterrupt:
        print("\n\nShutting down...")
        stop_event.set()
        producer.join(timeout=3)
        consumer.join(timeout=3)
        print("\n" + "=" * 50)
        print("  Final Benchmark Summary")
        print("=" * 50)
        print(f"  Producer FPS:    {stats['producer_fps']}")
        print(f"  Consumer FPS:    {stats['consumer_fps']}")
        print(f"  Avg Latency:     {stats['latency_ms']}ms")
        print(f"  Attendance log:  logs/attendance.csv")
        print("=" * 50)

if __name__ == "__main__":
    main()