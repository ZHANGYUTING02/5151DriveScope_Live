#!/usr/bin/env python3
"""Run repeatable MS2 worker measurements; never substitutes simulation values."""
import csv, json, sys, time, uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from worker.server import analyze_ms2

media = next((ROOT / 'backend/data/storage').rglob('samples/CAM_FRONT/*.jpg'))
out = ROOT / 'artifacts/ms2_worker_campaign'
out.mkdir(parents=True, exist_ok=True)
fields = ['run_id','date_utc','input_path','frames','resolution','status','error','wall_seconds']
timing_fields = ['clock','input_validation','road_user_detection_tracking_branch','drivable_area_estimation_branch','parallel_branch_wall_time','sync_wait_join','trajectory_risk','result_integration','end_to_end_worker']
with (out/'raw.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fields+timing_fields); writer.writeheader()
    for n in range(1, 31):
        row = {'run_id': f'MS2-{n:03d}-{uuid.uuid4().hex[:8]}','date_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),'input_path': str(media),'frames':'1','resolution':'1600x900','status':'FAILED','error':'','wall_seconds':''}
        try:
            started=time.monotonic(); result=analyze_ms2(media); row['wall_seconds']=round(time.monotonic()-started,6); row['status']='VALID'; row.update(result['timing'])
        except Exception as exc:
            row['error']=f'{type(exc).__name__}: {exc}'
        writer.writerow(row); f.flush()
        (out/f"{row['run_id']}.json").write_text(json.dumps(row, ensure_ascii=False, indent=2))
print(out/'raw.csv')
