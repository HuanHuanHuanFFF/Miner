import datetime,hashlib,json,pathlib
R=pathlib.Path(__file__).resolve().parent
files=[]
for p in sorted(R.iterdir()):
    if p.is_file() and p.name!='manifest.json':
        files.append({'path':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
out={'created_at':datetime.datetime.now().astimezone().isoformat(),'files':files,
     'total_bytes':sum(p['bytes'] for p in files),'count':len(files),
     'notes':['native binaries remain in .runtime/eik-r03-rounding; their hashes are in build/review receipts',
              'the manifest excludes itself and Python bytecode caches']}
(R/'manifest.json').write_text(json.dumps(out,indent=2));print({k:v for k,v in out.items() if k!='files'})
