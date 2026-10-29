#!/usr/bin/env python3
"""Offline, backed-up migration from the original five-table prototype."""
from pathlib import Path
import datetime
import shutil
import subprocess
root=Path(__file__).resolve().parents[1]
backend=root/'backend'
db=backend/'data/database/drivescope.mv.db'
if not db.exists():
    print('New database: application will create schema.');raise SystemExit
jars=list((backend/'.m2/com/h2database/h2').glob('*/*.jar'))
if not jars:raise SystemExit('H2 dependency missing; run Maven first.')
backup=root/'backups'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
backup.mkdir(parents=True,exist_ok=True)
shutil.copy2(db,backup/db.name)
sql="""ALTER TABLE app_users ALTER COLUMN role VARCHAR(40);
UPDATE app_users SET role='ENTERPRISE_ADMIN' WHERE role='ENTERPRISE';
ALTER TABLE vehicle ALTER COLUMN owner_id DROP NOT NULL;
ALTER TABLE vehicle ADD COLUMN IF NOT EXISTS version BIGINT DEFAULT 0 NOT NULL;
ALTER TABLE analysis_job ALTER COLUMN result_json VARCHAR(1000000);
"""
result=subprocess.run(['java','-cp',str(jars[-1]),'org.h2.tools.Shell','-url','jdbc:h2:file:'+str(backend/'data/database/drivescope')+';IFEXISTS=TRUE','-user','sa','-password','','-sql',sql],capture_output=True,text=True)
if result.returncode or 'Error' in result.stdout or 'Exception' in result.stderr:
    raise SystemExit(result.stdout+result.stderr+'\nBackup: '+str(backup))
print('Role and vehicle migration complete. Backup:',backup)
