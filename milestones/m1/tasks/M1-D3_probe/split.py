# M1-D3: the split=1 output of m1-d3-probe, one short line per face. usage: split.py <run.txt>...
import re,sys
for f in sys.argv[1:]:
    print('===',f)
    for l in open(f):
        if l.startswith('step'): print(l.split('held')[0].strip(),end=' ')
        elif l.startswith('  cell ('): print(re.sub(r'\s+',' ',l.split('| p4')[0])[6:],'|',re.sub(r'react \S+ ','',l.split('| p4')[1].strip()))
        elif 'faces of' in l:
            a,b=l.split('last step',1); b=b.split('A_other, extra):')[1]
            for x,i in zip(a.split(' | ')[1:],b.split('|')[1:]):
                t=x.split(); g=lambda k:t[t.index(k)+1]
                if 'still' in t[1]: continue
                print('     %s %-9s flux %s hllc %s dS %s work %s   last: %s'%(t[0],t[1],g('taken'),g('hllc'),g('dS'),g('work'),i.strip()[3:]))
            print('     CHECK',re.search(r'CHECK (\d+)',l)[1])
        elif l.startswith(' | sum-of-faces'): print('     all faces: flux',l.replace(' | sum-of-faces','').strip()[:150])
