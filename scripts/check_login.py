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
    assert js("!!document.querySelector('.signin-page')")
    assert js("document.documentElement.scrollWidth<=innerWidth")
    assert js("document.querySelectorAll('.demo-role-grid button').length===5")
    js("document.querySelector('.password-toggle').click()")
    assert js("document.querySelector('#signin-password').type==='text'")
    js("document.querySelector('.password-toggle').click()")
    assert js("document.querySelector('#signin-password').type==='password'")
    shot=send('Page.captureScreenshot',{'format':'png'})
    (ROOT/'verification/login-desktop.png').write_bytes(base64.b64decode(shot['data']))
    send('Emulation.setDeviceMetricsOverride',{'width':390,'height':844,'deviceScaleFactor':1,'mobile':True})
    time.sleep(.3)
    assert js("innerWidth===390 && document.documentElement.scrollWidth<=390")
    shot=send('Page.captureScreenshot',{'format':'png','captureBeyondViewport':True})
    (ROOT/'verification/login-mobile.png').write_bytes(base64.b64decode(shot['data']))
    send('Emulation.clearDeviceMetricsOverride')
    js("document.querySelector('#signin-password').value='wrong-password';document.querySelector('#signin-password').dispatchEvent(new Event('input',{bubbles:true}));document.querySelector('.signin-submit').click()")
    for _ in range(40):
        if js("!!document.querySelector('.signin-error')"):break
        time.sleep(.2)
    assert js("!!document.querySelector('.signin-error')"), 'Login errors visible'
    js("document.querySelector('.demo-role-grid button').click();document.querySelector('.signin-submit').click()")
    for _ in range(40):
        if js("!!document.querySelector('.driver-dashboard')"):break
        time.sleep(.2)
    assert js("location.pathname==='/app' && !!document.querySelector('.driver-dashboard')"), 'Driver login'
    js("(async()=>{await fetch('/api/auth/logout',{method:'POST',headers:{Authorization:'Bearer '+localStorage.getItem('token')}});localStorage.removeItem('token')})()")
    navigate('/login')
    js("document.querySelectorAll('.demo-role-grid button')[4].click();document.querySelector('.signin-submit').click()")
    for _ in range(40):
        if js("location.pathname==='/admin'"):break
        time.sleep(.2)
    assert js("location.pathname==='/admin'"), 'Admin login'
    js("(async()=>{await fetch('/api/auth/logout',{method:'POST',headers:{Authorization:'Bearer '+localStorage.getItem('token')}});localStorage.removeItem('token')})()")
    assert not errors,errors
    print('PASS: desktop/mobile layout, role selection, password toggle, error message, driver and admin login redirects; no JavaScript exceptions')
    ws.close()
finally:
    process.terminate()
    try:process.wait(timeout=10)
    except subprocess.TimeoutExpired:process.kill()
