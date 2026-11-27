import re, sys, glob, os, collections
ROOT = sys.argv[1]
EPF = sys.argv[2]
MAP = os.path.join(ROOT, 'phase1-coverage-map')
OUT = os.path.join(ROOT, 'phase3-seasons-and-episodes')
counts = {
'G':[31,25,24,26,32,22,24,22,29,32,32,20,18,24,21,16,27,33,38,18,34,24,20,67,34,35,46,22,35,43,54,33,20,31,29,43,36,30,23,23,57,38,34,34,28,34,31,22,33,26],
'E':[22,25,22,31,23,30,29,28,35,29,10,51,22,31,27,36,16,27,25,23,37,30,33,18,40,37,21,43,46,38,18,35,23,35,35,38,29,31,43,38],
'L':[17,16,17,35,26,23,38,36,24,20,47,8,59,57,33,34,16,30,37,27,24,33,44,23,55,46,34],
'N':[54,34,51,49,31,27,89,26,23,36,35,16,33,45,41,35,28,32,22,29,35,41,30,25,19,65,23,31,39,17,54,42,56,29,34,13],
'D':[46,37,29,49,30,25,26,20,29,22,32,31,19,29,23,22,20,22,21,20,23,29,26,22,19,19,26,69,28,20,30,52,29,12]}
BOOKNAME = {'G':'Genesis','E':'Exodus','L':'Leviticus','N':'Numbers','D':'Deuteronomy'}
FILES = {'G':'01-GENESIS.md','E':'02-EXODUS.md','L':'03-LEVITICUS.md','N':'04-NUMBERS.md','D':'05-DEUTERONOMY.md'}
PARASHOT = {
'G':[('Bereishit','1:1'),('Noach','6:9'),('Lech Lecha','12:1'),('Vayera','18:1'),('Chayei Sarah','23:1'),('Toledot','25:19'),('Vayetze','28:10'),('Vayishlach','32:4'),('Vayeshev','37:1'),('Miketz','41:1'),('Vayigash','44:18'),('Vayechi','47:28')],
'E':[('Shemot','1:1'),("Va'era",'6:2'),('Bo','10:1'),('Beshalach','13:17'),('Yitro','18:1'),('Mishpatim','21:1'),('Terumah','25:1'),('Tetzaveh','27:20'),('Ki Tisa','30:11'),('Vayakhel','35:1'),('Pekudei','38:21')],
'L':[('Vayikra','1:1'),('Tzav','6:1'),('Shemini','9:1'),('Tazria','12:1'),('Metzora','14:1'),('Acharei Mot','16:1'),('Kedoshim','19:1'),('Emor','21:1'),('Behar','25:1'),('Bechukotai','26:3')],
'N':[('Bamidbar','1:1'),('Naso','4:21'),("Beha'alotecha",'8:1'),('Shelach','13:1'),('Korach','16:1'),('Chukat','19:1'),('Balak','22:2'),('Pinchas','25:10'),('Matot','30:2'),('Masei','33:1')],
'D':[('Devarim','1:1'),("Va'etchanan",'3:23'),('Eikev','7:12'),("Re'eh",'11:26'),('Shoftim','16:18'),('Ki Teitzei','21:10'),('Ki Tavo','26:1'),('Nitzavim','29:9'),('Vayelech','31:1'),("Ha'azinu",'32:1'),('Vezot Haberachah','33:1')]}
def cv(s):
    c, v = s.split(':'); return (int(c), int(v))
def nxt(b, t):
    c, v = t
    return (c, v+1) if v < counts[b][c-1] else (c+1, 1)
# items
items = []  # (book, id, (c,v))
for b, f in FILES.items():
    for line in open(os.path.join(MAP, f)):
        m = re.match(r'\| ([GELND])-(\d\d)-\d\d \| ([^|]+)\|', line)
        if not m: continue
        iid = line.split('|')[1].strip()
        ch = int(m.group(2)); v = re.sub(r'\[.*?\]', '', m.group(3)).strip()
        if ':' in v:
            c, v = v.split(':', 1); ch = int(c)
        v = re.sub(r'[abc]', '', v); a = int(v.split('–')[0])
        items.append((b, iid, (ch, a)))
# episodes
eps = []
for line in open(EPF):
    if line.startswith('#') or not line.strip(): continue
    s, e, b, st, en, title, rt, syn = line.rstrip('\n').split('|', 7)
    eps.append(dict(s=int(s), e=int(e), b=b, st=cv(st), en=cv(en), title=title, rt=int(rt), syn=syn, items=[]))
# contiguity
errs = []
for b in counts:
    be = [x for x in eps if x['b'] == b]
    if be[0]['st'] != (1, 1): errs.append(f'{b} does not start at 1:1')
    for p, q in zip(be, be[1:]):
        if q['st'] != nxt(b, p['en']): errs.append(f"gap/overlap {b} {p['en']} -> {q['st']}")
    last = be[-1]['en']
    if last != (len(counts[b]), counts[b][-1]): errs.append(f'{b} ends at {last}')
