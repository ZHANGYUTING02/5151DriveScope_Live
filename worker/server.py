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

ROAD_USERS = {'car', 'truck', 'bus', 'motorcycle', 'bicycle', 'person'}
OLLAMA_MODEL_BY_PIPELINE = {'yolo-llm': 'gemma3:4b', 'yolo-llm-gemma3': 'gemma3:4b', 'yolo-llm-qwen25vl': 'qwen2.5vl:3b'}

def road_geometry(image):
    """Return a conservative classical lane/road corridor estimate, or insufficient evidence."""
    height, width = image.shape[:2]
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 55, 160)
    mask = np.zeros_like(edges)
    polygon = np.array([[(int(width*.08), height-1), (int(width*.92), height-1), (int(width*.60), int(height*.48)), (int(width*.40), int(height*.48))]], dtype=np.int32)
    cv2.fillPoly(mask, polygon, 255)
    lines = cv2.HoughLinesP(cv2.bitwise_and(edges, mask), 1, np.pi/180, threshold=max(22, width//28), minLineLength=max(28, width//14), maxLineGap=max(20, width//18))
    left, right = [], []
    if lines is not None:
        for x1, y1, x2, y2 in lines[:, 0]:
            dx = x2-x1
            if dx == 0: continue
            slope = (y2-y1)/dx
            if abs(slope) < .35: continue
            midpoint = (x1+x2)/2
            (left if slope < 0 and midpoint < width*.58 else right if slope > 0 and midpoint > width*.42 else []).append((x1,y1,x2,y2))
    if not left or not right:
        return {'status':'INSUFFICIENT_EVIDENCE','method':'classical-lane-boundary-estimate-v1','reason':'Both lane-boundary sides were not visible enough for a conservative road-corridor estimate.','laneSegmentsDetected':len(left)+len(right)}
    def fit(items, y):
        xs, ys = [], []
        for x1,y1,x2,y2 in items: xs += [x1,x2]; ys += [y1,y2]
        slope, intercept = np.polyfit(ys, xs, 1)
        return int(slope*y+intercept)
    horizon, bottom = int(height*.54), height-1
    points = [[fit(left,bottom),bottom],[fit(left,horizon),horizon],[fit(right,horizon),horizon],[fit(right,bottom),bottom]]
    if points[0][0] >= points[3][0] or points[1][0] >= points[2][0]:
        return {'status':'INSUFFICIENT_EVIDENCE','method':'classical-lane-boundary-estimate-v1','reason':'Detected line geometry did not form a plausible forward road corridor.','laneSegmentsDetected':len(left)+len(right)}
    return {'status':'AVAILABLE','method':'classical-lane-boundary-estimate-v1','reason':'Estimate is derived from visible lane-like edges only; it is not a semantic drivable-area segmentation model.','polygon':points,'laneSegmentsDetected':len(left)+len(right),'imageWidth':width,'imageHeight':height}

def center(box): return ((box[0]+box[2])/2, (box[1]+box[3])/2)

def attach_tracks(frame_detections, frame_number, tracks, next_track):
    """Associate same-class boxes across adjacent frames; intentionally rejects wide frame gaps."""
    assigned = set()
    for item in frame_detections:
        label, box = item['label'], item['bbox']
        cx, cy = center(box); best = None; best_distance = float('inf')
        for track_id, track in tracks.items():
            if track['label'] != label or track_id in assigned or frame_number-track['lastFrame'] > 5: continue
            px, py = track['points'][-1]['center']; distance = np.hypot(cx-px,cy-py)
            diagonal = np.hypot(track['width'], track['height']) or 1
            if distance/diagonal < 1.25 and distance < best_distance: best, best_distance = track_id, distance
        if best is None:
            best = next_track[0]; next_track[0] += 1
            tracks[best] = {'label':label,'points':[],'lastFrame':frame_number,'width':box[2]-box[0],'height':box[3]-box[1]}
        track = tracks[best]; track['points'].append({'frame':frame_number,'center':[round(cx,2),round(cy,2)],'bbox':box}); track['lastFrame']=frame_number; track['width']=box[2]-box[0]; track['height']=box[3]-box[1]; assigned.add(best); item['trackId']=best

def track_summary(tracks, sampled):
    values=[]
    for track_id, track in tracks.items():
        if len(track['points']) < 2: continue
        start,end=track['points'][0],track['points'][-1]
        values.append({'trackId':track_id,'label':track['label'],'observations':len(track['points']),'firstFrame':start['frame'],'lastFrame':end['frame'],'displacementPixels':[round(end['center'][0]-start['center'][0],1),round(end['center'][1]-start['center'][1],1)]})
    return {'status':'INSUFFICIENT_EVIDENCE' if sampled else ('AVAILABLE' if values else 'INSUFFICIENT_EVIDENCE'),'method':'same-class-centroid-association-v1','reason':('Long-video representative frames are too far apart for reliable object tracking.' if sampled else 'Tracks require at least two nearby observations of the same class.'),'tracks':values[:80]}

def trajectory_summary(tracks, sampled):
    predictions=[]
    if not sampled:
        for track_id, track in tracks.items():
            points=track['points']
            if len(points)<3 or track['label'] not in ROAD_USERS: continue
            a,b=points[-2],points[-1]; gap=b['frame']-a['frame']
            if gap <= 0 or gap > 5: continue
            vx=(b['center'][0]-a['center'][0])/gap; vy=(b['center'][1]-a['center'][1])/gap
            predictions.append({'trackId':track_id,'label':track['label'],'basisObservations':len(points),'horizonFrames':min(30,max(5,gap*6)),'projectedCenter':[round(b['center'][0]+vx*min(30,max(5,gap*6)),1),round(b['center'][1]+vy*min(30,max(5,gap*6)),1)],'method':'constant-image-velocity-v1'})
    return {'status':'AVAILABLE' if predictions else 'INSUFFICIENT_EVIDENCE','reason':('Representative sampling does not provide continuous motion evidence.' if sampled else 'At least three nearby same-object observations are required; projections are image-plane estimates, not physical trajectories.'),'predictions':predictions[:50]}

def attention_risk(frame_detections, geometry, trajectories):
    if not frame_detections:
        return {'status':'INSUFFICIENT_EVIDENCE','level':'UNKNOWN','reason':'No supported object evidence was detected.','method':'visual-attention-rules-v1'}
    high = any(d['label'] in {'person','bicycle','motorcycle'} and d['bbox'][3] > geometry.get('imageHeight',999)*.62 for d in frame_detections)
    dynamic = len(trajectories.get('predictions',[]))>0
    level='HIGH' if high else 'MEDIUM' if dynamic else 'LOW'
    return {'status':'AVAILABLE','level':level,'reason':('A vulnerable road user occupies the lower image region.' if high else 'At least one continuous track has a short image-plane projection.' if dynamic else 'Objects are visible, but no supported immediate visual-attention cue was found.'),'method':'visual-attention-rules-v1','limitations':'This is not a collision probability, control decision, or validated safety score.'}

def analyze(path):
    """Execute F2.2 Analyze Perception and Trajectories.

    ICOM contract: input=validated road-scene media; control=F2.2, approved
    model/configuration, confidence and sampling limits; mechanism=C.1.2
    Perception and Tracking Engine (YOLO/tracking runtime); output=detections,
    tracks, candidate trajectories and processing metadata for F2.3/F2.4.
    Requirement anchors: 3.2.1, 3.2.2, 3.2.3, 3.2.5.
    """
    start = time.monotonic()
    detections, counts, timings, tracks, frame_summaries = [], Counter(), [], {}, []
    next_track, last_geometry, last_frame_detections = [1], None, []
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
                if sample_indices is not None and frames >= len(sample_indices):
                    break
                source_frame = sample_indices[frames] if sample_indices is not None else frames
                if sample_indices is not None:
                    capture.set(cv2.CAP_PROP_POS_FRAMES, source_frame)
                ok, image = capture.read()
                if not ok:
                    break
            frame_start = time.monotonic()
            prediction = MODEL.predict(image, device='cpu', verbose=False, conf=0.25, imgsz=640)[0]
            frame_detections=[]
            for box in prediction.boxes:
                label = prediction.names[int(box.cls[0])]
                counts[label] += 1
                item={'label': label, 'confidence': round(float(box.conf[0]), 4), 'bbox': [round(float(x), 2) for x in box.xyxy[0]], 'frame': source_frame if capture is not None else frames}
                frame_detections.append(item)
            current_frame = source_frame if capture is not None else frames
            attach_tracks(frame_detections, current_frame, tracks, next_track)
            if len(detections) < 500: detections.extend(frame_detections[:500-len(detections)])
            last_frame_detections, last_geometry = frame_detections, road_geometry(image)
            frame_summaries.append({'frame': current_frame, 'detections': len(frame_detections), 'labels': dict(Counter(item['label'] for item in frame_detections)), 'averageConfidence': round(float(np.mean([item['confidence'] for item in frame_detections])), 4) if frame_detections else 0, 'roadGeometryStatus': last_geometry.get('status')})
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
    tracking=track_summary(tracks,sampled); trajectories=trajectory_summary(tracks,sampled); risk=attention_risk(last_frame_detections,last_geometry or {},trajectories)
    return {'mode': 'yolo-inference', 'modelVersion': VERSION, 'detections': detections, 'frameSummaries': frame_summaries, 'detectionCounts': dict(counts), 'processedFrames': frames, 'totalFrames': total_frames, 'samplingMode': 'uniform' if sampled else 'all-frames', 'samplingCoverage': 'full-video' if sampled else 'complete', 'roadGeometry':last_geometry,'tracking':tracking,'trajectoryPrediction':trajectories,'visualAttentionRisk':risk,'elapsedSeconds': round(time.monotonic() - start, 3), 'frameLatencyP95Seconds': round(float(np.percentile(timings, 95)), 3), 'detectionDetailsTruncated': sum(counts.values()) > 500, 'notice': ('Long video analyzed using uniformly sampled frames across the full recording; counts are cumulative over sampled frames, not unique objects. Per-frame output is available in frameSummaries.' if sampled else 'YOLO detection with per-frame summaries, conservative lane-boundary geometry, same-class image tracking, and short image-plane projection when temporal evidence is sufficient. It is advisory only, not a driving-control or calibrated collision-risk system.')}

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
            use_llm = request.get('modelKey') in OLLAMA_MODEL_BY_PIPELINE
            key = (job_id, str(path), path.stat().st_mtime_ns, use_llm)
            result = CACHE.get(key)
            if result is None:
                result = analyze(path)
                if use_llm:
                    result['llm'] = llm_adapter.analyze_scene(path, result, OLLAMA_MODEL_BY_PIPELINE.get(request.get('modelKey')))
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
