#!/usr/bin/env python3
"""Emit the report as a cover + an ordered list of atomic content blocks (content.html).
A separate Chromium paginator (paginate.cjs) measures and packs the blocks into exact pages."""
import json, html, pathlib, re

SCRATCH = pathlib.Path('/home/user/test/scratch')
DATA = json.load(open('/tmp/claude-0/-home-user-test/1595151f-c270-5ea0-9a9a-9ad58b6481ea/tasks/wa2qz9198.output'))['result']

def frag(name): return (SCRATCH / f'frag-{name}.html').read_text()
def esc(s): return html.escape(str(s), quote=False)
def split_frag(name):
    txt = frag(name)
    return [m.group(0) for m in re.finditer(r'<(p|h3|h4|ol|ul)(?:\s[^>]*)?>.*?</\1>', txt, re.DOTALL)]

TRAJ_ORDER = ['Managed Multipolarity', 'Techno-Economic Concentration', 'Cascading Crisis']
THEME = {
    'Managed Multipolarity':        {'cls':'t1','prob':42,'color':'#1f6f8b'},
    'Techno-Economic Concentration':{'cls':'t2','prob':25,'color':'#7a4fa3'},
    'Cascading Crisis':             {'cls':'t3','prob':28,'color':'#b1442e'},
}
trajs = {t['archetype']: t for t in DATA['trajectories']}
MILESTONES = {
 'Managed Multipolarity': [(2026,'Rolling truces hold'),(2028,'Election whipsaws every deal'),
     (2030,'Freezes harden, hedging universal'),(2032,'Gold-tinged, multi-rail order'),(2035,'Hedged multipolarity endures')],
 'Techno-Economic Concentration': [(2026,'Capex race; power is the ceiling'),(2028,'Labs become energy utilities'),
     (2030,'SMR/gas timelines sort the blocs'),(2032,'AI-designed drugs validate capex'),(2035,'Compute-feudal, unequal world')],
 'Cascading Crisis': [(2026,'A chokepoint miscalculation'),(2028,'Cascade to synchronized recession'),
     (2030,'Blocs harden; hostile axis consolidates'),(2032,'Two payment & tech systems'),(2035,'Colder, autarkic, armed decade')],
}

