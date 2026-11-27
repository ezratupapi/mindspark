"""Finalize an episode screenplay.

usage: python3 -I tools/finalize.py <torah-series dir> <EPISODE CODE> <screenplay.md>

1. Verifies that the screenplay (above the tracker) cites every verse of the episode's range,
   using citations like (3:1), (3:1-5) or (31:54).
2. Appends the END-OF-EPISODE COVERAGE TRACKER (passages, items, remaining, next passage).
3. Marks the episode's coverage items COMPLETED (C) in the Phase 1 coverage map.
4. Updates the tracker counts in the coverage-map index and in README.md.
"""
import json, os, re, sys
root, code, path = sys.argv[1], sys.argv[2], sys.argv[3]
eps = json.load(open(os.path.join(root, 'phase3-seasons-and-episodes', 'episodes.json')))
idx = [e['code'] for e in eps].index(code)
ep = eps[idx]; nxt = eps[idx + 1] if idx + 1 < len(eps) else None
counts = {
'G':[31,25,24,26,32,22,24,22,29,32,32,20,18,24,21,16,27,33,38,18,34,24,20,67,34,35,46,22,35,43,54,33,20,31,29,43,36,30,23,23,57,38,34,34,28,34,31,22,33,26],
'E':[22,25,22,31,23,30,29,28,35,29,10,51,22,31,27,36,16,27,25,23,37,30,33,18,40,37,21,43,46,38,18,35,23,35,35,38,29,31,43,38],
'L':[17,16,17,35,26,23,38,36,24,20,47,8,59,57,33,34,16,30,37,27,24,33,44,23,55,46,34],
'N':[54,34,51,49,31,27,89,26,23,36,35,16,33,45,41,35,28,32,22,29,35,41,30,25,19,65,23,31,39,17,54,42,56,29,34,13],
'D':[46,37,29,49,30,25,26,20,29,22,32,31,19,29,23,22,20,22,21,20,23,29,26,22,19,19,26,69,28,20,30,52,29,12]}
BOOK = {'G':'Genesis','E':'Exodus','L':'Leviticus','N':'Numbers','D':'Deuteronomy'}
FILES = {'G':'01-GENESIS.md','E':'02-EXODUS.md','L':'03-LEVITICUS.md','N':'04-NUMBERS.md','D':'05-DEUTERONOMY.md'}
b = ep['book']
def cv(s): c, v = s.split(':'); return int(c), int(v)
st, en = cv(ep['start']), cv(ep['end'])
need = set(); c, v = st
while True:
    need.add((c, v))
    if (c, v) == en: break
    c, v = (c, v + 1) if v < counts[b][c - 1] else (c + 1, 1)
text = open(path).read()
if '# END-OF-EPISODE COVERAGE TRACKER' in text:
    sys.exit('tracker already present')
got = set()
for m in re.finditer(r'\((\d+):(\d+)(?:[–-](\d+))?\)', text):
    cc, a, z = int(m.group(1)), int(m.group(2)), int(m.group(3) or m.group(2))
    got.update((cc, x) for x in range(a, z + 1))
missing = sorted(need - got)
if missing:
    sys.exit(f'MISSING VERSE CITATIONS: {missing}')
# coverage rows
mp = os.path.join(root, 'phase1-coverage-map', FILES[b]); rows = {}
for line in open(mp):
    m = re.match(r'\| ([GELND]-\d\d-\d\d) \| ([^|]+)\| (.+?) \| ([A-Z, ]+) \| (S\dE\d\d) \| (NS|IP|C) \|\s*$', line)
    if m: rows[m.group(1)] = (m.group(2).strip(), m.group(3).strip())
def short(s, n=150):
    s = re.sub(r'\*\*|\*', '', s)
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + '…'
# mark C
out = []
for line in open(mp):
    m = re.match(r'(\| ([GELND]-\d\d-\d\d) \|.*\| )(S\dE\d\d)( \| )(NS|IP)( \|\s*)$', line)
    if m and m.group(2) in ep['items'] and m.group(3) == code:
        line = f"{m.group(1)}{m.group(3)}{m.group(4)}C{m.group(6)}"
    out.append(line)
open(mp, 'w').write(''.join(out))
# recount
tot = {}
for k, f in FILES.items():
    s = open(os.path.join(root, 'phase1-coverage-map', f)).read()
    tot[k] = (len(re.findall(r'\| S\dE\d\d \| NS \|', s)), len(re.findall(r'\| S\dE\d\d \| IP \|', s)), len(re.findall(r'\| S\dE\d\d \| C \|', s)))
