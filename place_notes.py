from __future__ import annotations
import json, os, sys, tempfile, unicodedata
from pathlib import Path
def split_ext(n):
    i=n.rfind("."); return (n[:i],n[i:]) if i>0 else (n,"")
def clean(n):
    n="".join(c for c in n if c not in "/\\" and unicodedata.category(c)!="Cc").strip()
    if not n or n in {".",".."}: return "Untitled.txt"
    b,e=split_ext(n)
    if len(n)>100: n=e[:100] if len(e)>=100 else b[:100-len(e)].rstrip(" ")+e
    return n
def index(d):
    x={}
    with os.scandir(d) as it:
        for e in it: x.setdefault(e.name.casefold(),[]).append(Path(e.path))
    for v in x.values(): v.sort(key=lambda p:p.name)
    return x
def read_regular(p):
    try: return p.read_bytes() if p.is_file() and not p.is_symlink() else None
    except OSError: return None
def atomic_write(d,target,data):
    temp=None
    try:
        with tempfile.NamedTemporaryFile("wb",dir=d,prefix=".place-note-",delete=False) as f:
            temp=f.name; f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(temp,target); temp=None
    finally:
        if temp is not None:
            try: os.unlink(temp)
            except FileNotFoundError: pass
def place_note(folder,name,content):
    """Save bytes without overwriting different content; return (Path, action)."""
    d=Path(folder); d.mkdir(parents=True,exist_ok=True)
    if not isinstance(content,bytes): raise TypeError("content must be bytes")
    n=clean(name); b,e=split_ext(n); old=index(d)
    for i in range(1000000):
        candidate=n if i==0 else f"{b} ({i}){e}"
        matches=old.get(candidate.casefold(),[])
        if not matches:
            p=d/candidate; atomic_write(d,p,content)
            return p,"created" if i==0 else "renamed"
        for p in matches:
            if read_regular(p)==content: return p,"reused"
    raise RuntimeError("no free note name found")
def seed(d,entries):
    d.mkdir(parents=True,exist_ok=True)
    for item in entries:
        p=d/clean(item["name"]); data=item["content"].encode("utf-8")
        if p.exists():
            if p.read_bytes()==data: continue
            raise FileExistsError(f"refusing to replace {p.name}")
        atomic_write(d,p,data)
def main(argv=None):
    a=sys.argv[1:] if argv is None else argv
    if len(a)!=2:
        print("Usage: python place_notes.py downloads.json <folder>",file=sys.stderr); return 2
    try:
        with open(a[0],encoding="utf-8") as f: data=json.load(f)
        d=Path(a[1]); seed(d,data.get("existing_files",[])); result=[]
        for item in data["downloads"]:
            p,action=place_note(d,item["name"],item["content"].encode("utf-8"))
            result.append({"id":item["id"],"file":p.name,"action":action})
        print(json.dumps(result,ensure_ascii=True,indent=2)); return 0
    except (OSError,ValueError,KeyError,TypeError,json.JSONDecodeError) as e:
        print(f"error: {e}",file=sys.stderr); return 1
if __name__=="__main__": raise SystemExit(main())
