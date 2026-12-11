"""Attribute real fixed-toolchain exp counts to instructions and memory draws.

Never used for scored execution. Reuses Core in a fresh diagnostic run with
one added read hook; original block counter stays intact.
"""

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path.cwd()))
from eik.emu import Core, RAM
from eik.toolchain import guest_image, sha
from elftools.elf.elffile import ELFFile
import unicorn as uc

GROUPS=("directed_near","normal_center","near_left","near_right")


class Trace(Core):
    def __init__(self,image,target):
        super().__init__(image,target)
        self.mnemonics=Counter()
        self.reads=Counter()
        self.cache={}
        with open(image,"rb") as f:
            elf=ELFFile(f)
            self.elf_ranges=[
                (s["sh_addr"],s["sh_addr"]+s["sh_size"],
                 "elf_code_or_literal" if s["sh_flags"]&4 else "elf_const_data")
                for s in elf.iter_sections() if s["sh_flags"]&2 and s["sh_size"]
            ]
        self.rd_hook=self.u.hook_add(uc.UC_HOOK_MEM_READ,self._read)

    def _read(self,u,kind,addr,size,value,context):
        if addr>=RAM:
            category="ram_stack_or_buffer"
        else:
            category=next((tag for a,b,tag in self.elf_ranges if a<=addr and addr+size<=b),
                          "elf_other")
        self.reads[category]+=1

    def _block(self,u,addr,size,ignored):
        super()._block(u,addr,size,ignored)
        key=addr,size
        if key not in self.cache:
            ops=Counter(it[2] for it in self.dis.disasm_lite(bytes(u.mem_read(addr,size)),addr))
            assert sum(ops.values())==self.blocks[key]
            self.cache[key]=ops
        self.mnemonics.update(self.cache[key])

    def trace(self,w):
        self.reads.clear()
        self.mnemonics.clear()
        y,count=self.call("exp",w)
        assert sum(self.mnemonics.values())==count
        return y,count,dict(self.mnemonics),dict(self.reads)


def grid():
    # Distinguish both exponent boundaries of the specialized path from
    # representative interior mantissas; no source- or benchmark-dependent words.
    for s in (0,1):
        for e in range(-12,5):
            word=(s<<31)|((e+127)<<23)
            group=("directed_near" if e < -10 else "near_left" if e==-10 else
                   "normal_center" if e<3 else "near_right")
            for i in range(32):
                f=(i<<18)|((i*0xcfad1+e*0xb789+s*0xabb53)&((1<<18)-1))
                yield s,e,group,word|f


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("family",type=Path)
    p.add_argument("baseline",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    plan=json.loads((args.family/"family-plan.json").read_bytes())
    records=[plan["primary"],*plan["controls"]]
    paths={"base":args.baseline.resolve()}
    for r in records:
        src= (args.family/f"{r['label']}.c").resolve()
        assert sha(src)==r["sha256"]
        paths[r["label"]]=src
    result={"scope":"exp on fixed unscored grid; count and dataflow diagnostics only",
            "source_sha256":{label:sha(s) for label,s in paths.items()},"targets":{}}
    raw=args.out.with_suffix(".jsonl.gz")
    with raw.open("wb") as f,gzip.GzipFile(fileobj=f,filename="",mtime=0,mode="wb") as gz:
        for target in ("rv32im","thumbv6m"):
            images={n:guest_image(s,target) for n,s in paths.items()}
            cores={n:Trace(im,target) for n,im in images.items()}
            report={k:{n:{"n":0,"instructions":0,"mnemonics":Counter(),
                           "memory_reads":Counter()} for n in cores} for k in GROUPS}
            for s,e,k,w in grid():
                truth=None
                for n,core in cores.items():
                    y,cnt,mns,rds=core.trace(w)
                    if truth is None:
                        truth=y
                    assert y==truth,(target,n,f"{w:08x}",truth,y)
                    row=[target,n,s,e,k,f"{w:08x}",f"{y:08x}",cnt,mns,rds]
                    gz.write(json.dumps(row,separators=(",",":")).encode("ascii")+b"\n")
                    summ=report[k][n]
                    summ["n"]+=1
                    summ["instructions"]+=cnt
                    summ["mnemonics"].update(mns)
                    summ["memory_reads"].update(rds)
            for d in report.values():
                for v in d.values():
                    v["mean_instructions"]=v["instructions"]/v["n"]
            result["targets"][target]={"groups":report,"images_sha256":{n:sha(x) for n,x in images.items()}}
    result["raw_sha256"]=hashlib.sha256(raw.read_bytes()).hexdigest()
    args.out.write_text(json.dumps(result,indent=2)+"\n",encoding="ascii",newline="\n")
    print(result["raw_sha256"])


if __name__=="__main__":
    main()
