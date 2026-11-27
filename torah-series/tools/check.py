import re,sys,glob
counts={
'G':[31,25,24,26,32,22,24,22,29,32,32,20,18,24,21,16,27,33,38,18,34,24,20,67,34,35,46,22,35,43,54,33,20,31,29,43,36,30,23,23,57,38,34,34,28,34,31,22,33,26],
'E':[22,25,22,31,23,30,29,28,35,29,10,51,22,31,27,36,16,27,25,23,37,30,33,18,40,37,21,43,46,38,18,35,23,35,35,38,29,31,43,38],
'L':[17,16,17,35,26,23,38,36,24,20,47,8,59,57,33,34,16,30,37,27,24,33,44,23,55,46,34],
'N':[54,34,51,49,31,27,89,26,23,36,35,16,33,45,41,35,28,32,22,29,35,41,30,25,19,65,23,31,39,17,54,42,56,29,34,13],
'D':[46,37,29,49,30,25,26,20,29,22,32,31,19,29,23,22,20,22,21,20,23,29,26,22,19,19,26,69,28,20,30,52,29,12]}
for b in counts: print(b,sum(counts[b]))
cov={}
for f in sorted(glob.glob(sys.argv[1]+'/0[1-5]-*.md')):
  for line in open(f):
    m=re.match(r'\| ([GELND])-(\d\d)-\d\d \| ([^|]+)\|',line)
    if not m: continue
    b,ch,v=m.group(1),int(m.group(2)),m.group(3).strip()
    v=re.sub(r'\[.*?\]','',v).strip()
    if ':' in v:
      c,v=v.split(':',1); ch=int(c)
    v=re.sub(r'[abc]','',v)
    parts=v.split('–')
    a=int(parts[0]); z=int(parts[-1])
    s=cov.setdefault((b,ch),set())
    s.update(range(a,z+1))
bad=0
for b,lst in counts.items():
  for i,n in enumerate(lst,1):
    s=cov.get((b,i),set())
    miss=sorted(set(range(1,n+1))-s); extra=sorted(s-set(range(1,n+1)))
    if miss or extra: bad+=1; print(b,i,'missing',miss,'extra',extra)
print('chapters with problems:',bad)
