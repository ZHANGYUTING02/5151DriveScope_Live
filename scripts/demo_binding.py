#!/usr/bin/env python3
"""Register and bind a demo vehicle without changing existing ownership."""
import datetime,json,urllib.request
BASE='http://127.0.0.1:8080/api'
def api(path,token='',data=None):
    headers={'Content-Type':'application/json'}
    if token:headers['Authorization']='Bearer '+token
    req=urllib.request.Request(BASE+path,headers=headers,data=None if data is None else json.dumps(data).encode())
    with urllib.request.urlopen(req,timeout=15) as response:return json.load(response)
api('/health')
tokens=[]
try:
    enterprise=api('/auth/login',data={'username':'enterprise','password':'12345'});tokens.append(enterprise['token'])
    driver=api('/auth/login',data={'username':'driver','password':'12345'});tokens.append(driver['token'])
    org=enterprise['user']['organization']
    existing=api('/vehicles',enterprise['token'])
    prefix='DS-DEMO-BIND-'+datetime.date.today().strftime('%Y%m%d')
    bound=next((v for v in existing if v['vehicleCode']==prefix and v['ownerId']==driver['user']['id']),None)
    if bound is None:
        code=prefix
        codes={v['vehicleCode'] for v in existing}
        suffix=1
        while code in codes:
            code=prefix+'-'+str(suffix);suffix+=1
        registered=api('/vehicles',enterprise['token'],{'vehicleCode':code,'modelName':'Vision X1 binding demo'})
        bound=api('/vehicles/bind',driver['token'],{'vehicleCode':code,'organization':org,'bindingCode':registered['bindingCode']})
    found=next(v for v in api('/vehicles',driver['token']) if v['id']==bound['id'])
    assert found['ownerId']==driver['user']['id'] and found['manufacturer']==org
    print(json.dumps({'status':'BOUND','vehicleCode':found['vehicleCode'],'modelName':found['modelName'],'driverAccount':'driver','ownerName':found['ownerName'],'enterprise':found['manufacturer'],'vehicleId':found['id']},ensure_ascii=False,indent=2))
finally:
    for token in tokens:
        try:api('/auth/logout',token,{})
        except Exception:pass
