"""Audit unchanged data/selection and bind the local verification packet."""
import json
import re

from build import HERE, PARENT, PIN, sha


def constants(s):
    values=[]
    for m in re.finditer(r"\bstatic const\b",s):
        depth=0
        for j in range(m.start(),len(s)):
            ch=s[j]
            depth+=(ch in "({[")-(ch in ")}]")
            if ch==";" and depth==0:
                values.append(s[m.start():j+1])
                break
        else:
            raise ValueError("unterminated const declaration")
    return values


def main():
    source=PARENT.read_bytes()
    assert sha(source)==PIN
    original=source.decode("ascii").replace("\r\n","\n")
    data=constants(original)
    assert len(data)>=15
    for n in ("entry.c","prune.c"):
        candidate=(HERE/n).read_text(encoding="ascii")
        assert data==constants(candidate), (n,"table bytes")
        assert re.findall(r"^\s*#.*$",original,re.M)==re.findall(r"^\s*#.*$",candidate,re.M)
        assert sorted(re.findall(r"^uint32_t (eik_\w+)\(uint32_t w\)\n\{",candidate,re.M))==[
            "eik_exp","eik_sigmoid","eik_tanh"]
    # cV uses <<23, so enumerate its entire range and both denominator flags.
    for e in range(512):
        value=e<<23
        for fl in (0,1):
            assert (value<<32)//((1<<32)+fl)==value-(fl and value!=0)
    builds={k:json.loads((HERE/f).read_text())["entry_sha256"]
            for k,f in (("cfg","build.json"),("prune","prune-build.json"))}
    for k,f in (("cfg","entry.c"),("prune","prune.c")):
        assert sha((HERE/f).read_bytes())==builds[k]
    local={}
    for e in (0,1):
        t=json.loads((HERE/f"check-selector-{e}.json").read_text())
        assert t["mismatches"]==0 and t["selector"]==e
        assert t["sources_sha256"]=={"base":PIN,**builds}
        assert t["driver_sha256"]==sha((HERE/"check.c").read_bytes())
        local[e]=t["comparisons_vs_parent"]["total"]
    asm=json.loads((HERE/"layout.json").read_text())
    assert asm["machine_host"]["source_sha256"]=={"base":PIN,**builds}
    for d in asm["abi_probe"]["record"].values():
        assert sha((HERE/d["file"]).read_bytes())==d["sha256"]
    files=sorted(p.name for p in HERE.iterdir()
                 if p.is_file() and p.name not in ("FROZEN.json","README.md"))
    rec={"parent_sha256":PIN,"candidates":builds,
         "unchanged_const_declarations":len(data),"unchanged_preprocessor":True,
         "all_low_word_division_cases":1024,"local_total_comparisons_by_selector":local,
         "bytes_and_sha256":{n:{"bytes":(HERE/n).stat().st_size,"sha256":sha((HERE/n).read_bytes())}
                             for n in files},
         "target_fixed_runner":"NOT_RUN","official_fullcheck":"NOT_RUN"}
    text=json.dumps(rec,indent=2)+"\n"
    (HERE/"FROZEN.json").write_bytes(text.encode("ascii"))
    print({k:v for k,v in rec.items() if k!="bytes_and_sha256"})


if __name__=="__main__":
    main()