# ---------------- hero SVG (unchanged geometry) ----------------
def hero_svg():
    W,H=1060,690; x0,x1=250,1010; y_axis=88
    lane_y={'Managed Multipolarity':210,'Techno-Economic Concentration':385,'Cascading Crisis':560}; lane_h=150
    yr0,yr1=2026,2035
    def px(yr): return x0+(yr-yr0)/(yr1-yr0)*(x1-x0)
    s=[f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="Helvetica Neue,Arial,sans-serif">',
       f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
       f'<text x="40" y="42" font-size="21" font-weight="700" fill="#0f2947">Three Trajectories for the World, 2026&#8211;2035</text>',
       f'<text x="40" y="64" font-size="12.5" fill="#697586">Diverging from a shared 2026 baseline &#183; probabilities are the council&#8217;s disciplined subjective estimates</text>']
    for yr in range(yr0,yr1+1):
        x=px(yr)
        s.append(f'<line x1="{x:.1f}" y1="{y_axis}" x2="{x:.1f}" y2="{H-30}" stroke="#eef2f7" stroke-width="1"/>')
        s.append(f'<text x="{x:.1f}" y="{y_axis-8}" font-size="12" font-weight="700" fill="#3a4250" text-anchor="middle">{yr}</text>')
    s.append(f'<line x1="{x0-8}" y1="{y_axis}" x2="{x0-8}" y2="{H-30}" stroke="#0f2947" stroke-width="2"/>')
    s.append(f'<text x="{x0-32}" y="{H/2:.0f}" font-size="11.5" font-weight="700" fill="#0f2947" letter-spacing="2" text-anchor="middle" transform="rotate(-90 {x0-32} {H/2:.0f})">2026 BASELINE</text>')
    knot_x,knot_y=x0-8,H/2
    s.append(f'<circle cx="{knot_x}" cy="{knot_y:.0f}" r="7" fill="#0f2947"/>')
    for a in TRAJ_ORDER:
        th=THEME[a]; ly=lane_y[a]
        s.append(f'<path d="M {knot_x} {knot_y:.0f} C {x0-60} {ly}, {x0-40} {ly}, {x0} {ly}" fill="none" stroke="{th["color"]}" stroke-width="2.4" opacity="0.55"/>')
    for a in TRAJ_ORDER:
        th=THEME[a]; ly=lane_y[a]; t=trajs[a]
        s.append(f'<rect x="{x0}" y="{ly-lane_h/2:.0f}" width="{x1-x0}" height="{lane_h}" fill="{th["color"]}" opacity="0.05"/>')
        s.append(f'<rect x="40" y="{ly-lane_h/2:.0f}" width="{x0-60}" height="{lane_h}" rx="6" fill="{th["color"]}"/>')
        s.append(f'<text x="56" y="{ly-40:.0f}" font-size="10.5" font-weight="700" fill="#ffffff" opacity="0.82" letter-spacing="1.5">{esc(a.upper())}</text>')
        title=t['title'].split(':')[1].strip() if ':' in t['title'] else t['title']
        words=title.split(); lines=['']
        for w in words:
            if len(lines[-1]+' '+w)>22: lines.append(w)
            else: lines[-1]=(lines[-1]+' '+w).strip()
        for i,ln in enumerate(lines[:2]):
            s.append(f'<text x="56" y="{ly-16+i*19:.0f}" font-size="14.5" font-weight="700" fill="#ffffff">{esc(ln)}</text>')
        s.append(f'<text x="56" y="{ly+40:.0f}" font-size="34" font-weight="800" fill="#ffffff">{th["prob"]}%</text>')
        s.append(f'<text x="132" y="{ly+40:.0f}" font-size="9.5" fill="#ffffff" opacity="0.85">likelihood</text>')
        s.append(f'<line x1="{px(2026):.1f}" y1="{ly}" x2="{px(2035):.1f}" y2="{ly}" stroke="{th["color"]}" stroke-width="3"/>')
        for i,(yr,lbl) in enumerate(MILESTONES[a]):
            x=px(yr); up=(i%2==0)
            s.append(f'<circle cx="{x:.1f}" cy="{ly}" r="6.5" fill="#ffffff" stroke="{th["color"]}" stroke-width="3"/>')
            ty=ly-16 if up else ly+26; anchor='middle'; tx=x
            if x<x0+80: anchor='start'; tx=x-6
            if x>x1-80: anchor='end'; tx=x+6
            s.append(f'<text x="{tx:.1f}" y="{ty:.0f}" font-size="10.6" font-weight="600" fill="#3a4250" text-anchor="{anchor}">{esc(lbl)}</text>')
            s.append(f'<text x="{tx:.1f}" y="{(ty-14) if up else (ty+13):.0f}" font-size="9" font-weight="700" fill="{th["color"]}" text-anchor="{anchor}">{yr}</text>')
    s.append('</svg>')
    return ''.join(s)

# ---------------- block assembly ----------------
BLOCKS=[]
def B(html_, hdr, brk=False):
    attr=' data-brk="page"' if brk else ''
    BLOCKS.append(f'<div class="blk" data-hdr="{esc(hdr)}"{attr}>{html_}</div>')

def sec_head(num,title,hdr,cls=''):
    B(f'<div class="section-num {cls}">Section {num}</div><h2>{title}</h2>', hdr, brk=True)

# ===== Executive summary / contents
toc_items=[('01','Introduction &amp; The Long Arc of History'),('02','The 2026 Baseline: The Board as It Stands'),
  ('03','Methodology: The Foresight Council'),('04','The Three Trajectories at a Glance'),
  ('05','Trajectory I &#8212; The Transactional Muddle'),('06','Trajectory II &#8212; The Grinding Acceleration'),
  ('07','Trajectory III &#8212; The Fracture Cascade'),('08','Comparative Analysis &amp; Indicators to Watch'),('09','Conclusion')]
toc_html='<ul class="toc">'+''.join(f'<li><span class="n">{n}</span><span class="t">{t}</span><span class="d"></span></li>' for n,t in toc_items)+'</ul>'
prob_cards='<div class="prob-row">'+''.join(
  f'<div class="prob-card {THEME[a]["cls"]}"><div class="pc-arch">{esc(a)}</div>'
  f'<div class="pc-title">{esc(trajs[a]["title"].split(":")[0])}</div>'
  f'<div class="pc-prob">{THEME[a]["prob"]}%</div><div class="pc-lbl">Estimated likelihood</div></div>'
  for a in TRAJ_ORDER)+'</div>'
