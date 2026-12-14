"""Conservative interval audit of every signed 32-bit operation in the new core."""
import hashlib,json,pathlib
R=pathlib.Path(__file__).resolve().parent
data=json.loads((R/'coefficient-certificate.json').read_text())
MIN,MAX=-(1<<31),(1<<31)-1
observed={}
def record(name,bounds):
    assert MIN<=bounds[0]<=bounds[1]<=MAX,(name,bounds)
    if name not in observed:observed[name]=list(bounds)
    else:observed[name]=[min(observed[name][0],bounds[0]),max(observed[name][1],bounds[1])]
    return bounds
def add(a,b):return (a[0]+b[0],a[1]+b[1])
def mul(a,b):
    v=[a[0]*b[0],a[0]*b[1],a[1]*b[0],a[1]*b[1]]
    return min(v),max(v)
def mul15(a,name):
    t=(-32768,32767)
    hi=(a[0]//32768,a[1]//32768)
    hp=record(name+'.high_product',mul(hi,t))
    lp=record(name+'.low_product',mul((0,32767),t))
    record(name+'.partial_add',add(hp,(lp[0]//32768,lp[1]//32768)))
    p=mul(a,t)
    return record(name+'.result',(p[0]//32768,p[1]//32768))
mantissa_min=1<<32;mantissa_max=0;floor_y_min=1<<32;floor_y_max=0
for row in data['cells']:
    c=row['quantized_coefficients'];t=(-32768,32767)
    p=record('c4_times_t',mul((c[4],c[4]),t))
    v=record('stage3',add((c[3],c[3]),(p[0]//32768,p[1]//32768)))
    v=record('stage2',add((c[2],c[2]),mul15(v,'stage3_mul')))
    v=record('low_linear',add((c[1]&65535,c[1]&65535),mul15(v,'stage2_mul')))
    v=mul15(v,'low_linear_mul')
    h=c[1]//65536
    q=mul15((h,h),'high_linear_mul')
    tail=record('final_tail',add((c[0]&65535,(c[0]&65535)+65534),v))
    m=record('final_mantissa',add(add((c[0]//65536,c[0]//65536),q),(tail[0]//65536,tail[1]//65536)))
    mantissa_min=min(mantissa_min,m[0]);mantissa_max=max(mantissa_max,m[1])
    assert (1<<22)<=m[0]<=m[1]<(1<<25)
    # Conservative exact-Horner numerator enclosure, then the Q31 tanh subtraction.
    bound=sum(abs(v) for v in c[1:])+4
    lo,hi=c[0]-bound,c[0]+bound;d=39-row['exponent']
    assert 0<lo<=hi<(1<<(d-1))
    yl=((1<<d)-2*hi)>>(d-31);yh=((1<<d)-2*lo)>>(d-31)
    floor_y_min=min(floor_y_min,yl);floor_y_max=max(floor_y_max,yh)
    assert 0<yl<=yh<(1<<31)
    for value in [yl,yh]:assert 3<=value.bit_length()-1-23<=7
    encoded=row['exponent']+127
    assert 1<=126-encoded<=23 and 9<=134-encoded<=31
out={'status':'PASS','scope':'new shared 32-bit core and output transforms only; parent audit not repeated',
     'signed_operation_bounds':observed,'mantissa_bounds':[mantissa_min,mantissa_max],
     'tanh_q31_floor_bounds':[floor_y_min,floor_y_max],
     'source_sha256':hashlib.sha256((R/'shared_tail_u32.c').read_bytes()).hexdigest(),
     'audit_script_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
     'assumption':'signed right shifts implement arithmetic floor, as on the pinned compiler targets; target check still required'}
(R/'u32-range-audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