ns = sum(t[0] for t in tot.values()); ip = sum(t[1] for t in tot.values()); cc = sum(t[2] for t in tot.values()); all_ = ns + ip + cc
bookrem = tot[b][0] + tot[b][1]
# tracker
nm = BOOK[b]
L = ['', '---', '---', '', f'# END-OF-EPISODE COVERAGE TRACKER: {code}', '',
     '### 1. Torah passages covered',
     f"**{nm} {ep['start']} – {ep['end']}** ({len(need)} verses). An automated check confirmed that every verse in this range is quoted or cited in the screenplay.", '',
     '### 2. Details successfully adapted',
     '| Item | Verses | Content | Status |', '|---|---|---|---|']
for i in ep['items']:
    vv, ct = rows.get(i, ('?', '?'))
    L.append(f'| {i} | {vv} | {short(ct)} | **COMPLETED** |')
L += ['', f"**{len(ep['items'])} of {len(ep['items'])} items COMPLETED.** None skipped.", '',
      '### 3. Characters introduced; 4. Events completed; 5. Dramatized material',
      'See **Episode Notes** above.', '',
      '### 6. Remaining passages',
      f"* **{nm}:** {bookrem} items remaining in this book.",
      f"* **Torah overall:** {ns + ip} of {all_} items remaining ({cc} completed).", '',
      '### 7. Exact next passage']
if nxt:
    first = nxt['items'][0]
    nb = nxt['book']; nmp = os.path.join(root, 'phase1-coverage-map', FILES[nb])
    firstc = ''
    for line in open(nmp):
        if line.startswith(f'| {first} |'): firstc = short(line.split('|')[3].strip(), 200)
    L.append(f"**{nxt['code']} \"{nxt['title']}\": {BOOK[nb]} {nxt['start']} – {nxt['end']}**, coverage items **{nxt['items'][0]} → {nxt['items'][-1]}** ({len(nxt['items'])} items), beginning with {nxt['start']}: {firstc}")
else:
    L.append('**None. THE TORAH IS COMPLETE.** *Chazak, chazak, ve-nitchazek.*')
open(path, 'a').write('\n'.join(L) + '\n')
# index + README
ip_ = os.path.join(root, 'phase1-coverage-map', '00-INDEX-AND-LEGEND.md'); s = open(ip_).read()
ITEMS = {'G':739,'E':1003,'L':804,'N':1123,'D':957}
for k in FILES:
    s = re.sub(rf'\| {BOOK[k]} \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \|', f'| {BOOK[k]} | {ITEMS[k]:,} | {tot[k][0]:,} | {tot[k][1]:,} | {tot[k][2]:,} |', s)
s = re.sub(r'\| \*\*Total\*\* \| \*\*4,626\*\* \| \*\*[\d,]+\*\* \| \*\*[\d,]+\*\* \| \*\*[\d,]+\*\* \|', f'| **Total** | **4,626** | **{ns:,}** | **{ip:,}** | **{cc:,}** |', s)
s = re.sub(r'\*\*Production position:\*\*.*', f"**Production position:** Phases 1–3 are COMPLETE. Screenplays have been written through **{code}**. Next: {nxt['code'] + ' (' + BOOK[nxt['book']] + ' ' + nxt['start'] + ')' if nxt else 'none: the series is complete'}.", s)
open(ip_, 'w').write(s)
rp = os.path.join(root, 'README.md'); r = open(rp).read()
r = re.sub(r'Coverage tracker:.*', f'Coverage tracker: {ns:,} NOT STARTED · {ip:,} IN PROGRESS · **{cc:,} COMPLETED** (screenplays through {code}).', r)
r = re.sub(r'\| 5\. Screenplays: rest of Genesis \|[^\n]*', f"| 5. Screenplays: rest of Genesis | {'COMPLETE' if tot['G'][0] + tot['G'][1] == 0 else 'IN PROGRESS'} | `screenplays/season-1-genesis/` |", r)
rest = sum(tot[k][0] + tot[k][1] for k in 'ELND')
r = re.sub(r'\| 6\. Screenplays: Exodus → Deuteronomy \|[^\n]*', f"| 6. Screenplays: Exodus → Deuteronomy | {'COMPLETE' if rest == 0 else ('IN PROGRESS' if b != 'G' else 'Not started')} | `screenplays/` |", r)
open(rp, 'w').write(r)
print(f'{code} OK: {len(need)} verses, {len(ep["items"])} items marked C. Total C={cc}, remaining={ns + ip}')