B('<div class="section-num">Executive Summary</div><h2>Contents &amp; Findings</h2>', 'Summary', brk=True)
B(toc_html,'Summary')
B('<div class="divider"></div><h3 style="margin-top:0">The three trajectories</h3>'
  '<p>A council of analysts generated eight candidate futures and, through an adversarial judging process, '
  'distilled them to three that are simultaneously the most probable, the most different from one another, and '
  'collectively the most complete. They are mutually exclusive on their defining axis &#8212; <strong>no-rupture, '
  'diplomacy-led</strong> versus <strong>no-rupture, physical-constraint-led</strong> versus <strong>rupture and '
  'bloc-hardening</strong> &#8212; and together cover roughly 95% of the realistic probability space. The residual '
  '~5% is deliberately left to the tails the council could not responsibly price: an AI hard-takeoff, or a genuine '
  'liberal renewal.</p>','Summary')
B(prob_cards,'Summary')
B('<p class="small">Probabilities are the lead synthesizer&#8217;s disciplined subjective estimates, reconciled '
  'across a three-judge panel; they convey relative likelihood, not precise odds. The real decade will braid '
  'strands of all three.</p>','Summary')

# ===== Section 01 history
sec_head('01','Introduction &amp; The Long Arc of History','Introduction')
for b in split_frag('history'): B(b,'Introduction')
# ===== Section 02 baseline
sec_head('02','The 2026 Baseline','The 2026 Baseline')
for b in split_frag('baseline'): B(b,'The 2026 Baseline')
# ===== Section 03 methodology
sec_head('03','Methodology: The Foresight Council','Methodology')
for b in split_frag('methodology'): B(b,'Methodology')
# ===== Section 04 at a glance
sec_head('04','The Three Trajectories at a Glance','At a Glance')
B('<p class="lead">The eight candidate futures collapsed into two dense families plus one genuinely distinct causal '
  'engine &#8212; a structure all three judges independently identified. The council seated the three that maximize '
  'the information between scenarios while tracking where the real probability mass sits.</p>','At a Glance')
B(f'<div class="figure">{hero_svg()}<div class="fig-cap">Figure 1 &#8212; The three trajectories diverge from a '
  'shared 2026 baseline. Node labels mark each path&#8217;s defining inflection by period.</div></div>','At a Glance')
B(f'<h3>Why these three</h3><p>{esc(DATA["selectionReasoning"])}</p>','At a Glance')

# ===== Trajectory deep-dives
ROMAN={0:'I',1:'II',2:'III'}
for idx,a in enumerate(TRAJ_ORDER):
    t=trajs[a]; th=THEME[a]; cls=th['cls']; hdr=f'Trajectory {ROMAN[idx]}'
    B(f'<div class="traj-banner {cls}"><div class="tb-eyebrow">Trajectory {ROMAN[idx]} &#183; {esc(a)}</div>'
      f'<h2>{esc(t["title"])}</h2><div class="tb-thesis">{esc(t["oneLineThesis"])}</div>'
      f'<div class="tb-prob"><b>{th["prob"]}%</b><span>Likelihood</span></div></div>', hdr, brk=True)
    B('<h3 style="margin-top:2mm">Driving forces</h3><ul class="clean">'+''.join(f'<li>{esc(x)}</li>' for x in t['drivingForces'])+'</ul>', hdr)
    for pi,p in enumerate(t['timeline']):
        devs=''.join(f'<li>{esc(d)}</li>' for d in p['developments'])
        lead_h='<h3>How the decade unfolds</h3>' if pi==0 else ''
        B(f'{lead_h}<div class="tl"><div class="tl-item {cls}"><div class="tl-per">{esc(p["period"])}</div>'
          f'<div class="tl-head">{esc(p["headline"])}</div><ul>{devs}</ul></div></div>', hdr)
    leaders=t["keyLeaders"]; CH=3
    for ci in range(0,len(leaders),CH):
        rows=''.join(f'<tr><td><span class="who">{esc(l["name"])}</span><br><span class="small">{esc(l["country"])}</span></td>'
                     f'<td>{esc(l["role"])}</td><td>{esc(l["influence"])}</td></tr>' for l in leaders[ci:ci+CH])
        head=('<h3>Influential leaders &amp; actors</h3>' if ci==0
              else '<h4 style="color:var(--muted);text-transform:none;font-family:var(--serif);font-style:italic">Leaders &amp; actors, continued</h4>')
        B(f'{head}<table class="tbl"><tr><th style="width:22%">Actor</th>'
          f'<th style="width:30%">Role</th><th>Influence on this trajectory</th></tr>{rows}</table>', hdr)
    ind=''.join(f'<li>{esc(x)}</li>' for x in t['indicatorsToWatch'])
    rsk=''.join(f'<li>{esc(x)}</li>' for x in t['risksAndWildcards'])
    B(f'<div class="mini"><h4 class="{cls}c">Indicators to watch</h4><ul class="cols2">{ind}</ul></div>', hdr)
    B(f'<div class="mini"><h4 class="{cls}c">Risks &amp; wildcards</h4><ul class="cols2">{rsk}</ul></div>', hdr)
    B(f'<div class="endstate {cls}"><strong>End-state, mid-2030s.</strong> {esc(t["endStateSnapshot"])}</div>', hdr)

