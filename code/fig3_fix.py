import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
fig,ax=plt.subplots(1,2,figsize=(12,4.6))
# (a) all three bars on the Gulf-facing scope: Fujairah excluded everywhere
labs=['Ramnauth et al. (2026)\nFig. 2a UAE receptors','FGIC public\nregistry',
      'Registry + operator\nfilings, operating only']
vals=[7,40,21]; C=['#878787','#4C43B8','#17A07E']
b=ax[0].bar(range(3),vals,color=C,width=.55)
for i,v in enumerate(vals):
    ax[0].text(i,v+0.9,str(v),ha='center',fontsize=11.5,color='#444444')
ax[0].set_xticks(range(3)); ax[0].set_xticklabels(labs,fontsize=8.5)
ax[0].set_ylabel('Distinct Gulf-facing UAE units resolved',fontsize=9.5)
ax[0].set_ylim(0,48); ax[0].set_title('(a) Spatial resolution of the Gulf-facing fleet, by source',
                                      fontsize=10.5,loc='left')
ax[0].grid(axis='y',lw=.5,alpha=.35); ax[0].set_axisbelow(True)
for s in ('top','right'): ax[0].spines[s].set_visible(False)
# (b) capacity behind one receptor point
rec=[('Jebel Ali',2.23,7),('Taweelah',1.11,3),('Al Mirfa',0.79,1),
     ('Shuweihat',0.46,2),('Ghalilah',0.08,2)]
y=np.arange(len(rec))[::-1]
ax[1].barh(y,[r[1] for r in rec],color='#D85A30',height=.6)
for yy,(n,v,u) in zip(y,rec):
    ax[1].text(v+0.09,yy,'%.2f Mm$^3$/d  across %d registry unit%s'%(v,u,'' if u==1 else 's'),
               va='center',fontsize=8.8,color='#444444')
ax[1].set_yticks(y); ax[1].set_yticklabels([r[0] for r in rec],fontsize=9.5)
ax[1].set_xlim(0,4.1); ax[1].set_xlabel('Capacity behind one Ramnauth receptor point (million m$^3$/day)',fontsize=9.5)
ax[1].set_title('(b) Capacity collapsed into a single receptor',fontsize=10.5,loc='left')
ax[1].grid(axis='x',lw=.5,alpha=.35); ax[1].set_axisbelow(True)
for s in ('top','right'): ax[1].spines[s].set_visible(False)
fig.tight_layout(); fig.savefig('fig_gate3_resolution.png',dpi=200)
print('saved')
