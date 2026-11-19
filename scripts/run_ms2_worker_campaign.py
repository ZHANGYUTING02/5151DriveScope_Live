#!/usr/bin/env python3
"""Run repeatable MS2 worker measurements; never substitutes simulation values."""
import csv, json, sys, time, uuid
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from worker.server import analyze_ms2

media = next((ROOT / 'backend/data/storage').rglob('samples/CAM_FRONT/*.jpg'), None)
if media is None:
    media = ROOT / 'verification/dashboard-result.png'
if not media.exists():
    raise FileNotFoundError('No campaign input media found in backend/data/storage or verification/dashboard-result.png')
out = ROOT / 'artifacts/ms2_worker_campaign'
out.mkdir(parents=True, exist_ok=True)
fields = ['run_id','date_utc','input_path','frames','resolution','status','error','wall_seconds',
          'model_version','tracking_status','trajectory_status','risk_status','risk_level',
          'road_geometry_status','fallback','insufficient_evidence']
timing_fields = ['clock','input_validation','road_user_detection_tracking_branch','drivable_area_estimation_branch','parallel_branch_wall_time','sync_wait_join','trajectory_risk','result_integration','end_to_end_worker']
with (out/'raw.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fields+timing_fields); writer.writeheader()
    for n in range(1, 31):
        row = {'run_id': f'MS2-{n:03d}-{uuid.uuid4().hex[:8]}','date_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),'input_path': str(media),'frames':'1','resolution':'1600x900','status':'FAILED','error':'','wall_seconds':'','model_version':'','tracking_status':'','trajectory_status':'','risk_status':'','risk_level':'','road_geometry_status':'','fallback':'0','insufficient_evidence':'0'}
        try:
            started=time.monotonic(); result=analyze_ms2(media); row['wall_seconds']=round(time.monotonic()-started,6); row['status']='VALID'; row.update(result['timing'])
            row['model_version'] = result.get('modelVersion','')
            row['tracking_status'] = result.get('tracking',{}).get('status','')
            row['trajectory_status'] = result.get('trajectoryPrediction',{}).get('status','')
            row['risk_status'] = result.get('visualAttentionRisk',{}).get('status','')
            row['risk_level'] = result.get('visualAttentionRisk',{}).get('level','')
            row['road_geometry_status'] = result.get('roadGeometry',{}).get('status','')
            row['fallback'] = str(int(any(w.get('code') == 'LANE_MODEL_FALLBACK' for w in result.get('warnings',[]))))
            row['insufficient_evidence'] = str(int(any(v.get('status') == 'INSUFFICIENT_EVIDENCE' for v in [result.get('tracking',{}), result.get('trajectoryPrediction',{}), result.get('visualAttentionRisk',{}), result.get('roadGeometry',{})])))
        except Exception as exc:
            row['error']=f'{type(exc).__name__}: {exc}'
        writer.writerow(row); f.flush()
        (out/f"{row['run_id']}.json").write_text(json.dumps(row, ensure_ascii=False, indent=2))
rows = list(csv.DictReader((out/'raw.csv').open()))
summary = {'runCount': len(rows), 'uniqueRunIds': len({r['run_id'] for r in rows}), 'inputPaths': sorted({r['input_path'] for r in rows}),
           'statusCounts': dict(Counter(r['status'] for r in rows)),
           'trackingStatusCounts': dict(Counter(r['tracking_status'] for r in rows if r['tracking_status'])),
           'trajectoryStatusCounts': dict(Counter(r['trajectory_status'] for r in rows if r['trajectory_status'])),
           'riskStatusCounts': dict(Counter(r['risk_status'] for r in rows if r['risk_status'])),
           'riskLevelCounts': dict(Counter(r['risk_level'] for r in rows if r['risk_level'])),
           'roadGeometryStatusCounts': dict(Counter(r['road_geometry_status'] for r in rows if r['road_geometry_status'])),
           'fallbackCount': sum(r['fallback'] == '1' for r in rows),
           'insufficientEvidenceCount': sum(r['insufficient_evidence'] == '1' for r in rows)}
(out/'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2))
print(out/'raw.csv')
