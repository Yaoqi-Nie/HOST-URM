from pathlib import Path
import json, sys, tempfile
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize, TwoSlopeNorm
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle
from redraw_figures_4_6_ed import ROOT, MM, BLUE, ORANGE, GREEN, PURPLE, GREY, read

WORK=ROOT/'work'
RAW=LinearSegmentedColormap.from_list('raw_navy',['#EDF1F3',BLUE])
NODE=LinearSegmentedColormap.from_list('node_hyperdegree',['#B6CBD5','#0B344E'])
SIGNED=LinearSegmentedColormap.from_list('signed_loss',[GREEN,'#F5F3F0',ORANGE])
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','DejaVu Sans'],
    'font.size':6.4,'axes.labelsize':6.5,'axes.titlesize':6.7,
    'xtick.labelsize':6,'ytick.labelsize':6,'legend.fontsize':6,
    'axes.linewidth':.55,'lines.linewidth':.85,
    'axes.spines.top':False,'axes.spines.right':False,
    'xtick.major.size':2,'ytick.major.size':2,'xtick.major.width':.5,'ytick.major.width':.5,
    'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none',
    'figure.facecolor':'white','savefig.facecolor':'white','axes.facecolor':'white',
    'mathtext.fontset':'dejavusans'})

def label(fig,x,y,letter,title):
    fig.text(x,y,letter,fontsize=8,fontweight='bold',va='top')
    fig.text(x+.026,y-.001,title,fontsize=7,va='top')

def save_atomic(fig,name):
    fig.canvas.draw()
    box=fig.get_tightbbox(fig.canvas.get_renderer());w,h=fig.get_size_inches()
    assert box.x0>=-.01 and box.y0>=-.01 and box.x1<=w+.01 and box.y1<=h+.01,(name,box)
    dest=ROOT/'figures'
    with tempfile.TemporaryDirectory(prefix=name+'-',dir=dest) as temp:
        for ext in ['pdf','svg','png']:fig.savefig(Path(temp)/f'{name}.{ext}',dpi=400)
        for ext in ['pdf','svg','png']:(Path(temp)/f'{name}.{ext}').replace(dest/f'{name}.{ext}')
    plt.close(fig)

def ed1():
    source=read('ablation_sensitivity.csv')
    ab=source[source.type.eq('ablation')].reset_index(drop=True)
    low=source[source.type.eq('sensitivity_low')].set_index('factor')
    high=source[source.type.eq('sensitivity_high')].set_index('factor').loc[low.index]
    metrics=['resilience_loss','RDG','T80','max_ov_ratio']
    raw=ab[metrics].to_numpy(dtype=float)
    assert raw.shape==(6,4) and len(low)==6 and np.isfinite(raw).all()
    reference=float(ab.iloc[-1].resilience_loss)
    for frame in [low,high]:
        assert np.allclose(100*(frame.resilience_loss-reference)/reference,frame.delta_pct,atol=1e-9)
    fig=plt.figure(figsize=(180*MM,100*MM))
    label(fig,.025,.965,'a','Model-comparison atlas')
    label(fig,.675,.965,'b','Local sensitivity')
    a=fig.add_axes([.292,.255,.325,.575])
    a.set(xlim=(-.5,3.5),ylim=(5.5,-.5));a.axis('off')
    headers=['Loss','RDG',r'$T_{80}$ (h)','Load P98']
    names=['Full model + BCMR','Hyperdegree priority','No higher-order terms',
           'No overload damage','No buffer depletion','Uncontrolled model']
    budgets=[1.6,1.6,0,0,0,0]
    
    for j,(metric,title) in enumerate(zip(metrics,headers)):
        col=raw[:,j];norm=Normalize(col.min(),col.max())
        a.text(j,-.83,title,ha='center',va='center',fontsize=6.4,color=BLUE)
        for i,value in enumerate(col):
            a.add_patch(Rectangle((j-.46,i-.44),.92,.88,facecolor=RAW(norm(value)),edgecolor='none'))
            a.text(j,i,f'{value:.3f}',ha='center',va='center',fontsize=6,
                   color='white' if norm(value)>.55 else '#17212A')
        x0=.292+.325*j/4+.004
        cax=fig.add_axes([x0,.186,.325/4-.009,.012])
        cb=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=RAW),cax=cax,orientation='horizontal',ticks=[col.min(),col.max()])
        cb.outline.set_visible(False);cb.ax.tick_params(labelsize=5.2,pad=2,length=1.7)
        cb.ax.set_xticklabels([f'{v:.3f}' for v in [col.min(),col.max()]])
        ticks=cb.ax.get_xticklabels();ticks[0].set_ha('left');ticks[-1].set_ha('right')
    for i,(name,budget) in enumerate(zip(names,budgets)):
        a.text(-1.08,i,name,ha='right',va='center',fontsize=6.1,clip_on=False,
               color=GREEN if i==0 else '#17212A')
        a.text(-.77,i,f'{budget:g}',ha='center',va='center',fontsize=6.1,clip_on=False,color=GREY)
    a.text(-.77,-.83,r'$U$',ha='center',va='center',fontsize=6.5,clip_on=False)
    a.plot([-.48,3.48],[1.5,1.5],lw=1,color='white',clip_on=False)
    fig.text(.454,.103,'Independent raw scales',ha='center',fontsize=6,color=GREY)

    values=np.column_stack([low.delta_pct,high.delta_pct])
    norm=TwoSlopeNorm(vmin=-60,vcenter=0,vmax=60)
    b=fig.add_axes([.785,.255,.15,.575])
    im=b.imshow(values,cmap=SIGNED,norm=norm,aspect='auto',interpolation='none')
    for i in range(6):
        for j in range(2):
            v=values[i,j]
            b.text(j,i,f'{v:+.2f}%',ha='center',va='center',fontsize=6.2,
                   color='white' if abs(v)>34 else '#17212A')
    b.set(yticks=range(6),yticklabels=[r'$\lambda_2$',r'$\alpha_{FH}$',r'$\alpha_E$',r'$\gamma_{\mathrm{ov}}$',r'$\theta_{\mathrm{HO}}$',r'$\eta_{\mathrm{detour}}$'],
          xticks=[0,1],xticklabels=['−25%','+25%'])
    b.xaxis.tick_top();b.tick_params(length=0,pad=5,labelsize=6.3)
    b.set_xticks(np.arange(-.5,2,1),minor=True);b.set_yticks(np.arange(-.5,6,1),minor=True)
    b.grid(which='minor',color='white',linewidth=.7);b.tick_params(which='minor',length=0)
    for sp in b.spines.values():sp.set_visible(False)
    cax=fig.add_axes([.753,.186,.213,.012])
    cb=fig.colorbar(im,cax=cax,orientation='horizontal',ticks=[-60,-30,0,30,60])
    cb.outline.set_visible(False);cb.ax.tick_params(labelsize=5.7,pad=2,length=1.7)
    cb.ax.set_xticklabels(['−60','−30','0','+30','+60'])
    cb.set_label('Loss change (%)',fontsize=6,labelpad=3)
    fig.text(.025,.036,'Dispatch budget differs across model comparisons; positive sensitivity means greater loss.',fontsize=6,color=GREY)
    save_atomic(fig,'ED1')
    return {'loss_reference':reference,'raw_metrics':metrics,'raw_values':raw.tolist(),
            'budgets':budgets,'sensitivity_pct':values.tolist()}