# ===== Section 08 comparative
sec_head('08','Comparative Analysis &amp; Indicators to Watch','Comparative Analysis')
B('<p class="lead">The three trajectories are not a menu from which one option will be chosen. They are the axes of a '
  'space the real world will move through &#8212; and the same early signals will tell an observer which way the '
  'balance is tipping.</p>','Comparative Analysis')
DIMENSIONS=[('Core mechanism',['Diplomacy &amp; rolling truces','Physical economy: power &amp; compute','A chokepoint shock cascades']),
  ('US&#8211;China',['Managed rivalry, periodic truces','Techno-economic split by energy','Hard decoupling into rival systems']),
  ('Ukraine',['Frozen, militarized armistice','Frozen, funded from the margins','Renewed pressure amid axis']),
  ('Global economy',['~3% grind, recurrent scares','Wealthier but far more unequal','Synchronized recession']),
  ('Dollar / money',['Slow erosion, gold-tinged, multi-rail','Erosion + compute-collateral finance','Splits into two payment systems']),
  ('AI &amp; energy',['Advances beneath the politics','THE story: labs become utilities','Capex deflation as a trigger']),
  ('Order by 2035',['Hedged multipolarity endures','Compute-feudal concentration','Colder, autarkic, armed blocs'])]
comp_rows=''.join('<tr><td class="who">'+d+'</td>'+''.join(f'<td>{v}</td>' for v in vals)+'</tr>' for d,vals in DIMENSIONS)
B(f'<h3 style="margin-top:2mm">The futures side by side</h3><table class="tbl"><tr><th style="width:16%">Dimension</th>'
  f'<th class="t1c">I &#183; Muddle (42%)</th><th class="t2c">II &#183; Compute (25%)</th>'
  f'<th class="t3c">III &#183; Fracture (28%)</th></tr>{comp_rows}</table>','Comparative Analysis')
B('<h3>The decisive forks</h3><p>Three questions separate these worlds more than any others. <strong>First, the '
  'chokepoints:</strong> does any single pressure point &#8212; a Taiwan quarantine severing advanced chips, a '
  'sustained Hormuz closure, a hardened rare-earth ban, or an AI-capex deflation striking a fragile Treasury market '
  '&#8212; actually detonate? If none does, the world stays in the non-rupture region (Trajectories I and II, a '
  'combined ~67%). If one does, it tips toward the Fracture Cascade. <strong>Second, the binding constraint:</strong> '
  'within the non-rupture region, does politics or physics lead? If diplomacy and hedging set the tempo, the Muddle '
  'dominates; if electricity and compute do, the Compute-Feudal path takes over. <strong>Third, the American '
  'question:</strong> the 2028 US election is the single largest hinge in all three &#8212; the durability of every '
  'truce, guarantee, and tariff regime is priced against it.</p>','Comparative Analysis')
cross=[]
for a in TRAJ_ORDER:
    for x in trajs[a]['indicatorsToWatch'][:3]: cross.append((THEME[a]['cls'],x))
B('<h3>A shared early-warning dashboard</h3><div class="grid2">'+''.join(
   f'<div class="mini"><h4 class="{c}c">Signal</h4><ul><li>{esc(x)}</li></ul></div>' for c,x in cross[:6])+'</div>','Comparative Analysis')

# ===== Section 09 conclusion
sec_head('09','Conclusion','Conclusion')
B('<p><span class="drop">T</span>he decade opening in 2026 will not be decided by a single event, and it will not '
  'look exactly like any of the three trajectories in this report. That is not a weakness of the method; it is the '
  'point. Foresight&#8217;s value is not in naming the winner but in furnishing the mind with a small set of vivid, '
  'causally-honest futures against which real events can be read as they arrive.</p>','Conclusion')
