#!/usr/bin/env python3
"""Regenerate standalone vector plots from the pinned evaluation data."""
from pathlib import Path
import json,re,hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
HERE=Path(__file__).resolve().parent
font_manager.fontManager.addfont(str(HERE/'include/fonts/Gotham-Book.ttf'))
font=font_manager.FontProperties(fname=HERE/'include/fonts/Gotham-Book.ttf')
plt.rcParams.update({'font.family':font.get_name(),'font.size':10.5,'pdf.fonttype':42,'ps.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
figdir=HERE/'figures'
c=json.load(open(HERE/'sources/campaign-results.json'))
rows=[];budgets=[x for x in c['classes'] if x['fault_class'].startswith('MF-03-')]
assert len(budgets)==10
for x in c['classes']:
 if x['fault_class'].startswith('MF-03-'):
  if not any(row[0].startswith('MF-03') for row in rows):rows.append(('MF-03 budgets (10 classes)',sum(z['detected'] for z in budgets),sum(z['scheduled'] for z in budgets)))
 else:rows.append((x['fault_class'],x['detected'],x['scheduled']))
assert sum(x[1] for x in rows)==2997 and sum(x[2] for x in rows)==3000
fig,ax=plt.subplots(figsize=(398/72,166/72));fig.subplots_adjust(left=.38,right=.985,top=.97,bottom=.18)
y=np.arange(len(rows));ok=[r[1] for r in rows];miss=[r[2]-r[1] for r in rows]
ax.set_axisbelow(True);ax.xaxis.grid(True,color='#e5e7eb',linewidth=.6)
ax.barh(y,ok,color='#7aa5c8',height=.65,label='Detected')
ax.barh(y,miss,left=ok,color='#dc8b52',height=.65,label='Missed')
ax.set_yticks(y,[r[0] for r in rows],fontproperties=font,fontsize=10)
ax.invert_yaxis();ax.set_xlim(0,1200);ax.set_xticks([0,250,500,750,1000]);ax.set_xlabel('Scheduled mutations',fontsize=10)
ax.spines['left'].set_visible(False);ax.tick_params(axis='y',length=0,pad=5)
for i,(_,det,n) in enumerate(rows):ax.text(n+12,i,f'{det}/{n}',va='center',fontsize=9)
ax.legend(loc='upper right',frameon=False,fontsize=8.5)
fig.savefig(figdir/'campaign-coverage.pdf');plt.close(fig)
a=json.load(open(HERE/'sources/ablation-heatmap.json'));series=a['data']['series'];data=np.array([s['values'] for s in series]);assert data.shape==(9,9)
labels=[]
for i,s in enumerate(series):
 original=s['name']['alternative'];count=re.search(r'\(([^)]+)\)',original).group(1)
 names=['Freshness','Snapshot','Monotonic reads','Authorization','Ownership','Declared reads','No lost update','At-most-once wake','Observation integrity']
 labels.append(f'C{i+1} {names[i]} ({count})')
xlabels=[x.replace('-','',1).replace('-','') for x in a['data']['x']['values']];xlabels=['-'+x for x in xlabels]
fig=plt.figure(figsize=(398/72,146/72));ax=fig.add_axes([.36,.14,.60,.83])
im=ax.imshow(data,cmap='Blues',vmin=0,vmax=100,aspect='auto',interpolation='nearest')
ax.set_xticks(np.arange(9),xlabels,fontsize=9)
ax.set_yticks(np.arange(9),labels,fontsize=9)
ax.tick_params(length=0,pad=3)
for spine in ax.spines.values():spine.set_visible(False)
for i in range(9):
 for j in range(9):ax.text(j,i,str(data[i,j]),ha='center',va='center',color='white' if data[i,j]>=65 else '#122b45',fontsize=9)
# Every cell gives its percentage; no separate colour scale is needed.
fig.savefig(figdir/'ablation-heatmap.pdf');plt.close(fig)
projection={'campaign_grouping':'Ten MF-03 classes are aggregated into one bar; all other classes remain separate. Counts checked against the full 18-class ledger.','campaign_detected':2997,'campaign_scheduled':3000,'ablation_label_mapping':'Source P1–P9 become C1–C9; P8 label updated to its actual at-most-once requirement. Percentages and denominators unchanged.','heatmap_cells':data.tolist(),'heatmap_columns':a['data']['x']['values'],'figure_hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [figdir/'campaign-coverage.pdf',figdir/'ablation-heatmap.pdf']}}
(HERE/'results-projection.json').write_text(json.dumps(projection,indent=2)+'\n')
print('Generated vector campaign coverage and nine-property capability heatmap from pinned results.')
