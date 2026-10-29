#!/usr/bin/env python3
import tarfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
archive=root.parent/'v1.0-mini.tar'
target=root/'backend/data/storage/builtin/nuscenes/v1.0-mini'
if (target/'v1.0-mini/scene.json').exists() and (target/'.complete').exists():
    print('Dataset already extracted.');raise SystemExit
with tarfile.open(archive) as tar:
    members=tar.getmembers()
    for member in members:
        path=(target/member.name).resolve()
        if not path.is_relative_to(target.resolve()) or not (member.isfile() or member.isdir()):
            raise ValueError('Unsafe archive member: '+member.name)
    target.mkdir(parents=True,exist_ok=True)
    tar.extractall(target,members=members)
(target/'.complete').touch()
print('nuScenes v1.0-mini is ready:',target)
