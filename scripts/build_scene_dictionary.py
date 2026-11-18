#!/usr/bin/env python3
"""Build a reusable scene dictionary and a real annotated result for nuScenes scene-0103."""
import json
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'backend/data/storage/builtin/nuscenes/v1.0-mini/v1.0-mini'
OUT = ROOT / 'artifacts/scenes'
OUT.mkdir(parents=True, exist_ok=True)

tables = {name: {x['token']: x for x in json.loads((DATA / f'{name}.json').read_text())}
          for name in ['scene', 'sample', 'sample_data', 'calibrated_sensor', 'sensor', 'sample_annotation', 'instance', 'category']}
scene = next(x for x in tables['scene'].values() if x['name'] == 'scene-0103')
samples = [x for x in tables['sample'].values() if x['scene_token'] == scene['token']]
samples.sort(key=lambda x: x['timestamp'])

def channel(sd):
    cal = tables['calibrated_sensor'][sd['calibrated_sensor_token']]
    return tables['sensor'][cal['sensor_token']]['channel']

frames = []
for sample in samples:
    cameras = {}
    for sd in tables['sample_data'].values():
        if sd['sample_token'] == sample['token'] and sd['is_key_frame'] and channel(sd).startswith('CAM_'):
            cameras[channel(sd)] = {
                'sample_data_token': sd['token'],
                'relative_path': sd['filename'],
                'path': str(ROOT / 'backend/data/storage/builtin/nuscenes/v1.0-mini' / sd['filename']),
                'width': sd['width'], 'height': sd['height']
            }
    anns = []
    for ann in tables['sample_annotation'].values():
        if ann['sample_token'] != sample['token']:
            continue
        instance = tables['instance'][ann['instance_token']]
        category = tables['category'][instance['category_token']]['name']
        anns.append({'category': category, 'translation': ann['translation'], 'size': ann['size'],
                     'num_lidar_pts': ann['num_lidar_pts'], 'num_radar_pts': ann['num_radar_pts']})
    frames.append({'sample_token': sample['token'], 'timestamp': sample['timestamp'],
                   'cameras': cameras, 'annotation_count': len(anns), 'annotations': anns})

front = frames[0]['cameras']['CAM_FRONT']['path']
image = cv2.imread(front)
if image is None:
    raise SystemExit(f'Cannot decode {front}')

import sys
sys.path.insert(0, str(ROOT))
from worker.server import MODEL, VERSION, road_geometry, warnings_and_vehicle_info
prediction = MODEL.predict(image, device='cpu', verbose=False, conf=0.25, imgsz=640)[0]
detections = []
for box in prediction.boxes:
    detections.append({'label': prediction.names[int(box.cls[0])],
                       'confidence': round(float(box.conf[0]), 4),
                       'bbox': [round(float(x), 2) for x in box.xyxy[0]]})
counts = {}
for d in detections:
    counts[d['label']] = counts.get(d['label'], 0) + 1
geometry = road_geometry(image)
vehicles, warnings = warnings_and_vehicle_info(detections, geometry, {'predictions': []})
result = {'scene': scene['name'], 'scene_token': scene['token'], 'frame': frames[0]['sample_token'],
          'input': front, 'model': VERSION, 'detections': detections, 'detectionCounts': counts,
          'detectedVehicles': vehicles, 'roadGeometry': geometry, 'warnings': warnings,
          'notice': 'Real YOLO result on the first CAM_FRONT image of scene-0103; counts are detections in this image, not unique vehicles across the scene.'}

annotated = image.copy()
for d in detections:
    x1, y1, x2, y2 = map(int, d['bbox'])
    cv2.rectangle(annotated, (x1, y1), (x2, y2), (80, 240, 170), 3)
    cv2.putText(annotated, f"{d['label']} {d['confidence']:.0%}", (x1, max(24, y1 - 8)),
                cv2.FONT_HERSHEY_SIMPLEX, .7, (80, 240, 170), 2, cv2.LINE_AA)
if geometry.get('status') == 'AVAILABLE':
    poly = np.array(geometry['polygon'], dtype=np.int32)
    overlay = annotated.copy(); cv2.fillPoly(overlay, [poly], (255, 120, 30)); annotated = cv2.addWeighted(overlay, .16, annotated, .84, 0)
    cv2.polylines(annotated, [poly], True, (255, 120, 30), 3)
image_path = OUT / 'scene-0103-first-cam-front-result.jpg'
cv2.imwrite(str(image_path), annotated)
result['annotated_result_image'] = str(image_path)
catalog = {'id': 'scene-0103', 'name': scene['name'], 'scene_token': scene['token'],
           'frame_count': len(frames), 'default_frame_index': 0, 'default_camera': 'CAM_FRONT',
           'frames': frames, 'default_result': result}
(OUT / 'scene-0103.json').write_text(json.dumps(catalog, ensure_ascii=False, indent=2))
print(json.dumps({'dictionary': str(OUT / 'scene-0103.json'), 'result': str(OUT / 'scene-0103-first-cam-front-result.jpg'),
                  'frames': len(frames), 'detections': len(detections)}, ensure_ascii=False))