# assign
code = {}
for b, iid, t in items:
    hit = [x for x in eps if x['b'] == b and x['st'] <= t <= x['en']]
    if len(hit) != 1: errs.append(f'{iid} matched {len(hit)}'); continue
    hit[0]['items'].append(iid); code[iid] = f"S{hit[0]['s']}E{hit[0]['e']:02d}"
for x in eps:
    if not x['items']: errs.append(f"empty {x['s']} {x['e']}")
    # episode must start at an item start
    starts = [t for b, i, t in items if b == x['b']]
    if x['st'] not in starts: errs.append(f"S{x['s']}E{x['e']} start {x['st']} is mid-item")
if errs:
    print('\n'.join(errs)); sys.exit(1)
print('items', len(items), 'assigned', len(code), 'episodes', len(eps))
# update coverage map Ep column
for b, f in FILES.items():
    p = os.path.join(MAP, f); out = []
    for line in open(p):
        m = re.match(r'(\| ([GELND]-\d\d-\d\d) \|.*\| )TBD( \| NS \|)\s*$', line)
        if m and m.group(2) in code:
            line = f"{m.group(1)}{code[m.group(2)]}{m.group(3)}\n"
        out.append(line)
    open(p, 'w').write(''.join(out))
# parashah lookup
def parashot_for(x):
    b = x['b']; ps = [(n, cv(s)) for n, s in PARASHOT[b]]
    res = []
    for i, (n, s) in enumerate(ps):
        e = ps[i+1][1] if i+1 < len(ps) else (999, 999)
        if s <= x['en'] and x['st'] < e: res.append(n)
    return ' / '.join(res)
def fmt(t): return f'{t[0]}:{t[1]}'
def ranges(ids):
    return ', '.join(ids) if len(ids) <= 3 else f"{ids[0]} → {ids[-1]} ({len(ids)} items)"
SEASON = {1:('G','SEASON 1: GENESIS (BEREISHIT)','In the Beginning'),2:('E','SEASON 2: EXODUS (SHEMOT)','Let My People Go'),3:('L','SEASON 3: LEVITICUS (VAYIKRA)','You Shall Be Holy'),4:('N','SEASON 4: NUMBERS (BAMIDBAR)','In the Wilderness'),5:('D','SEASON 5: DEUTERONOMY (DEVARIM)','Choose Life')}
summary = []
for s, (b, name, sub) in SEASON.items():
    se = [x for x in eps if x['s'] == s]
    tot = sum(x['rt'] for x in se); nit = sum(len(x['items']) for x in se)
    summary.append((s, name, sub, len(se), nit, tot))
    L = [f'# PHASE 3 · {name}', f'### Season subtitle: *"{sub}"*', '',
         f'**{len(se)} episodes · {nit} coverage items · total runtime about {tot//60} h {tot%60:02d} min ({tot} min)** · {BOOKNAME[b]} 1:1 to {fmt(se[-1]["en"])}, with no gaps', '',
         '## Episode list', '',
         '| Ep | Title | Verses (Hebrew numbering) | Parashah | Items | Runtime |', '|---|---|---|---|---|---|']
    for x in se:
        L.append(f"| S{s}E{x['e']:02d} | **{x['title']}** | {BOOKNAME[b]} {fmt(x['st'])} – {fmt(x['en'])} | {parashot_for(x)} | {len(x['items'])} | {x['rt']} min |")
    L += ['', '## Episode synopses and coverage assignments', '',
          '> Each episode below lists the exact coverage-map items it must put on screen. An item moves to **COMPLETED** only when the finished screenplay for that episode contains it.', '']
    for x in se:
        L += [f"### S{s}E{x['e']:02d}: {x['title']}",
              f"**{BOOKNAME[b]} {fmt(x['st'])} – {fmt(x['en'])}** · Parashah: {parashot_for(x)} · Runtime: {x['rt']} min · Items: {len(x['items'])}", '',
              x['syn'], '',
              f"**Coverage items:** {ranges(x['items'])}", '',
              '<details><summary>Full item list</summary>', '', ' · '.join(x['items']), '', '</details>', '']
    open(os.path.join(OUT, f"S{s}-{BOOKNAME[b].upper()}.md"), 'w').write('\n'.join(L))
import json
json.dump([dict(code=f"S{x['s']}E{x['e']:02d}", book=x['b'], start=fmt(x['st']), end=fmt(x['en']), title=x['title'], runtime=x['rt'], items=x['items']) for x in eps], open(os.path.join(OUT, 'episodes.json'), 'w'), indent=1)
gt = sum(r[5] for r in summary)
print('runtime total', gt, 'min =', gt/60, 'h')
for r in summary: print(r)
