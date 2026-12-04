import json
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.collections import PatchCollection
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch
from matplotlib.lines import Line2D
from redraw_figures_4_6_ed import ROOT, MM, BLUE, ORANGE, GREEN, PURPLE, GREY, QCOLORS, STRATEGIES, COLORS, SHORT, MARKERS, read

DIVERGE = LinearSegmentedColormap.from_list('gain_loss', [ORANGE, '#F7F5F1', GREEN])
CAPTION = ('Spatial redistribution, budget response and conditional strategy rankings. a, Simulated post-shock '
 'accessibility difference, BCMR minus degree-first, on official New York City Department of City Planning '
 'community-district boundaries (release 26c; 59 districts, joint-interest areas excluded). Accessibility is '
 'trapezoidally averaged over 16–96 h. Adjacent summaries show the district minimum and maximum (thin lines), '
 'interquartile range (thick navy segments) and median (white ticks) by income quintile; these are distributions, '
 'not confidence intervals. Q1 is the lowest-income quintile. b, Raw resilience loss (upper heatmap) and '
 'recovery-deprivation Gini, RDG (lower heatmap), for four intervention strategies at five tested budgets. Each '
 'cell is one computed setting. Colour scales are independent; darker shades indicate larger values within each '
 'metric. c, Signed-improvement heatmap for the four active strategies at budget 1.6, relative to the '
 'uncontrolled zero-budget reference. Each cell is signed percentage improvement relative to uncontrolled: 100 '
 'times (reference minus strategy) divided by reference for loss, T80, RDG and load P98, and the reversed '
 'difference for Q1 minimum. Positive values denote improvement. Cell labels report percentages rounded to one '
 'decimal place. One common diverging colour scale spans -15 to +60 percent across every strategy and metric, '
 'with zero at its white midpoint and the negative and positive ranges normalized separately; green denotes '
 'improvement, burgundy deterioration and white zero change. The uncontrolled reference is zero by definition and '
 'is not repeated as a row. Raw metrics are reported in Table 2; metrics are not combined into a score. Q1 '
 'minimum uses t ≥ 36 h; load P98 is the 98th percentile of district-time load ratios at t ≥ 22 h. d, Ranks of '
 'uncontrolled, degree-first and BCMR plus sponge, ordered separately by resilience loss in S1–S4 (rank 1 is '
 'lowest). Node labels give raw loss; ribbons connect ordinal rankings, with no continuous forcing or uncertainty '
 'encoded by their shape or width. BCMR plus sponge ranks first in S1–S2, and degree-first in S3–S4. The '
 'respective (flood, heat) amplitudes are (0.55, 0.25), (0.85, 0.40), (1.05, 0.55) and (1.15, 0.95). All results '
 'are deterministic model outputs, with no economic benefit-cost inference.')

def label(fig, xy, letter, title):
    fig.text(xy[0], xy[1], letter, fontsize=8, fontweight='bold', va='top')
    fig.text(xy[0]+.025, xy[1]-.001, title, fontsize=7, fontweight='bold', va='top')

def district_patch(geometry):
    vertices, codes = [], []
    polys = geometry['coordinates'] if geometry['type']=='MultiPolygon' else [geometry['coordinates']]
    for polygon in polys:
        for ring in polygon:
            arr = np.asarray(ring, dtype=float)[:, :2]
            xy = np.column_stack(((arr[:, 0]+74.0)*111.32*np.cos(np.deg2rad(40.7)), (arr[:, 1]-40.5)*111.32))
            vertices.extend(xy)
            codes.extend([MplPath.MOVETO]+[MplPath.LINETO]*(len(xy)-2)+[MplPath.CLOSEPOLY])
    return PathPatch(MplPath(np.array(vertices), codes))

