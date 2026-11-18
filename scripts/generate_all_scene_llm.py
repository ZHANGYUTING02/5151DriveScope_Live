#!/usr/bin/env python3
"""Prepare local Gemma vision output for every precomputed scene view."""
import json
import os
import time
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from worker import llm_adapter

model = os.environ.get('DRIVESCOPE_LLM_MODEL', 'gemma3:4b')
files = sorted((ROOT / 'artifacts/scenes/precomputed').glob('scene-*/CAM_*.json'))
total = len(files)
for index, path in enumerate(files, 1):
    data = json.loads(path.read_text())
    if data.get('llm', {}).get('status') == 'COMPLETED':
        print(f'[{index}/{total}] skip {path.parent.name}/{path.stem}', flush=True)
        continue
    print(f'[{index}/{total}] {path.parent.name}/{path.stem}', flush=True)
    last = None
    for attempt in range(1, 4):
        try:
            data['llm'] = llm_adapter.analyze_scene(data['input']['path'], data, model)
            if data['llm'].get('status') == 'COMPLETED':
                break
            last = data['llm']
        except Exception as exc:
            last = {'status': 'FAILED', 'error': str(exc)[:240]}
        print(f'  retry {attempt}/3: {last.get("error", "LLM failed")}', flush=True)
        time.sleep(2 * attempt)
    if data.get('llm', {}).get('status') != 'COMPLETED':
        data['llm'] = last or {'status': 'FAILED', 'error': 'LLM generation failed'}
    data['llmProfile'] = f"ollama · {model} · evidence-grounded road-scene description"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
print(f'All scene LLM outputs complete: {total}', flush=True)
