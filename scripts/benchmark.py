#Performance Benchmarking
# Runs the system for 60 seconds and generates a performance report
# This produces the numbers I put on my resume

import threading
import queue
import time
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "scripts"))

from producer import FrameProducer
from consumer import FaceConsumer

def run_benchmark(duration_seconds=60):
    print("=" * 50)
    print("  Benchmark Mode — Running for 60 seconds")
    print("=" * 50)

    frame_queue = queue.Queue(maxsize=10)
    stop_event = threading.Event()
    stats = {
        "producer_fps": 0,
        "consumer_fps": 0,
        "latency_ms": 0,
        "queue_size": 0
    }

    # Track latency samples for averaging
    latency_samples = []
    producer_fps_samples = []
    consumer_fps_samples = []

    producer = FrameProducer(frame_queue, stop_event, stats)
    consumer = FaceConsumer(frame_queue, stop_event, stats)

    producer.start()
    consumer.start()

    start = time.time()

    print(f"\nRunning benchmark for {duration_seconds} seconds...\n")

    # Collect stats every 5 seconds
    while time.time() - start < duration_seconds:
        time.sleep(5)

        latency_samples.append(stats["latency_ms"])
        producer_fps_samples.append(stats["producer_fps"])
        consumer_fps_samples.append(stats["consumer_fps"])

        elapsed = int(time.time() - start)
        print(f"[{elapsed}s] Producer: {stats['producer_fps']} fps | "
              f"Consumer: {stats['consumer_fps']} fps | "
              f"Latency: {stats['latency_ms']}ms")

    stop_event.set()
    producer.join(timeout=3)
    consumer.join(timeout=3)

    # Calculate averages (ignore first sample — warmup)
    if len(latency_samples) > 1:
        avg_latency = sum(latency_samples[1:]) / len(latency_samples[1:])
        avg_producer_fps = sum(producer_fps_samples[1:]) / len(producer_fps_samples[1:])
        avg_consumer_fps = sum(consumer_fps_samples[1:]) / len(consumer_fps_samples[1:])
    else:
        avg_latency = latency_samples[0] if latency_samples else 0
        avg_producer_fps = producer_fps_samples[0] if producer_fps_samples else 0
        avg_consumer_fps = consumer_fps_samples[0] if consumer_fps_samples else 0

    # Throughput improvement = producer fps / consumer fps
    throughput_ratio = round(avg_producer_fps / avg_consumer_fps, 1) if avg_consumer_fps > 0 else 0

    print("\n" + "=" * 50)
    print("  BENCHMARK RESULTS")
    print("=" * 50)
    print(f"  Avg Producer FPS:       {avg_producer_fps:.1f} fps")
    print(f"  Avg Consumer FPS:       {avg_consumer_fps:.1f} fps")
    print(f"  Avg Recognition Latency:{avg_latency:.1f} ms")
    print(f"  Throughput ratio:       {throughput_ratio}x")
    print(f"  Test duration:          {duration_seconds} seconds")
    print("=" * 50)
    print("\nThese are the numbers to put in your resume bullet.")

if __name__ == "__main__":
    run_benchmark(duration_seconds=60)