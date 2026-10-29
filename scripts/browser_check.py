#!/usr/bin/env python3
"""Browser smoke checks using local Chrome's DevTools protocol (websocket-client)."""
import base64,json,subprocess,tempfile,time,urllib.request
from pathlib import Path
import websocket
ROOT=Path(__file__).resolve().parents[1]
profile=tempfile.mkdtemp(prefix='drivescope-chrome-')
chrome='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
process=subprocess.Popen([chrome,'--headless=new','--disable-gpu','--no-proxy-server','--no-first-run','--no-default-browser-check','--remote-debugging-port=9223','--remote-allow-origins=http://localhost:9223','--user-data-dir='+profile,'--window-size=1440,1100','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    tabs=[]
    for _ in range(80):
        try:
            tabs=json.load(urllib.request.urlopen('http://127.0.0.1:9223/json',timeout=1));break
        except Exception:time.sleep(.25)
    ws=websocket.create_connection(next(tab for tab in tabs if tab.get('type')=='page')['webSocketDebuggerUrl'],origin='http://localhost:9223',timeout=30)
    counter=0;errors=[]
    def send(method,params=None):
        global counter
        counter+=1;target=counter;ws.send(json.dumps({'id':target,'method':method,'params':params or {}}))
        while True:
            response=json.loads(ws.recv())
            if response.get('method')=='Runtime.exceptionThrown':errors.append(response['params']['exceptionDetails'].get('text','JS exception'))
            if response.get('id')==target:
                if 'error' in response:raise RuntimeError(response['error'])
                return response.get('result',{})
    def js(code):
        result=send('Runtime.evaluate',{'expression':code,'awaitPromise':True,'returnByValue':True})
        if 'exceptionDetails' in result:raise AssertionError(result['exceptionDetails'])
        return result.get('result',{}).get('value')
    def navigate(path):
        response=send('Page.navigate',{'url':'http://127.0.0.1:5173'+path})
        assert not response.get('errorText'),response
        for _ in range(80):
            if js("location.origin==='http://127.0.0.1:5173' && !!document.querySelector('main')"):
                time.sleep(.5);return
            time.sleep(.25)
        raise AssertionError('Page did not mount: '+str(js('location.href')))
    send('Runtime.enable');send('Page.enable')
    navigate('/login')
    def login(user):
        data=js("(async()=>{const r=await fetch('/api/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:"+json.dumps(user)+",password:'12345'})});const data=await r.json();localStorage.setItem('token',data.token);return data.user.role})()")
        return data
    assert login('researcher')=='RESEARCHER'
    navigate('/app/dataset')
    for _ in range(30):
        count=js("Array.from(document.querySelectorAll('.camera-grid img')).filter(i=>i.complete&&i.naturalWidth>0).length")
        if count==6:break
        time.sleep(.5)
    assert count==6, 'Six camera images must load'
    assert js("document.querySelectorAll('tbody tr').length")>0
    tested=['researcher/dataset']
    for user,paths in [('driver',['/app/vehicles','/app/analysis','/app/reviews','/app/realtime']),('reviewer',['/app/reviews']),('enterprise',['/app/vehicles','/app/organization','/app/reviews']),('admin',['/admin/llm'])]:
        js("fetch('/api/auth/logout',{method:'POST',headers:{Authorization:'Bearer '+localStorage.getItem('token')}})")
        login(user)
        for path in paths:
            navigate(path)
            assert js("!!document.querySelector('h1')"), user+path
            assert not js("Array.from(document.querySelectorAll('.error')).some(e=>e.textContent.trim())"), user+path+' error'
            tested.append(user+path)
    js("fetch('/api/auth/logout',{method:'POST',headers:{Authorization:'Bearer '+localStorage.getItem('token')}})")
    login('researcher')
    navigate('/app/dataset')
    time.sleep(1)
    login('driver')
    navigate('/app/realtime')
    assert js("(async()=>{\nconst selects=document.querySelectorAll('main select');selects[0].value='video';selects[0].dispatchEvent(new Event('change',{bubbles:true}));await new Promise(r=>setTimeout(r,100));\nconst auth={Authorization:'Bearer '+localStorage.getItem('token')};const scenes=await (await fetch('/api/datasets/scenes',{headers:auth})).json();const frames=await (await fetch('/api/datasets/scenes/'+scenes[0].token+'/frames',{headers:auth})).json();const sample=await (await fetch('/api/datasets/samples/'+frames[0].token,{headers:auth})).json();const blob=await (await fetch(sample.cameras[0].url,{headers:auth})).blob();const bitmap=await createImageBitmap(blob);\nconst canvas=document.createElement('canvas');canvas.width=640;canvas.height=360;const ctx=canvas.getContext('2d');ctx.drawImage(bitmap,0,0,640,360);const stream=canvas.captureStream(5),chunks=[];const recorder=new MediaRecorder(stream,{mimeType:'video/webm'});recorder.ondataavailable=e=>chunks.push(e.data);const recording=new Promise(resolve=>recorder.onstop=()=>resolve(new Blob(chunks,{type:'video/webm'})));recorder.start();const draw=setInterval(()=>ctx.drawImage(bitmap,0,0,640,360),180);await new Promise(r=>setTimeout(r,2200));clearInterval(draw);recorder.stop();const video=await recording;stream.getTracks().forEach(t=>t.stop());bitmap.close();const transfer=new DataTransfer();transfer.items.add(new File([video],'browser-live-test.webm',{type:'video/webm'}));const input=document.querySelector('input[type=file]');input.files=transfer.files;input.dispatchEvent(new Event('change',{bubbles:true}));await new Promise(r=>setTimeout(r,100));document.querySelector('main button.primary').click();return video.size;\n})()")>0
    frame_loaded=False
    for _ in range(40):
        frame_loaded=js("!!document.querySelector('.detection-frame img')")
        if frame_loaded:break
        time.sleep(.5)
    assert frame_loaded, 'Realtime video must produce a real analysis result'
    assert not js("Array.from(document.querySelectorAll('.error')).some(e=>e.textContent.trim())"), 'Realtime page error'
    js("Array.from(document.querySelectorAll('button')).find(b=>b.textContent.trim()==='Stop')?.click()")
    tested.append('driver/realtime-video-to-YOLO')
    js("fetch('/api/auth/logout',{method:'POST',headers:{Authorization:'Bearer '+localStorage.getItem('token')}})")
    assert not errors,errors
    result={'result':'PASS','pages':tested,'loadedCameras':6,'uncaughtJavaScriptErrors':errors}
    (ROOT/'.runtime/browser-result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps(result,ensure_ascii=False,indent=2))
    ws.close()
finally:
    process.terminate()
    try:process.wait(timeout=30)
    except subprocess.TimeoutExpired:process.kill()
