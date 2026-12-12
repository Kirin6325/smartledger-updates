"""Create only the dedicated public mirror if missing. Do not change existing visibility."""
import json, os, urllib.request, urllib.error

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None

base = 'https://gitee.com/api/v5'
slug = 'smartledger-updates'
owner = 'gsn6325'
opener = urllib.request.build_opener(NoRedirect())
try:
    with opener.open(base+'/repos/'+owner+'/'+slug,timeout=20) as resp:
        repo=json.load(resp)
except urllib.error.HTTPError as e:
    if e.code!=404: raise SystemExit('Public lookup failed HTTP '+str(e.code))
    data=dict(access_token=os.environ['GITEE_TOKEN'],name=slug,path=slug,private=False,
              auto_init=False,description='SmartLedger 本地增强版安装包与记账规则更新')
    req=urllib.request.Request(base+'/user/repos',data=json.dumps(data).encode(),
                               headers={'Content-Type':'application/json'})
    try:
        with opener.open(req,timeout=25) as resp:
            repo=json.load(resp)
    except urllib.error.HTTPError as failure:
        raise SystemExit('Mirror creation failed HTTP '+str(failure.code)) from None
if repo.get('full_name')!=owner+'/'+slug:
    raise SystemExit('Unexpected Gitee repository')
print('Mirror ready. Public access:',not repo.get('private'))