B('<p>If the council&#8217;s assessment has a center of gravity, it is this: <strong>the most likely decade is one of '
  'grind rather than bang.</strong> The single most probable path &#8212; the Transactional Muddle, at 42% &#8212; '
  'requires no catastrophe and no hero. It is simply the extrapolation of 2026&#8217;s conditions: rolling truces '
  'standing in for settlements, universal hedging standing in for alignment, and costs that accumulate quietly as '
  'eroded trust, unresolved conflict, and a decaying information commons rather than any legible crisis that would '
  'force a correction. Add the Compute-Feudal path &#8212; the same non-rupture world, but with electricity and '
  'silicon rather than diplomacy in the driver&#8217;s seat &#8212; and roughly two-thirds of the probability mass '
  'sits in futures where nothing breaks and much slowly bends.</p>','Conclusion')
B('<p>But the remaining share is not negligible, and it is where the sharpest pain lives. The Fracture Cascade at 28% '
  'is the reminder that a system stripped of its multilateral shock-absorbers can convert a single miscalculation '
  '&#8212; over a strait, a fab, a mineral, or a bond auction &#8212; into a colder, more autarkic, more heavily '
  'armed decade. It does not require malice, only the conjunction of a thin-trust environment and one trigger that '
  'fires.</p>','Conclusion')
B('<p>The practical counsel that follows is the same for a state, a firm, or a citizen: <strong>build for the muddle, '
  'watch for the fracture, and invest for the acceleration.</strong> Assume grind as the base case and make '
  'institutions robust to it; treat the chokepoints as the indicators that matter most and hedge against their '
  'rupture; and recognize that beneath every one of these futures the physical economy of energy and compute is '
  'being rebuilt in a way that will outlast whichever geopolitical story ends up on top.</p>','Conclusion')
B('<div class="endstate"><strong>A closing note on humility.</strong> These are scenarios, not prophecies. The '
  'council deliberately left ~5% of the probability space unassigned &#8212; the quadrants of genuine renewal and of '
  'technological discontinuity too fast for politics to absorb &#8212; because the honest forecaster marks the edge '
  'of the map rather than pretending it does not exist. The future will be stranger than all three of these stories. '
  'Their purpose is only to make it a little less surprising.</div>','Conclusion')
B('<div class="divider"></div><p class="small center">Produced by an adversarial multi-agent foresight council '
  '&#183; Six analyst lenses, eight candidate scenarios, three judges, three lead authors &#183; July 2026.<br>'
  'Scenarios are analytical constructs for strategic discussion and do not constitute prediction or advice.</p>','Conclusion')

# ---------------- cover ----------------
cover=f'''<div class="page cover" data-cover="1"><div class="cover-inner">
  <div class="kicker">A Strategic Foresight Report</div>
  <h1>Trajectories of a <span class="em">Fracturing</span> World</h1>
  <div class="subtitle">Three plausible futures for the international order, 2026&#8211;2035 &#8212; derived by an adversarial council of analysts from the events of a transactional age.</div>
  <div class="rule"></div>
  <div class="cover abstract">This report does not predict the future. It maps the three most probable ways the tensions of 2026 &#8212; a tactical US&#8211;China thaw over an unbroken rivalry, a freezing war in Europe, a latent Iran, and a compute build-out reordering the physical economy &#8212; may resolve over the coming decade. Each trajectory is a disciplined scenario, not a forecast; together they are meant to widen the reader&#8217;s peripheral vision.</div>
  <div class="meta"><span class="badge">Council-Derived &#183; Multi-Agent Deliberation</span><br>
    <strong>Prepared:</strong> July 2026<br>
    <strong>Method:</strong> Six-lens analyst grounding &#8594; adversarial scenario generation &#8594; three-judge panel &#8594; deep authorship<br>
    <strong>Horizon:</strong> 5&#8211;10 years (through ~2035)<br>
    <strong>Classification:</strong> Open &#183; For strategic discussion</div>
</div></div>'''

doc=f'''<meta charset="utf-8"><title>Trajectories of a Fracturing World, 2026-2035</title>
{frag("style")}
{cover}
<div id="flow">{''.join(BLOCKS)}</div>'''
(SCRATCH/'content.html').write_text(doc)
print(f'content.html written: {len(BLOCKS)} blocks, {len(doc):,} bytes')
