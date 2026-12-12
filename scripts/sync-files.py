"""Publish the data-only distribution files over the Gitee v5 contents API."""
import base64
import hashlib
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, HTTPRedirectHandler, build_opener

class Direct(HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None

base = "https://gitee.com/api/v5/repos/gsn6325/smartledger-updates/contents/"
opener = build_opener(Direct())
for name in ("README.md","LICENSE","updates/latest.slu"):
    local=Path(name)
    if not local.is_file():
        continue
    url=base+name
    data=local.read_bytes()
    fields=dict(branch="main",message="Sync "+name,access_token=os.environ["GITEE_TOKEN"],
                content=base64.b64encode(data).decode())
    try:
        with opener.open(url+"?ref=main",timeout=20) as resp:
            old=json.load(resp)
        if old == []: raise HTTPError(url,404,'empty',None,None)
        if base64.b64decode(old['content'])==data:
            print("Current:",name)
            continue
        fields["sha"]=old["sha"]
    except HTTPError as exc:
        if exc.code!=404: raise SystemExit("Gitee read failed HTTP "+str(exc.code))
    req=Request(url,data=json.dumps(fields).encode(),method="PUT" if "sha" in fields else "POST",
                headers={"Content-Type":"application/json"})
    try:
        with opener.open(req,timeout=25) as resp:
            result=json.load(resp)
    except HTTPError as e:
        raise SystemExit("Gitee contents write failed for "+name+" HTTP "+str(e.code)) from None
    print("Synced",name,hashlib.sha256(data).hexdigest())
