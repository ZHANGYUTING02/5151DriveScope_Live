#!/usr/bin/env python3
"""Local YOLO worker. Only accepts paths under DriveScope storage; optional explicitly enabled vision LLM."""
import hashlib
import json
import logging
import os
import secrets
import threading
import time
from collections import Counter, OrderedDict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('YOLO_CONFIG_DIR', str(ROOT / 'worker/.config'))
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / 'worker/.config/matplotlib'))
import cv2
import numpy as np
from ultralytics import YOLO
try:
    from . import llm_adapter
except ImportError:
    import llm_adapter

TOKEN_FILE = ROOT / '.local/worker.token'
TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
if not TOKEN_FILE.exists():
    fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as token_file:
        token_file.write(secrets.token_urlsafe(32))
WORKER_TOKEN = os.environ.get('DRIVESCOPE_WORKER_TOKEN') or TOKEN_FILE.read_text().strip()

STORAGE = Path(os.environ.get('DRIVESCOPE_STORAGE_ROOT', ROOT / 'backend/data/storage')).resolve()
WEIGHTS = Path(os.environ.get('DRIVESCOPE_YOLO_WEIGHTS', ROOT / 'worker/models/yolov8n.pt')).resolve()
MODEL = YOLO(str(WEIGHTS))
VERSION = 'yolov8n-sha256:' + hashlib.sha256(WEIGHTS.read_bytes()).hexdigest()
LOCK = threading.Lock()
CACHE = OrderedDict()
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s')
MODEL.predict(np.zeros((640, 640, 3), dtype=np.uint8), device='cpu', verbose=False)

def analyze(path):
    start = time.monotonic()
    detections, counts, timings = [], Counter(), []
    is_video = path.suffix.lower() in {'.mp4', '.mov', '.avi'}
    frames = 0
    capture = cv2.VideoCapture(str(path)) if is_video else None
    if capture is not None and not capture.isOpened():
        raise ValueError('Cannot decode video')
    total_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT)) if capture is not None else 1
    # Long recordings are sampled uniformly so normal uploads remain bounded while
    # still covering the beginning, middle and end of the complete recording.
    max_sampled_frames = 180
    sample_indices = None
    if is_video and total_frames > 600:
        sample_indices = [int(i) for i in np.linspace(0, total_frames - 1, max_sampled_frames)]
    try:
        while True:
            if time.monotonic() - start > 240:
                raise ValueError('Video processing exceeded 240 seconds; use a shorter clip')
            if capture is None:
                image = cv2.imread(str(path))
                if image is None:
                    raise ValueError('Cannot decode image')
            else:
                source_frame = sample_indices[frames] if sample_indices is not None and frames < len(sample_indices) else frames
                if sample_indices is not None:
                    capture.set(cv2.CAP_PROP_POS_FRAMES, source_frame)
                ok, image = capture.read()
                if not ok:
                    break
                if sample_indices is not None and frames >= len(sample_indices):
                    break
            frame_start = time.monotonic()
            prediction = MODEL.predict(image, device='cpu', verbose=False, conf=0.25, imgsz=640)[0]
            for box in prediction.boxes:
                label = prediction.names[int(box.cls[0])]
                counts[label] += 1
                if len(detections) < 500:
                    detections.append({'label': label, 'confidence': round(float(box.conf[0]), 4), 'bbox': [round(float(x), 2) for x in box.xyxy[0]], 'frame': source_frame if capture is not None else frames})
            frames += 1
            timings.append(time.monotonic() - frame_start)
            if capture is None:
                break
    finally:
        if capture is not None:
            capture.release()
    if frames == 0:
        raise ValueError('No decodable frames')
    sampled = sample_indices is not None
    return {'mode': 'yolo-inference', 'modelVersion': VERSION, 'detections': detections, 'detectionCounts': dict(counts), 'processedFrames': frames, 'totalFrames': total_frames, 'samplingMode': 'uniform' if sampled else 'all-frames', 'samplingCoverage': 'full-video' if sampled else 'complete', 'elapsedSeconds': round(time.monotonic() - start, 3), 'frameLatencyP95Seconds': round(float(np.percentile(timings, 95)), 3), 'detectionDetailsTruncated': sum(counts.values()) > 500, 'notice': ('Long video analyzed using uniformly sampled frames across the full recording; counts are cumulative over sampled frames, not unique objects.' if sampled else 'Real YOLOv8n 2D object detection; video counts are cumulative across frames, not unique objects. Risk prediction, BEV, and VLM are not implemented.')}

class Handler(BaseHTTPRequestHandler):
    def respond(self, status, payload):
        data = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path != '/health' and not secrets.compare_digest(self.headers.get('X-Worker-Token', ''), WORKER_TOKEN):
            return self.respond(403, {'error': 'Worker authentication required'})
        if self.path == '/llm/status':
            return self.respond(200, llm_adapter.status())
        if self.path != '/health':
            return self.respond(404, {'error': 'Not found'})
        self.respond(200, {'status': 'UP', 'modelVersion': VERSION, 'device': 'cpu'})
    def do_POST(self):
        if not secrets.compare_digest(self.headers.get('X-Worker-Token', ''), WORKER_TOKEN):
            return self.respond(403, {'error': 'Worker authentication required'})
        if self.path == '/llm/config':
            try:
                length = int(self.headers.get('Content-Length', 0))
                if not 0 < length < 10000:
                    raise ValueError('Invalid config size')
                return self.respond(200, llm_adapter.save_config(json.loads(self.rfile.read(length))))
            except (ValueError, TypeError, AttributeError) as exc:
                return self.respond(400, {'error': str(exc)})
        if self.path != '/infer':
            return self.respond(404, {'error': 'Not found'})
        if not LOCK.acquire(blocking=False):
            return self.respond(503, {'error': 'Worker busy; retry later'})
        try:
            length = int(self.headers.get('Content-Length', 0))
            if not 0 < length < 8192:
                raise ValueError('Invalid request size')
            request = json.loads(self.rfile.read(length))
            path = Path(request['path']).resolve()
            if not path.is_relative_to(STORAGE) or not path.is_file():
                raise ValueError('Input path outside storage or file missing')
            job_id = str(request.get('jobId', ''))
            # Cache key includes immutable input identity, preventing accidental mismatched replay.
            use_llm = request.get('modelKey') == 'yolo-llm'
            key = (job_id, str(path), path.stat().st_mtime_ns, use_llm)
            result = CACHE.get(key)
            if result is None:
                result = analyze(path)
                if use_llm:
                    result['llm'] = llm_adapter.analyze_scene(path, result)
                    result['notice'] = 'Real YOLO detection + LLM scene interpretation for sampled frames. Use LLM status to judge endpoint success; this is not autonomous-driving control or deterministic risk prediction.'
                CACHE[key] = result
                while len(CACHE) > 32:
                    CACHE.popitem(last=False)
            logging.info('request_id=%s job_id=%s frames=%s elapsed=%s', request.get('requestId'), job_id, result['processedFrames'], result['elapsedSeconds'])
            self.respond(200, result)
        except (ValueError, KeyError, OSError) as exc:
            self.respond(422, {'error': str(exc)})
        except Exception:
            logging.exception('inference failed')
            self.respond(500, {'error': 'Model inference failed'})
        finally:
            LOCK.release()

if __name__ == '__main__':
    print('YOLO worker ready on http://127.0.0.1:8090', flush=True)
    ThreadingHTTPServer(('127.0.0.1', 8090), Handler).serve_forever()
