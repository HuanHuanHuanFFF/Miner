"""Separate review of frozen wrappers, signs, both parent selectors, and caps."""
import ctypes,hashlib,json,pathlib,re,time
R=pathlib.Path(__file__).resolve().parent;T=R.parents[4]/'.runtime/eik-r03-rounding'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
parent=pathlib.Path('E:/Download/entry.c').read_text();source=(R/'entry.c').read_text()
expected_parent=parent
for name in ['sigmoid','tanh']:
    expected_parent=expected_parent.replace('uint32_t eik_'+name+'(uint32_t w)',
                                          'static uint32_t rounding_parent_'+name+'(uint32_t w)')
assert source.startswith(expected_parent+'\n')
def exp_body(text):
    i=text.rindex('uint32_t eik_exp(uint32_t w)');j=text.index('\n}',i)+2
    return text[i:j]
assert exp_body(parent)==exp_body(source)
fragment=(R/'shared_tail_u32.c').read_text()
assert not re.search(r'\b(?:u?int64_t|float|double)\b',re.sub(r'/\*.*?\*/','',fragment,flags=re.S))
assert len((R/'entry.c').read_bytes())<=262144
checks=[];begin=time.monotonic()
for selector in [0,1]:
    lib=ctypes.CDLL(str((T/('review-%d.dll'%selector)).resolve()))
    for function in ['sigmoid_positive','sigmoid_negative','tanh_positive','tanh_negative']:
        f=getattr(lib,'review_'+function);f.argtypes=[ctypes.c_void_p]*3;f.restype=ctypes.c_uint32
        first,old,new=ctypes.c_uint32(),ctypes.c_uint32(),ctypes.c_uint32()
        before=time.monotonic();bad=int(f(ctypes.byref(first),ctypes.byref(old),ctypes.byref(new)))
        row={'selector':selector,'function':function,'words':0x03800000,'mismatches':bad,
             'first_word':hex(first.value),'old':hex(old.value),'new':hex(new.value),'seconds':time.monotonic()-before}
        checks.append(row);print(row,flush=True)
        assert bad==0,row
out={'status':'PASS','reviewed_source_sha256':sha(R/'entry.c'),
     'reviewer_script_sha256':sha(pathlib.Path(__file__)),'review_harness_sha256':sha(R/'integration_review.c'),
     'total_pairwise_comparisons':sum(c['words'] for c in checks),'checks':checks,
     'parent_prefix_only_two_entry_renames':True,'exp_source_body_identical':True,
     'new_fragment_has_no_64bit_or_float_types':True,'source_bytes':(R/'entry.c').stat().st_size,
     'seconds':time.monotonic()-begin,
     'review_libraries':{str(s):sha(T/('review-%d.dll'%s)) for s in [0,1]},
     'limits':['same-host independent harness review, not an independent runner',
               'finite covered-domain equality does not establish official all-input/all-target acceptance']}
(R/'integration-review.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='checks'},indent=2))
