import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
MIGD=4546.09
# Process composition is read from ../data/process_split.csv, which carries the
# operator-published split (EWEC technology table, DEWA, EtihadWE) one row per
# plant. It is NOT hardcoded here: an earlier hardcoded table merged Mirfa with
# Mirfa 2 and assigned Mirfa's MED component to RO.
import csv, io as _io
INV=[(r['plant'], r['emirate'], float(r['msf_m3d']), float(r['med_m3d']), float(r['ro_m3d']))
     for r in csv.DictReader(_io.open('../data/process_split.csv', encoding='utf-8'))]
MSF=sum(r[2] for r in INV); MED=sum(r[3] for r in INV); RO=sum(r[4] for r in INV); T=MSF+MED+RO
RES=170280+50*MIGD; JEBEL=490*MIGD
em={}
for n,e,a,b,c in INV:
    t=em.setdefault(e,[0,0,0]); t[0]+=a; t[1]+=b; t[2]+=c
order=['Abu Dhabi','Dubai','Northern emirates','Sharjah']
lab=[('Northern emirates\n(Ajman, UAQ, RAK)' if o=='Northern emirates' else
      ('Sharjah\n(Al Layyah only)' if o=='Sharjah' else o)) for o in order]
cols={'MSF':'#D85A30','MED':'#EF9F27','RO':'#1D9E75'}

fig,ax=plt.subplots(1,2,figsize=(11.8,4.6))
x=np.arange(len(order)); bot=np.zeros(len(order))
for i,t in enumerate(['MSF','MED','RO']):
    v=np.array([em[o][i] for o in order])/1e6
    ax[0].bar(x,v,bottom=bot,color=cols[t],label=t,width=.56); bot+=v
ax[0].set_xticks(x); ax[0].set_xticklabels(lab,fontsize=8.5)
ax[0].set_ylabel('Gulf-facing capacity (million m$^3$/day)')
ax[0].set_title('(a) Process mix of the Gulf-facing UAE fleet',fontsize=10,loc='left')
ax[0].legend(fontsize=8.5,frameon=False,loc='upper right'); ax[0].grid(axis='y',alpha=.25,lw=.5)
ax[0].set_ylim(0,4.15)
for i,o in enumerate(order):
    tot=sum(em[o]); ax[0].text(i,tot/1e6+0.07,'%.0f%% RO'%(100*em[o][2]/tot),ha='center',fontsize=8.5,color='#444444')
loss=[('Bloom or oil film\nhalting RO only',RO),('Event halting RO\nand MED',RO+MED),
      ('Event halting all\nthermal and membrane',T)]
ax[1].bar(range(3),[l[1]/1e6 for l in loss],color=['#1D9E75','#EF9F27','#878787'],width=.55)
for i,(l,v) in enumerate(loss):
    ax[1].text(i,v/1e6+0.62,'%.2f Mm$^3$/d'%(v/1e6),ha='center',fontsize=9.5,color='#444444')
    ax[1].text(i,v/1e6+0.20,'%.0f%% of fleet'%(100*v/T),ha='center',fontsize=8.5,color='#5E5E5E')
ax[1].set_xticks(range(3)); ax[1].set_xticklabels([l[0] for l in loss],fontsize=8.5)
ax[1].set_ylabel('Capacity at risk (million m$^3$/day)')
ax[1].set_title('(b) Fleet loss depends on which process the event attacks',fontsize=10,loc='left')
ax[1].set_ylim(0,9.6); ax[1].grid(axis='y',alpha=.25,lw=.5)
plt.tight_layout(); plt.savefig('fig_gate5_technology.png',dpi=150)

scen=[('Gulf-facing fleet\n(full loss)',T,'Full\nfleet'),('Event halting\nRO and MED',RO+MED,'RO +\nMED'),
      ('Event halting\nRO only',RO,'RO\nonly'),('Jebel Ali complex\n(single site)',JEBEL,'Jebel Ali\ncomplex')]
fig,ax=plt.subplots(1,2,figsize=(12,4.6))
labs=[s[0] for s in scen]; vals=[s[1]/1e6 for s in scen]
C=['#878787','#EF9F27','#1D9E75','#D85A30']; y=np.arange(len(labs))[::-1]
ax[0].barh(y,vals,color=C,height=.6,label='Capacity lost')
ax[0].barh(y,[RES/1e6]*len(labs),color='#042C53',height=.22,label='Strategic reserve recovery rate')
ax[0].set_yticks(y); ax[0].set_yticklabels(labs,fontsize=8.5)
ax[0].set_xlabel('Million m$^3$/day')
ax[0].set_title('(a) Loss scenarios against the strategic reserve',fontsize=10,loc='left')
ax[0].legend(fontsize=8,frameon=False,loc='lower right'); ax[0].grid(axis='x',alpha=.25,lw=.5)
for i,v in enumerate(vals): ax[0].text(v+0.12,len(labs)-1-i,'%.2f'%v,va='center',fontsize=8.5,color='#444444')
ax[0].set_xlim(0,8.6)
ax[0].annotate('Liwa + DEWA aquifer reserves\ncombined: 0.40 Mm$^3$/d',xy=(0.42,1.0),xytext=(4.1,1.35),
               fontsize=8.5,color='#042C53',va='center',
               arrowprops=dict(arrowstyle='->',lw=.8,color='#185FA5',connectionstyle='arc3,rad=0.2'))
cov=[100*RES/s[1] for s in scen]
ax[1].bar(range(len(cov)),cov,color=C,width=.55)
for i,c in enumerate(cov): ax[1].text(i,c+0.6,'%.1f%%'%c,ha='center',fontsize=10.5,color='#444444')
ax[1].set_xticks(range(len(cov))); ax[1].set_xticklabels([s[2] for s in scen],fontsize=9)
ax[1].set_ylabel('Share of lost capacity the reserve\ncan replace, per day (%)')
ax[1].set_title('(b) What the strategic reserve actually replaces',fontsize=10,loc='left')
ax[1].set_ylim(0,26); ax[1].grid(axis='y',alpha=.25,lw=.5)
ax[1].text(-0.42,25,'The published 90-day figure is a duration\nat this replacement rate. It is not a\nreplacement of lost production.',
           fontsize=8.5,color='#993C1D',ha='left',va='top')
plt.tight_layout(); plt.savefig('fig_gate4_buffer.png',dpi=150)
print("T=%.3f MSF=%.3f MED=%.3f RO=%.3f"%(T/1e6,MSF/1e6,MED/1e6,RO/1e6))
print("cov:",["%.1f"%c for c in cov])
