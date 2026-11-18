#!/usr/bin/env python3
"""Precompute English preview outputs for every mini nuScenes scene and camera."""
import json
import sys
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'backend/data/storage/builtin/nuscenes/v1.0-mini/v1.0-mini'
OUT = ROOT / 'artifacts/scenes/precomputed'
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT))
from worker.server import MODEL, VERSION, road_geometry, clrnet_geometry, warnings_and_vehicle_info

names = ['scene', 'sample', 'sample_data', 'calibrated_sensor', 'sensor']
tables = {}
for name in names:
    tables[name] = {item['token']: item for item in json.loads((DATA / f'{name}.json').read_text())}

def channel(sample_data):
    calibrated = tables['calibrated_sensor'][sample_data['calibrated_sensor_token']]
    return tables['sensor'][calibrated['sensor_token']]['channel']

def annotate(image, detections, geometry, output):
    canvas = image.copy()
    for detection in detections:
        x1, y1, x2, y2 = map(int, detection['bbox'])
        cv2.rectangle(canvas, (x1, y1), (x2, y2), (80, 240, 170), 3)
        cv2.putText(canvas, f"{detection['label']} {detection['confidence']:.0%}",
                    (x1, max(24, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, .65,
                    (80, 240, 170), 2, cv2.LINE_AA)
    if geometry.get('status') == 'AVAILABLE':
        polygon = np.array(geometry['polygon'], dtype=np.int32)
        overlay = canvas.copy()
        cv2.fillPoly(overlay, [polygon], (255, 120, 30))
        canvas = cv2.addWeighted(overlay, .14, canvas, .86, 0)
        cv2.polylines(canvas, [polygon], True, (255, 120, 30), 3)
        for name, points in geometry.get('laneLines', {}).items():
            cv2.line(canvas, tuple(points[0]), tuple(points[1]), (255, 80, 30), 5)
            cv2.putText(canvas, f"{name.upper()} LANE LINE", tuple(points[1]),
                        cv2.FONT_HERSHEY_SIMPLEX, .55, (255, 80, 30), 2, cv2.LINE_AA)
    cv2.imwrite(str(output), canvas)

catalog = {'generated_by': 'DriveScope preview generator', 'model_version': VERSION,
           'language': 'English', 'scenes': []}
for scene in tables['scene'].values():
    samples = sorted([item for item in tables['sample'].values()
                      if item['scene_token'] == scene['token']],
                     key=lambda item: item['timestamp'])
    sample = samples[0]
    cameras = {}
    for sample_data in tables['sample_data'].values():
        if (sample_data['sample_token'] == sample['token']
                and sample_data['is_key_frame']
                and channel(sample_data).startswith('CAM_')):
            cameras[channel(sample_data)] = {
                'token': sample_data['token'],
                'relative_path': sample_data['filename'],
                'path': str(ROOT / 'backend/data/storage/builtin/nuscenes/v1.0-mini'
                            / sample_data['filename']),
                'width': sample_data['width'], 'height': sample_data['height']}
    scene_dir = OUT / scene['name']
    scene_dir.mkdir(exist_ok=True)
    views = []
    for camera_name, input_info in sorted(cameras.items()):
        image = cv2.imread(input_info['path'])
        if image is None:
            continue
        prediction = MODEL.predict(image, device='cpu', verbose=False,
                                   conf=.25, imgsz=640)[0]
        detections = []
        for box in prediction.boxes:
            detections.append({
                'label': prediction.names[int(box.cls[0])],
                'confidence': round(float(box.conf[0]), 4),
                'bbox': [round(float(value), 2) for value in box.xyxy[0]]})
        forward_camera = camera_name in {'CAM_FRONT', 'CAM_FRONT_LEFT', 'CAM_FRONT_RIGHT'}
        geometry = road_geometry(image) if forward_camera else {
            'status': 'NOT_APPLICABLE',
            'method': 'camera-aware-lane-routing-v1',
            'reason': 'Lane-area inference is limited to forward-facing cameras; rear and side views are not used for ego-lane estimation.',
            'overtakingGuidance': 'Use the rear/side view for blind-spot review. Do not infer lane boundaries from this camera.'
        }
        vehicles, warnings = warnings_and_vehicle_info(
            detections, geometry, {'predictions': []})
        counts = {label: sum(item['label'] == label for item in detections)
                  for label in sorted({item['label'] for item in detections})}
        model_comparison = [{'model': 'classical-lane-boundary', 'status': geometry.get('status'), 'reason': geometry.get('reason')}]
        if forward_camera:
            clr = clrnet_geometry(image)
            model_comparison.append({'model': 'CLRNet-DLA34-CULane', 'status': clr.get('status'), 'reason': clr.get('reason'), 'laneCount': clr.get('laneCount', 0)})
        result = {
            'scene': scene['name'], 'scene_token': scene['token'],
            'frame': sample['token'], 'camera': camera_name,
            'input': input_info, 'model': VERSION, 'detections': detections,
            'detectionCounts': counts, 'detectedVehicles': vehicles,
            'roadGeometry': geometry, 'laneModelComparison': model_comparison, 'warnings': warnings,
            'overtakingGuidance': geometry.get(
                'overtakingGuidance',
                'Keep within visible lane boundaries. Do not overtake when lane evidence is unclear.'),
            'notice': 'Precomputed English preview from the real image. Counts are image detections, not unique vehicles across the scene.'}
        image_output = scene_dir / f'{camera_name}.jpg'
        annotate(image, detections, geometry, image_output)
        result['annotatedImage'] = str(image_output)
        (scene_dir / f'{camera_name}.json').write_text(
            json.dumps(result, ensure_ascii=False, indent=2))
        views.append(result)
    catalog['scenes'].append({
        'name': scene['name'], 'scene_token': scene['token'],
        'frame_count': len(samples), 'default_frame': sample['token'],
        'views': views})

(OUT / 'catalog.json').write_text(json.dumps(catalog, ensure_ascii=False, indent=2))
print(json.dumps({'scenes': len(catalog['scenes']),
                  'views': sum(len(item['views']) for item in catalog['scenes']),
                  'catalog': str(OUT / 'catalog.json')}, ensure_ascii=False))
