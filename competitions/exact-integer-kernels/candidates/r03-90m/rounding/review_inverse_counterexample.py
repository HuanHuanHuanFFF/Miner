import hashlib,json,pathlib
R=pathlib.Path(__file__).resolve().parent
M=1<<32;indices=[0,2,4,6,8]
residues=[((i+1)*(((i+M-1)%M)>>1))%M for i in indices]
second=[(residues[i+2]-2*residues[i+1]+residues[i])%M for i in range(3)]
assert residues==[M//2-1,0,5,14,27]
assert second==[M//2+4,4,4]
out={'purpose':'scope counterexample only; not a counterexample to the measured target-cell exclusion',
     'modulus':M,'inner_shift':1,'a':1,'b':M-1,'indices':indices,'residues':residues,
     'second_differences_modulo_M':second,'constant_second_difference':False,
     'missing_condition':'inner affine value must not change uint32 wrap count before logical right shift',
     'script_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()}
(R/'inverse-counterexample.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