def ed2():
    sys.path.insert(0,str(ROOT/'source_model'))
    from empirical_urban_data import build_36_empirical_cities
    cities,_=build_36_empirical_cities();by_name={c.name:c for c in cities}
    stored=read('dimension_reduction_36cities.csv').set_index('city_name')
    citynames=['Tokyo','Paris','New York City','Houston']
    groups=['Polycentric','Monocentric','Coastal–delta','Auto-grid']
    groupcolors=[GREEN,BLUE,ORANGE,PURPLE]
    models=[by_name[name] for name in citynames]
    for city in models:
        assert city.N==60 and city.coords.shape==(60,2)
        assert np.isclose(city.beta1,stored.loc[city.name,'beta1'],rtol=0,atol=1e-9)
        assert np.isclose(city.beta2,stored.loc[city.name,'beta2'],rtol=0,atol=1e-9)
    q=np.array([city.hyper_deg for city in models],dtype=float)
    assert q.shape==(4,60) and np.isfinite(q).all() and np.all(q>=0)
    ordered=np.sort(q,axis=1)
    norm=Normalize(float(q.min()),float(q.max()))
    fig=plt.figure(figsize=(180*MM,110*MM))
    label(fig,.025,.975,'a','Seeded network models')
    label(fig,.025,.445,'b','Ordered node hyperdegree')
    for j,(city,group,color) in enumerate(zip(models,groups,groupcolors)):
        ax=fig.add_axes([.035+.24*j,.565,.21,.322])
        ij=np.transpose(np.nonzero(np.triu(city.A,1)>0))
        ax.add_collection(LineCollection(city.coords[ij],colors='#84929E',linewidths=.32,zorder=1))
        ax.scatter(city.coords[:,0],city.coords[:,1],s=9,c=city.hyper_deg,cmap=NODE,norm=norm,
                   edgecolors='#304D60',linewidths=.2,zorder=2)
        ax.set(xlim=(-1.05,1.05),ylim=(-1.05,1.05),xticks=[],yticks=[]);ax.set_aspect('equal')
        for sp in ax.spines.values():sp.set_visible(False)
        ax.set_title(group+'\n'+city.name,fontsize=6.4,color=color,pad=5,linespacing=1.3)
    
    b=fig.add_axes([.185,.197,.58,.198])
    im=b.imshow(ordered,cmap=NODE,norm=norm,aspect='auto',interpolation='none',extent=[.5,60.5,3.5,-.5])
    b.set(yticks=range(4),yticklabels=groups,xticks=[1,15,30,45,60],xlabel='Node rank within model (increasing hyperdegree)')
    b.tick_params(axis='y',length=0,pad=5,labelsize=6.1);b.tick_params(axis='x',labelsize=6,pad=3)
    for y in [.5,1.5,2.5]:b.axhline(y,color='white',lw=.8)
    for sp in b.spines.values():sp.set_visible(False)
    stats=np.column_stack([q.min(axis=1),np.median(q,axis=1),q.max(axis=1)])
    statx=[.806,.873,.94]
    for j,title in enumerate(['Min','Median','Max']):
        fig.text(statx[j],.409,title,ha='center',va='bottom',fontsize=6.2,color=BLUE)
        for i in range(4):
            fig.text(statx[j],.197+.198*(1-(i+.5)/4),f'{stats[i,j]:.3f}',
                     ha='center',va='center',fontsize=6.1,color='#17212A')
    cax=fig.add_axes([.235,.083,.48,.012])
    ticks=[q.min(),2,4,q.max()]
    bar=fig.colorbar(im,cax=cax,orientation='horizontal',ticks=ticks)
    bar.outline.set_visible(False);bar.ax.tick_params(labelsize=6,pad=2,length=1.7)
    bar.ax.set_xticklabels([f'{v:.2f}' if i in [0,3] else f'{v:g}' for i,v in enumerate(ticks)])
    bar.set_label(r'Weighted hyperdegree $q_i$ (raw; shared by nodes and heatmap)',fontsize=6.2,labelpad=3)
    save_atomic(fig,'ED2')
    return {'cities':citynames,'nodes_per_model':60,'q_min_median_max':stats.tolist(),
            'raw_colour_limits':[float(q.min()),float(q.max())]}

