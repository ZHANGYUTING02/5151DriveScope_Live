#!/usr/bin/env python3
"""Start/stop the local application; logs and PIDs live under .runtime/."""
import json
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RUNTIME=ROOT/'.runtime'
RUNTIME.mkdir(exist_ok=True)
PIDFILE=RUNTIME/'pids.json'

def free(port):
    with socket.socket() as sock:
        return sock.connect_ex(('127.0.0.1',port)) != 0

def stop():
    if not PIDFILE.exists():
        print('No managed processes.');return
    for name,pid in json.loads(PIDFILE.read_text()).items():
        try:
            cmd=subprocess.check_output(['ps','-p',str(pid),'-o','command='],text=True).strip()
            if any(k in cmd for k in ['worker/server.py','spring-boot:run','npm run dev','ollama serve']):
                os.killpg(pid,signal.SIGTERM)
                print('Stopped',name,pid)
        except (ProcessLookupError,subprocess.CalledProcessError,PermissionError):pass
    PIDFILE.unlink(missing_ok=True)

if len(sys.argv)>1 and sys.argv[1]=='stop':stop();raise SystemExit
if len(sys.argv)>1 and sys.argv[1]=='restart':
    stop()
    for _ in range(40):
        if all(free(port) for port in [8090,8080,5173]):break
        time.sleep(.25)
    # Tomcat can release its listening socket just before H2 releases the
    # embedded database file lock. Give shutdown hooks time to finish before
    # the migration opens the same database.
    time.sleep(1.5)
for port in [8090,8080,5173]:
    if not free(port):raise SystemExit(f'Port {port} is already in use. Stop the previous instance first.')
python=ROOT/'worker/.venv/bin/python'
if not python.exists():raise SystemExit('Set up worker/.venv using worker/requirements.txt first.')
subprocess.run([sys.executable,str(ROOT/'scripts/migrate_database.py')],check=True)
services=[]
ollama=Path('/Applications/Ollama.app/Contents/Resources/ollama')
if ollama.exists() and free(11434) and os.environ.get('DRIVESCOPE_SKIP_OLLAMA') != '1':
    services.append(('ollama',[str(ollama),'serve'],ROOT,'http://127.0.0.1:11434/api/tags'))
services += [('worker',[str(python),str(ROOT/'worker/server.py')],ROOT,'http://127.0.0.1:8090/health'),('backend',['mvn','-Dmaven.repo.local=.m2','spring-boot:run'],ROOT/'backend','http://127.0.0.1:8080/api/health'),('frontend',['npm','run','dev','--','--host','127.0.0.1','--strictPort'],ROOT/'frontend','http://127.0.0.1:5173')]
pids={};processes=[]
for name,cmd,cwd,url in services:
    with (RUNTIME/(name+'.log')).open('a') as log:
        environment={**os.environ,'DEBUG':'false'}
        if name=='ollama':environment['OLLAMA_MODELS']=str(ROOT/'.local/ollama-models')
        process=subprocess.Popen(cmd,cwd=cwd,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,env=environment)
    pids[name]=process.pid;processes.append((name,process,url))
PIDFILE.write_text(json.dumps(pids))
for name,process,url in processes:
    ready=False
    for _ in range(120):
        if process.poll() is not None:break
        try:
            with urllib.request.urlopen(url,timeout=1) as response:ready=response.status==200
            if ready:break
        except Exception:pass
        time.sleep(.5)
    print(f'{name}: {"ready" if ready else "FAILED (see .runtime log)"} {url}',flush=True)
    if not ready:raise SystemExit(1)
print('DriveScope is running. Login: admin / enterprise / driver / researcher / reviewer; local demo password: 12345',flush=True)
