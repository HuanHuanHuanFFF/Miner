"""Print the exact integration-build recipe; execution is explicit, not default.

The original evidence should be preserved before any fresh benchmark replay.
Run in an isolated checkout if new timings/results are required.
"""
import argparse,json,pathlib,subprocess
R=pathlib.Path(__file__).resolve().parent;ROOT=R.parents[4];T=ROOT/'.runtime/eik-r03-rounding'
P=pathlib.Path('E:/Download/entry.c');H=ROOT/'.runtime/eik-r01/eik.h'
FLAGS=['-O2','-std=c11','-ffreestanding','-fno-builtin','-ftrivial-auto-var-init=zero','-fno-unwind-tables']
commands=[]
for selector in [0,1]:
    common=['gcc',*FLAGS,'-DEIK_SEL='+str(selector),'-include',str(H)]
    commands.append(common+['-c',str(P),'-Deik_sigmoid=baseline_sigmoid','-Deik_tanh=baseline_tanh','-Deik_exp=baseline_exp','-o',str(T/('baseline-%d.o'%selector))])
    commands.append(common+['-c',str(R/'entry.c'),'-o',str(T/('candidate-%d.o'%selector))])
    objects=[str(T/('baseline-%d.o'%selector)),str(T/('candidate-%d.o'%selector))]
    commands.append(['gcc','-O2','-shared',str(R/'native_bench.c'),*objects,'-o',str(T/('pair-%d.dll'%selector))])
    commands.append(['gcc','-O2','-shared',str(R/'integration_review.c'),*objects,'-o',str(T/('review-%d.dll'%selector))])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--execute',action='store_true');a=p.parse_args()
    if a.execute:
        T.mkdir(parents=True,exist_ok=True)
        for command in commands:subprocess.run(command,check=True)
    else:print(json.dumps({'cwd':str(ROOT),'compiler_commands':commands},indent=2))
