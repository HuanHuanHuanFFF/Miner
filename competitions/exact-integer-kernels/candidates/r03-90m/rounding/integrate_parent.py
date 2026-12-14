"""Reproducible whole-file integration into accepted public parent #50."""
import hashlib,json,pathlib
R=pathlib.Path(__file__).resolve().parent
P=pathlib.Path('E:/Download/entry.c')
assert hashlib.sha256(P.read_bytes()).hexdigest()=='88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3'
parent=P.read_text(encoding='utf-8')
for name in ('sigmoid','tanh'):
    old='uint32_t eik_'+name+'(uint32_t w)'
    assert parent.count(old)==1
    parent=parent.replace(old,'static uint32_t rounding_parent_'+name+'(uint32_t w)')
fragment=(R/'shared_tail_u32.c').read_text()
# Remove leading indentation only; this keeps the generated whole source under 256 KiB.
fragment='\n'.join(line.lstrip() for line in fragment.splitlines())+'\n'
wrappers='''
uint32_t eik_sigmoid(uint32_t w)
{
uint32_t a=w&0x7fffffffu;
if (a>=0x3e000000u && a<0x41800000u)
return rounding_tail_u32(a,(w>>31)?0u:1u);
return rounding_parent_sigmoid(w);
}
uint32_t eik_tanh(uint32_t w)
{
uint32_t a=w&0x7fffffffu;
if (a>=0x3d800000u && a<0x41000000u)
return rounding_tail_u32(a+0x00800000u,2u)|(w&0x80000000u);
return rounding_parent_tanh(w);
}
'''
source=parent+'\n'+fragment+wrappers
data=source.encode()
assert len(data)<=256*1024,len(data)
(R/'entry.c').write_bytes(data)
out={'source_sha256':hashlib.sha256(data).hexdigest(),'source_bytes':len(data),
     'source_cap_bytes':256*1024,'source_cap_margin':256*1024-len(data),
     'parent_sha256':hashlib.sha256(P.read_bytes()).hexdigest(),
     'fragment_sha256':hashlib.sha256((R/'shared_tail_u32.c').read_bytes()).hexdigest(),
     'integration_script_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
     'covered_sigmoid_abs_domain':['0x3e000000','0x41800000 exclusive'],
     'covered_tanh_abs_domain':['0x3d800000','0x41000000 exclusive'],
     'exp':'original parent entry point and body unchanged',
     'outside_domains':'original parent fallback',
     'status':'RESEARCH CANDIDATE; official check/evaluate/fullcheck not run'}
(R/'integration.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