def fig6():
    from pathlib import Path
    import tempfile
    from matplotlib.patches import Rectangle, Patch
    plt.rcParams.update({'font.size':6.5,'axes.labelsize':6.8,'axes.titlesize':7,
        'xtick.labelsize':6.2,'ytick.labelsize':6.2,'legend.fontsize':6.3,
        'axes.linewidth':.55,'lines.linewidth':1,'xtick.major.width':.5,
        'ytick.major.width':.5,'xtick.major.size':2,'ytick.major.size':2})
    districts=read('nyc_59cd_spatiotemporal.csv').set_index('cd_code')
    par=read('intervention_pareto.csv')
    pol=read('policy_bcr_scenarios.csv')
    geo=json.loads((ROOT/'source_audit'/'nyc_community_districts.geojson').read_text(encoding='utf-8'))
    delta=districts.m_post_bcmr-districts.m_post_deg
    assert len(districts)==59 and len(pol)==4 and len(par)==21
    assert set(districts.index)=={f['properties']['cd_code'] for f in geo['features']}
    colors=dict(COLORS)
    names=dict(zip(STRATEGIES,['Uncontrolled','Uniform dispatch','Degree-first','Hyperdegree priority','BCMR']))
    fig=plt.figure(figsize=(180*MM,150*MM))
    label(fig,(.025,.977),'a','Spatial redistribution')
    label(fig,(.555,.977),'b','Budget response')
    label(fig,(.025,.477),'c','Multivariate improvement')
    label(fig,(.575,.477),'d','Scenario-dependent rankings')

    a=fig.add_axes([.025,.585,.285,.347])
    patches=[district_patch(f['geometry']) for f in geo['features']]
    vals=np.array([delta.loc[f['properties']['cd_code']] for f in geo['features']])
    lim=np.ceil(np.max(np.abs(vals))*100)/100
    norm=TwoSlopeNorm(vmin=-lim,vcenter=0,vmax=lim)
    coll=PatchCollection(patches,cmap=DIVERGE,norm=norm,linewidth=.22,edgecolor='white')
    coll.set_array(vals);a.add_collection(coll);a.autoscale_view();a.set_aspect('equal');a.set_axis_off()
    a.plot([-4,6],[-.8,-.8],color=GREY,lw=.8,clip_on=False)
    a.text(1,-2.8,'10 km',ha='center',fontsize=6,color=GREY)
    a.text(.035,.91,'N',transform=a.transAxes,ha='center',va='bottom',fontsize=6,color=GREY)
    a.annotate('',xy=(.035,.91),xytext=(.035,.82),xycoords='axes fraction',
        arrowprops=dict(arrowstyle='-|>',color=GREY,lw=.55,mutation_scale=6))
    cbax=fig.add_axes([.06,.548,.225,.009])
    cb=fig.colorbar(coll,cax=cbax,orientation='horizontal',ticks=[-lim,0,lim])
    cb.outline.set_linewidth(.4);cb.ax.tick_params(labelsize=6,pad=1,length=2)
    cb.set_label(r'Simulated $\Delta m$',fontsize=6.5,labelpad=2)
    qa=fig.add_axes([.363,.613,.137,.274])
    qa.axvline(0,color='#8B949D',lw=.5,ls=':')
    for q in range(1,6):
        vv=delta[districts.quintile==q].to_numpy()
        lo,q1,med,q3,hi=np.quantile(vv,[0,.25,.5,.75,1])
        qa.plot([lo,hi],[q,q],color=BLUE,lw=.65)
        qa.plot([q1,q3],[q,q],color=BLUE,lw=5,solid_capstyle='butt')
        qa.plot([med,med],[q-.09,q+.09],color='white',lw=.8,zorder=4)
        for endpoint in [lo,hi]:qa.plot([endpoint,endpoint],[q-.06,q+.06],color=BLUE,lw=.65)
    qa.set(yticks=range(1,6),yticklabels=[f'Q{q}' for q in range(1,6)],
           ylim=(5.5,.5),xlim=(-lim*1.12,lim*1.12),xticks=[-.03,0,.03],xlabel=r'$\Delta m$')
    qa.set_title('Income quintile',fontsize=6.5,pad=6)
    qa.spines['left'].set_visible(False);qa.tick_params(axis='y',length=0,pad=3)
    qa.tick_params(labelsize=6.1,pad=1)

    budgets=np.array(sorted(par.loc[par.strategy=='BCMR','budget_U'].unique()))
    assert np.array_equal(budgets,np.array([.6,1.1,1.6,2.4,3.2]))
    bspec=[('resilience_loss','Resilience loss',.751,ORANGE),('RDG','RDG',.554,BLUE)]
    for index,(metric,title,y0,endcolor) in enumerate(bspec):
        ax=fig.add_axes([.663,y0,.278,.148])
        matrix=np.array([[par[(par.strategy==s)&np.isclose(par.budget_U,u)].iloc[0][metric]
                           for u in budgets] for s in STRATEGIES[1:]],dtype=float)
        assert matrix.shape==(4,5) and np.isfinite(matrix).all()
        vmin,vmax=np.floor(matrix.min()*1000)/1000,np.ceil(matrix.max()*1000)/1000
        cmap=LinearSegmentedColormap.from_list(metric,['#F1EDEA','#DDBCB8','#BE6A72','#9D273E','#54213B'] if metric=='resilience_loss' else ['#EFF1F3',endcolor])
        im=ax.imshow(matrix,cmap=cmap,vmin=vmin,vmax=vmax,aspect='auto',interpolation='none')
        for row in range(4):
            for col in range(5):
                fraction=(matrix[row,col]-vmin)/(vmax-vmin)
                ax.text(col,row,f'{matrix[row,col]:.3f}',ha='center',va='center',
                        color='white' if np.dot(cmap(fraction)[:3],[.299,.587,.114])<.6 else '#18232D',fontsize=6)
        ax.set(yticks=range(4),yticklabels=[names[s].replace('Uniform dispatch','Uniform\ndispatch').replace('Hyperdegree priority','Hyperdegree\npriority') for s in STRATEGIES[1:]],
               xticks=range(5),xticklabels=[f'{u:g}' for u in budgets])
        ax.tick_params(axis='both',length=0,pad=4,labelsize=6.1)
        ax.set_title(title,fontsize=6.8,pad=6,loc='left')
        if index==0:ax.set_xticklabels([])
        else:ax.set_xlabel(r'Intervention budget $U$',fontsize=6.5,labelpad=5)
        ax.set_xticks(np.arange(-.5,5,1),minor=True);ax.set_yticks(np.arange(-.5,4,1),minor=True)
        ax.grid(which='minor',color='white',linewidth=.7);ax.tick_params(which='minor',length=0)
        for sp in ax.spines.values():sp.set_visible(False)
        cax=fig.add_axes([.950,y0,.008,.148])
        bar=fig.colorbar(im,cax=cax,ticks=[vmin,vmax])
        bar.outline.set_visible(False);bar.ax.tick_params(labelsize=6,pad=2,length=1.7)

    c=fig.add_axes([.13,.106,.378,.282])
    metrics=['resilience_loss','T80','RDG','m_q1_min','max_ov_ratio']
    raw=np.array([par[(par.strategy==s)&((np.isclose(par.budget_U,1.6))|(par.strategy=='Uncontrolled'))]
                  .iloc[0][metrics].to_numpy(dtype=float) for s in STRATEGIES])
    gains=100*(raw/raw[0]-1)*np.array([-1,-1,-1,1,-1])
    assert np.isfinite(gains).all() and np.allclose(gains[0],0)
    improvement=gains[1:]
    assert improvement.min()>=-15 and improvement.max()<=60
    gainnorm=TwoSlopeNorm(vmin=-15,vcenter=0,vmax=60)
    gainmap=LinearSegmentedColormap.from_list('signed_improvement',['#7C1834','#FAFAF8','#004C3E'])
    im=c.imshow(improvement,cmap=gainmap,norm=gainnorm,aspect='auto',interpolation='none')
    for row in range(4):
        for col in range(5):
            value=improvement[row,col]
            rgba=gainmap(gainnorm(value))
            ink='white' if np.dot(rgba[:3],[.299,.587,.114])<.55 else '#18232D'
            c.text(col,row,f'{value:+.1f}',ha='center',va='center',fontsize=6.2,color=ink)
    c.set(xticks=range(5),xticklabels=['Loss',r'$T_{80}$','RDG','Q1 min','Load P98'],
          yticks=range(4),yticklabels=[names[s].replace('Uniform dispatch','Uniform\ndispatch').replace('Hyperdegree priority','Hyperdegree\npriority') for s in STRATEGIES[1:]])
    c.tick_params(axis='both',length=0,pad=5,labelsize=6.1)
    c.set_xticks(np.arange(-.5,5,1),minor=True);c.set_yticks(np.arange(-.5,4,1),minor=True)
    c.grid(which='minor',color='white',linewidth=.7);c.tick_params(which='minor',length=0)
    for spine in c.spines.values():spine.set_visible(False)
    fig.text(.13,.415,'Relative to uncontrolled = 0%',fontsize=6.2,color=GREY)
    cbar=fig.add_axes([.13,.058,.378,.009])
    bar=fig.colorbar(im,cax=cbar,orientation='horizontal',ticks=[-15,0,20,40,60])
    bar.set_label('Signed improvement (%)',fontsize=6.3,labelpad=2)
    bar.outline.set_visible(False);bar.ax.tick_params(labelsize=6,pad=2,length=1.7)

    d=fig.add_axes([.635,.106,.337,.282])
    loss=pol[['loss_unc','loss_grey','loss_bcmr_sponge']].to_numpy(dtype=float).T
    ranks=np.argsort(np.argsort(loss,axis=0),axis=0)+1
    assert np.array_equal(ranks,np.array([[3,3,3,3],[2,2,1,1],[1,1,2,2]]))
    rankcolors=[GREY,ORANGE,GREEN]
    ranknames=['Uncontrolled','Degree-first','BCMR + sponge']
    halfwidth=.21;halfheight=.14
    for k,color in enumerate(rankcolors):
        for j in range(3):
            x0=j+halfwidth;x1=j+1-halfwidth;y0=ranks[k,j];y1=ranks[k,j+1]
            
            vertices=[(x0,y0-halfheight),(x0+.24,y0-halfheight),(x1-.24,y1-halfheight),(x1,y1-halfheight),
                      (x1,y1+halfheight),(x1-.24,y1+halfheight),(x0+.24,y0+halfheight),(x0,y0+halfheight),(x0,y0-halfheight)]
            codes=[MplPath.MOVETO,MplPath.CURVE4,MplPath.CURVE4,MplPath.CURVE4,
                   MplPath.LINETO,MplPath.CURVE4,MplPath.CURVE4,MplPath.CURVE4,MplPath.CLOSEPOLY]
            d.add_patch(PathPatch(MplPath(vertices,codes),facecolor=color,alpha=.65,edgecolor='white',lw=.35,zorder=1))
        for j in range(4):
            y=ranks[k,j]
            d.add_patch(Rectangle((j-halfwidth,y-halfheight),2*halfwidth,2*halfheight,
                                 facecolor=color,edgecolor='white',lw=.5,zorder=3))
            d.text(j,y,f'{loss[k,j]:.3f}',ha='center',va='center',color='white',fontsize=6,zorder=4)
    d.set(xlim=(-.29,3.29),ylim=(3.48,.52),xticks=range(4),xticklabels=['S1','S2','S3','S4'],
           yticks=[1,2,3],yticklabels=['1','2','3'],ylabel='Rank by loss')
    d.tick_params(axis='both',length=0,pad=4)
    for sp in d.spines.values():sp.set_visible(False)
    d.legend(handles=[Patch(facecolor=col,label=name) for col,name in zip(rankcolors,ranknames)],
             loc='lower left',bbox_to_anchor=(-.06,1.03),ncol=2,frameon=False,fontsize=6.1,
             handlelength=1,handletextpad=.4,columnspacing=1,borderaxespad=0,labelspacing=.4)

    fig.canvas.draw()
    bounds=fig.get_tightbbox(fig.canvas.get_renderer()); w,h=fig.get_size_inches()
    assert bounds.x0>=-.01 and bounds.y0>=-.01 and bounds.x1<=w+.01 and bounds.y1<=h+.01, bounds
    target=ROOT/'figures'
    with tempfile.TemporaryDirectory(prefix='fig6-',dir=target) as staging:
        for ext in ['pdf','svg','png']:fig.savefig(Path(staging)/f'Fig6.{ext}',dpi=400)
        for ext in ['pdf','svg','png']:(Path(staging)/f'Fig6.{ext}').replace(target/f'Fig6.{ext}')
    plt.close(fig)
    caption_path=ROOT/'work'/'fig6_v5_caption.txt'
    caption_path.parent.mkdir(exist_ok=True);caption_path.write_text(CAPTION,encoding='utf-8')
    print('Fig6 v5 complete: signed-improvement heatmap; 180 x 150 mm; other panels unchanged.')
    print('Districts',len(districts),'budget settings',len(par)-1,'metric profiles',gains.shape,'ranks',ranks.tolist())

if __name__=='__main__':
    fig6()