CAPTIONS = {'ED1': 'Model-comparison atlas and local one-at-a-time parameter sensitivity. a, Four raw metrics for the six '
        'implemented model comparisons: resilience loss, recovery-deprivation Gini (RDG), recovery time T80 and '
        'Load P98. Numbers report the recomputed deterministic outputs, rounded to three decimals; every metric '
        'column has an independent raw-value colour scale, with darker navy indicating a larger value. U reports '
        'the dispatch budget: full BCMR and hyperdegree priority use U = 1.6, whereas the three module ablations '
        'and uncontrolled model use U = 0. The higher-order ablation removes both support and cascade terms '
        '(lambda2 and lambda_cas); the overload ablation removes gamma_ov damage only. The buffer-depletion '
        'ablation (labelled No Sponge Saturation in the source CSV) removes both flood- and heat-driven depletion '
        'terms, retaining relaxation toward the assigned buffer fraction. These comparisons therefore do not '
        'isolate module effects at a common control setting. T80 is elapsed time from the minimum of network-mean '
        'functionality to its first subsequent crossing of 0.80; all six comparisons reach this threshold within '
        'the simulated horizon. Load P98 is the 98th percentile of district-time load ratios at t >= 22 h, not '
        'the full-trajectory maximum. b, Signed change in resilience loss for individual parameter perturbations '
        'of -25% and +25%, relative to the uncontrolled reference loss 0.239814529: 100 times (perturbed loss '
        'minus reference) divided by reference. Cell labels give the exact computed percentage rounded to two '
        'decimals; the common diverging scale is centred at zero. Positive values indicate greater loss and '
        'negative values smaller loss. This is a local perturbation experiment, not a global sensitivity analysis '
        'or an uncertainty interval.',
 'ED2': 'Seeded synthetic networks and their node-level weighted hyperdegree. a, Pairwise edges and node '
        'positions reconstructed from the original deterministic seeds for the Tokyo, Paris, New York City and '
        'Houston labelled model scenarios, representing four prescribed morphologies. All four contain 60 nodes, '
        'and reconstructed beta1 and beta2 match the recomputed scenario table. Node colours encode weighted '
        'hyperdegree qi on one shared raw-value scale; edges show pairwise adjacency, while higher-order '
        'interactions are summarized by node hyperdegree rather than rendered as additional edges. These are '
        'synthetic layouts, not maps of streets or utilities. b, One raw weighted-hyperdegree value per node, '
        'sorted in increasing order separately within each model. Each row contains all 60 nodes; there is no '
        'binning, interpolation, density estimation or smoothing. The raw colour scale is shared with the nodes '
        'in a. Adjacent annotations give the minimum, median and maximum within each model. Node rank is an '
        'ordering of values, not a shared node identity across models.'}

if __name__=='__main__':
    checks={'ED1':ed1(),'ED2':ed2()}
    WORK.mkdir(exist_ok=True)
    (WORK/'ed_v5_captions.json').write_text(json.dumps(CAPTIONS,indent=2),encoding='utf-8')
    (WORK/'ed_v5_checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print('ED1 / ED2 complete; raw data, sensitivity reference and seeded-network assertions passed.')
