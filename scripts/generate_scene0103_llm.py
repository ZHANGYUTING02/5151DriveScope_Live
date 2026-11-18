#!/usr/bin/env python3
"""Generate the prepared English local-LLM output for all six scene-0103 views."""
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from worker import llm_adapter

folder = ROOT / 'artifacts/scenes/precomputed/scene-0103'
files = sorted(folder.glob('CAM_*.json'))
if len(files) != 6:
    raise SystemExit(f'Expected six scene-0103 camera results, found {len(files)}')
for index, result_file in enumerate(files, 1):
    result = json.loads(result_file.read_text())
    image_path = result['input']['path']
    print(f'[{index}/6] {result["camera"]}: generating local Gemma output', flush=True)
    model = os.environ.get('DRIVESCOPE_LLM_MODEL') or 'gemma3:4b'
    result['llm'] = llm_adapter.analyze_scene(image_path, result, model)
    result['llmProfile'] = f"{result['llm'].get('provider', 'local')} · {model} · evidence-grounded road-scene description"
    result_file.write_text(json.dumps(result, ensure_ascii=False, indent=2))
print('scene-0103 LLM outputs complete')
