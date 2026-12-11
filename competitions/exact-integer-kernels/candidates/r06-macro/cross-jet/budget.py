"""Projected costs using only public seedless same-argument measurements."""
import json
import math
from pathlib import Path
import sys
from hashlib import sha256

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent/"dispatch-residual"


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def run():
    path = HERE/"screen.json"
    doc = json.loads(path.read_bytes())
    assert doc["driver"]==sha(HERE/"screen.py")
    assert all(sha(ROOT/n)==v for n,v in doc["parents"].items())
    sys.path.insert(0,str(ROOT))
    import price as p
    assert Path(p.__file__).resolve() == ROOT/"price.py"
    history,meta = p.history()
    result = {}
    for evidence in (False, True):
        for fee,mode in ((0,"tag"),(8,"free"),(8,"tag"),(8,"post"),(14,"post")):
            rows={}
            for (t,f),observed in history.items():
                caps={int(v["base"],16):v["cap"] if evidence else p.N for v in doc["rows"] if v["function"]==f}
                rows[t+"/"+f] = [p.tally(observed,f,g,caps,fee,mode) for g in range(3)]
            term = math.prod((b/a)**(z/6) for group in rows.values()
                             for z,(a,b,w) in zip(p.POWERS,group))
            sizes = {"full_bank":4096,"plus_old":4096}
            ratios = {}
            for name,added in sizes.items():
                r = math.prod((65536+fr+added+(name=="plus_old")*old)/(65536+old)
                              for fr,old in zip(p.FRONT,p.OLD))**.25
                ratios[name] = r*term
            result[f"{'cuts' if evidence else 'free'}/{fee}/{mode}"]={"lanes":rows,"ratios":ratios}
    return {"driver":sha(Path(__file__)),"geometry":sha(path),"inputs":meta,"grid":sum(map(len,history.values())),
            "old_sizes":p.OLD,"front_sizes":p.FRONT,"table_bytes":4096,
            "groups":"typical,wide,uniform; each [old,lower price,minimum mass not served]",
            "proxy":result}


if __name__=="__main__":
    r=run()
    (HERE/"budget.json").write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))
    print({k:v["ratios"]["full_bank"] for k,v in r["proxy"].items()})
