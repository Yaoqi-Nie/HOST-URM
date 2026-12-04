from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'source_model' / 'data'
OUT = ROOT / 'figures'
OUT.mkdir(exist_ok=True)
MM = 1 / 25.4
BLUE, ORANGE, GREEN, PURPLE, GREY = '#123B5D', '#A3293D', '#006B61', '#5C3B7A', '#515861'
OCHRE = '#9B651F'
HEAT = matplotlib.colors.LinearSegmentedColormap.from_list('deep_navy', ['#9FB7C8', '#587F9C', '#264F70', '#0B2943'])
STRATEGIES = ['Uncontrolled', 'Random NbS', 'Degree-Centrality Grey', 'Hyperedge Sponge Only', 'BCMR']
COLORS = dict(zip(STRATEGIES, [GREY, PURPLE, ORANGE, BLUE, GREEN]))
SHORT = dict(zip(STRATEGIES, ['Uncontrolled', 'Uniform dispatch', 'Degree-first', 'Hyperdegree priority', 'BCMR']))
STYLES = dict.fromkeys(STRATEGIES, '-')
MARKERS = dict(zip(STRATEGIES, ['o', 's', '^', 'D', 'P']))
ARCHS = ['Polycentric Rail-Dense', 'Monocentric Radial', 'Fragmented Coastal-Delta', 'Sprawling Auto-Grid']
ARCH_SHORT = ['Polycentric', 'Monocentric', 'Coastal-delta', 'Auto-grid']
ARCH_COLORS = [GREEN, BLUE, ORANGE, PURPLE]
QCOLORS = [ORANGE, OCHRE, PURPLE, BLUE, GREEN]

plt.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'DejaVu Sans'],
    'font.size': 7.5, 'axes.labelsize': 7.5, 'axes.titlesize': 7.5,
    'xtick.labelsize': 7, 'ytick.labelsize': 7, 'legend.fontsize': 7,
    'axes.linewidth': .7, 'lines.linewidth': 1.45,
    'axes.spines.top': False, 'axes.spines.right': False,
    'xtick.major.size': 2.5, 'ytick.major.size': 2.5,
    'xtick.major.width': .6, 'ytick.major.width': .6,
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'svg.fonttype': 'none',
    'savefig.facecolor': 'white', 'figure.facecolor': 'white',
    'mathtext.fontset': 'dejavusans',
})

def read(name):
    return pd.read_csv(DATA / name)

def panel(ax, label, title=None):
    ax.text(-.14, 1.06, label, transform=ax.transAxes, fontsize=9,
            fontweight='bold', va='bottom', ha='left')
    if title:
        ax.set_title(title, loc='left', pad=8)

def save(fig, name):
    
    fig.canvas.draw()
    bounds = fig.get_tightbbox(fig.canvas.get_renderer())
    w,h = fig.get_size_inches()
    assert bounds.x0 >= -.01 and bounds.y0 >= -.01 and bounds.x1 <= w+.01 and bounds.y1 <= h+.01, f'Clipped layout in {name}'
    for ext in ['pdf', 'svg', 'png']:
        fig.savefig(OUT / f'{name}.{ext}', dpi=360)
    plt.close(fig)
    print(f'Saved {name}', flush=True)

def legend_handles(strats=STRATEGIES):
    return [Line2D([0], [0], color=COLORS[s], ls=STYLES[s], marker=MARKERS[s], markersize=3, label=SHORT[s]) for s in strats]

def gini(values):
    values = np.sort(np.maximum(0., np.asarray(values)))
    return float(np.dot(2 * np.arange(1, len(values) + 1) - len(values) - 1, values) /
                 (len(values) * values.sum()))

EDITORIAL_STYLE = {
    'font.size': 6.5, 'axes.labelsize': 6.5, 'axes.titlesize': 6.5,
    'xtick.labelsize': 6, 'ytick.labelsize': 6, 'legend.fontsize': 6,
    'axes.linewidth': .55, 'lines.linewidth': .9,
    'xtick.major.size': 2, 'ytick.major.size': 2,
    'xtick.major.width': .5, 'ytick.major.width': .5,
    'axes.labelpad': 3, 'legend.handletextpad': .4,
}

def editorial_panel(ax, label, title=None):
    ax.text(-.14, 1.025, label, transform=ax.transAxes, fontsize=8,
            fontweight='bold', va='bottom', ha='left')
    if title:
        ax.set_title(title, loc='left', pad=5, fontsize=6.5, fontweight='normal')

@plt.rc_context(EDITORIAL_STYLE)
def fig4():
    pass
    eq = read('equity_quintiles_lorenz.csv')
    districts = read('nyc_59cd_spatiotemporal.csv')
    assert len(districts) == 59
    fig = plt.figure(figsize=(180*MM, 140*MM))
    access_map = matplotlib.colors.LinearSegmentedColormap.from_list(
        'accessibility_ink', ['#FAFCFA', '#CCDCD4', '#7DA595', '#286C58', '#073B2F'])
    image_axes = [fig.add_axes([.075,.64,.39,.29]), fig.add_axes([.545,.64,.39,.29])]
    for ax, strategy, label in zip(image_axes, ['Uncontrolled','BCMR'], ['a','b']):
        sub = eq.loc[eq.strategy == strategy].sort_values('t')
        t = sub.t.to_numpy()
        values = sub[[f'm_Q{q}' for q in range(1,6)]].to_numpy().T
        assert np.all(np.diff(t)>0) and t[0]==0 and t[-1]==96
        assert np.all((values>=0)&(values<=1))
        edges = np.r_[t[0], (t[:-1]+t[1:])/2, t[-1]]
        im = ax.pcolormesh(edges, np.arange(.5,6), values, cmap=access_map,
                           vmin=0, vmax=1, shading='flat', rasterized=True)
        ax.hlines(np.arange(1.5,5),0,96,color='white',lw=.45)
        ax.set(xlim=(0,96), ylim=(5.5,.5), xticks=[0,24,48,72,96],
               yticks=range(1,6), yticklabels=[f'Q{q}' for q in range(1,6)],
               xlabel='Time (h)', ylabel='Income quintile' if label=='a' else '')
        ax.tick_params(axis='y',length=0,pad=4)
        for spine in ax.spines.values():spine.set_visible(False)
        editorial_panel(ax,label,strategy)
    cbax = fig.add_axes([.952,.64,.011,.29])
    cb = fig.colorbar(im,cax=cbax,ticks=[0,.5,1])
    cb.outline.set_linewidth(.4)
    cbax.set_title('Mean\naccessibility',fontsize=6,pad=7)

    c = fig.add_axes([.075,.105,.32,.405])
    editorial_panel(c,'c','Accessibility deprivation')
    c.plot([0,1],[0,1],color=GREY,ls=':',lw=.55)
    rdg=[]
    for col,strategy in [('m_post_unc','Uncontrolled'),('m_post_deg','Degree-Centrality Grey'),('m_post_bcmr','BCMR')]:
        values=np.sort(1-districts[col].to_numpy())
        rdg.append(gini(values))
        c.plot(np.linspace(0,1,len(values)+1),np.r_[0,np.cumsum(values)/values.sum()],
               color=COLORS[strategy],lw=.9,marker=MARKERS[strategy],ms=2,
               markevery=(STRATEGIES.index(strategy)+3,14),
               label=f'{SHORT[strategy]} ({rdg[-1]:.3f})')
    c.set(xlabel='Cumulative share of districts',ylabel='Cumulative share of deprivation',
          xlim=(0,1),ylim=(0,1),xticks=[0,.5,1],yticks=[0,.25,.5,.75,1])
    c.legend(loc='upper left',title='RDG',title_fontsize=6,fontsize=6,
             frameon=False,handlelength=1.6,borderaxespad=.4)

    def recovery_curve(times, censored):
        times=np.asarray(times,float);censored=np.asarray(censored,bool)
        assert np.isfinite(times).all() and np.all(times>=0)
        risk=len(times);survival=1.;xx=[0.];yy=[1.];marks=[]
        for time in np.unique(times):
            at_time=times==time
            events=np.count_nonzero(at_time & ~censored)
            cens=np.count_nonzero(at_time & censored)
            survival *= 1-events/risk
            xx.append(time);yy.append(survival)
            marks.extend([(time,survival)]*cens)
            risk -= events+cens
        assert risk==0 and np.all(np.diff(yy)<=1e-12)
        if not censored.any():assert abs(yy[-1])<1e-12
        return xx,yy,marks

    fig.text(.475,.552,'d',fontsize=8,fontweight='bold',ha='left')
    fig.text(.515,.552,'Fraction not yet recovered',fontsize=6.5,ha='left')
    facets=fig.add_gridspec(2,3,left=.515,right=.975,bottom=.13,top=.505,wspace=.32,hspace=.55)
    counts=[]
    for q in range(1,6):
        ax=fig.add_subplot(facets[(q-1)//3,(q-1)%3])
        sub=districts.loc[districts.quintile==q]
        counts.append(len(sub))
        for key,color in [('unc',GREY),('bcmr',GREEN)]:
            xx,yy,marks=recovery_curve(sub[f'lag_{key}'],sub[f'lag_{key}_censored'])
            ax.step(xx,yy,where='post',color=color,lw=.9)
            if marks:
                mx,my=np.asarray(marks).T
                ax.plot(mx,my,ls='',marker='+',ms=4,mew=.8,color=color,clip_on=False)
                assert q==2 and np.isclose(yy[-1],1/len(sub))
        ax.set(xlim=(0,80),ylim=(0,1.03),xticks=[0,40,80],yticks=[0,.5,1])
        ax.set_title(f'Q{q}  (n = {len(sub)})',fontsize=6.3,loc='left',pad=4)
        if q==2:
            ax.text(.35,.65,'Both strategies\ncensored',transform=ax.transAxes,
                    fontsize=5.5,color=GREY,ha='left',va='center',linespacing=1.2)
        ax.tick_params(labelsize=5.8,pad=2)
        if (q-1)%3:ax.tick_params(labelleft=False)
    key=fig.add_subplot(facets[1,2]);key.axis('off')
    key.legend(handles=[Line2D([],[],color=GREY,lw=.9,label='Uncontrolled'),
                        Line2D([],[],color=GREEN,lw=.9,label='BCMR'),
                        Line2D([],[],color=GREY,ls='',marker='+',ms=4,mew=.8,label='Right-censored')],
               loc='center left',frameon=False,fontsize=5.8,handlelength=1.5,
               borderpad=0,labelspacing=.8,handletextpad=.4)
    fig.text(.463,.315,'Fraction not yet recovered',ha='center',va='center',rotation=90,fontsize=6.5)
    fig.text(.745,.055,'Time since district minimum (h)',ha='center',fontsize=6.5)
    assert sum(counts)==59
    save(fig,'Fig4')

@plt.rc_context(EDITORIAL_STYLE)
def fig5():
    eq=read('equity_quintiles_lorenz.csv'); par=read('intervention_pareto.csv'); syn=read('sponge_bcmr_synergy.csv')
    fig=plt.figure(figsize=(180*MM,140*MM))
    gs=fig.add_gridspec(2,2,left=.087,right=.925,bottom=.095,top=.90,wspace=.35,hspace=.38)
    ga=gs[0,0].subgridspec(2,1,hspace=.18)
    a1=fig.add_subplot(ga[0]);a2=fig.add_subplot(ga[1],sharex=a1)
    editorial_panel(a1,'a','Recovery trajectories')
    for s in STRATEGIES:
        sub=eq[eq.strategy==s]
        for ax,col in [(a1,'x_mean'),(a2,'m_Q1')]:
            stride=max(1,int(round(12/np.median(np.diff(sub.t)))))
            ax.plot(sub.t,sub[col],color=COLORS[s],ls=STYLES[s],lw=1 if s=='BCMR' else .8,marker=MARKERS[s],markevery=(STRATEGIES.index(s)*stride//8,stride),ms=1.8,mew=.3)
    a1.set(ylabel='Mean functionality',ylim=(0,1.04),xlim=(0,96),yticks=[0,.5,1]);a1.tick_params(labelbottom=False)
    a2.set(xlabel='Time (h)',ylabel='Q1 accessibility',ylim=(0,1.04),yticks=[0,.5,1],xticks=[0,24,48,72,96])
    a2.axhline(.45,color=GREY,lw=.55,ls=':')
    b=fig.add_subplot(gs[0,1]);editorial_panel(b,'b','Accessibility and loading')
    b.add_patch(Rectangle((.45,.75),.56,.4,facecolor='#EEF3F1',edgecolor='none'))
    b.axvline(.45,color=GREY,lw=.55,ls=':');b.axhline(1.15,color=GREY,lw=.55,ls=':')
    for s in ['Uncontrolled','Degree-Centrality Grey','BCMR']:
        sub=eq[eq.strategy==s]
        stride=max(1,int(round(12/np.median(np.diff(sub.t)))))
        b.plot(sub.m_Q1,sub.ov_max,color=COLORS[s],ls=STYLES[s],lw=.95,marker=MARKERS[s],markevery=(STRATEGIES.index(s)*stride//8,stride),ms=2,mew=.3)
        b.scatter([sub.m_Q1.iloc[-1]],[sub.ov_max.iloc[-1]],c=COLORS[s],s=11,zorder=4)
    b.text(.98,1.08,'Target region',ha='right',color=GREEN,fontsize=6)
    b.set(xlabel='Q1 accessibility',ylabel='Maximum corridor load ratio',xlim=(0,1.02),ylim=(.75,2.2))
    gc=gs[1,0].subgridspec(2,1,hspace=.20,height_ratios=[1,1])
    c1=fig.add_subplot(gc[0]);c2=fig.add_subplot(gc[1],sharex=c1)
    editorial_panel(c1,'c','Dispatch-budget response')
    for s in STRATEGIES[1:]:
        sub=par[par.strategy==s].sort_values('budget_U')
        for ax,col in [(c1,'loss_reduction_pct'),(c2,'RDG')]:
            ax.plot(sub.budget_U,sub[col],color=COLORS[s],ls=STYLES[s],marker=MARKERS[s],ms=2.5,lw=.9,mew=.3)
    c1.set(ylabel='Loss reduction (%)',ylim=(0,30),yticks=[0,10,20,30]);c1.tick_params(labelbottom=False)
    c2.set(xlabel=r'Dispatch budget $U_{\max}$',ylabel='RDG',xlim=(.45,3.35),ylim=(.12,.18),xticks=[.6,1.1,1.6,2.4,3.2],yticks=[.12,.14,.16,.18])
    c2.axhline(float(par.loc[par.strategy=='Uncontrolled','RDG'].iloc[0]),color=GREY,ls='--',lw=.55)
    d=fig.add_subplot(gs[1,1]);editorial_panel(d,'d','Joint sponge and dispatch intervention')
    piv=syn.pivot(index='f_nbs',columns='budget_U',values='resilience_loss')
    loss_map=matplotlib.colors.LinearSegmentedColormap.from_list('loss_burgundy',['#F6F0EF','#DBA9AD','#AF4A59','#722036','#3B1022'])
    im=d.imshow(piv,origin='lower',aspect='auto',cmap=loss_map,vmin=.13,vmax=.26,interpolation='none')
    d.set(xticks=range(len(piv.columns)),xticklabels=[f'{v:g}' for v in piv.columns],
          yticks=range(len(piv.index)),yticklabels=[f'{v:.2f}' for v in piv.index],
          xlabel=r'Dispatch budget $U_{\max}$',ylabel=r'Sponge fraction $f_{\mathrm{NbS}}$')
    d.set_xticks(np.arange(-.5,len(piv.columns),1),minor=True);d.set_yticks(np.arange(-.5,len(piv.index),1),minor=True)
    d.grid(which='minor',color='white',lw=.5);d.tick_params(which='minor',bottom=False,left=False)
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            v=piv.iloc[i,j];d.text(j,i,f'{v:.3f}',ha='center',va='center',fontsize=6.3,color='white' if v>.185 else '#371421')
    cb=fig.colorbar(im,ax=d,fraction=.035,pad=.035,ticks=[.14,.18,.22,.26]);cb.set_label('Resilience loss');cb.outline.set_linewidth(.4)
    handles=legend_handles()
    for h in handles:h.set_linewidth(.9);h.set_markersize(2.5)
    fig.legend(handles=handles,loc='upper center',bbox_to_anchor=(.52,.985),
               ncol=5,frameon=False,columnspacing=1.25,handlelength=1.6)
    save(fig,'Fig5')

def fig6():
    from redraw_fig6_results import fig6 as composite_fig6
    composite_fig6()

@plt.rc_context(EDITORIAL_STYLE)
def ed1():
    df=read('ablation_sensitivity.csv')
    ab=df[df.type=='ablation'];low=df[df.type=='sensitivity_low'].set_index('factor');high=df[df.type=='sensitivity_high'].set_index('factor')
    fig=plt.figure(figsize=(180*MM,72*MM))
    gs=fig.add_gridspec(1,2,left=.205,right=.975,bottom=.19,top=.87,wspace=.67,width_ratios=[1.1,1])
    a=fig.add_subplot(gs[0]);editorial_panel(a,'a','Model comparisons')
    labels=['Full model + BCMR','Hyperdegree priority','No higher-order term','No overload damage','No sponge saturation','Uncontrolled model']
    for i,(_,r) in enumerate(ab.iterrows()):
        a.plot([0,r.resilience_loss],[i,i],color=GREEN if i==0 else GREY,lw=.65)
        a.scatter(r.resilience_loss,i,color=GREEN if i==0 else GREY,s=12,zorder=3)
        a.text(r.resilience_loss+.012,i,f'{r.resilience_loss:.3f}',va='center',fontsize=6)
    a.set(yticks=range(len(ab)),yticklabels=labels,xlabel='Resilience loss',xlim=(0,.39),ylim=(5.7,-.7))
    a.tick_params(axis='y',length=0,pad=5)
    a.spines['left'].set_visible(False)
    b=fig.add_subplot(gs[1]);editorial_panel(b,'b','Local parameter sensitivity')
    y=np.arange(len(low))
    for values,offset,color,marker,label in [(low.delta_pct,-.13,BLUE,'o','−25%'),(high.loc[low.index,'delta_pct'],.13,ORANGE,'s','+25%')]:
        b.hlines(y+offset,0,values,color=color,lw=.65)
        b.scatter(values,y+offset,color=color,marker=marker,s=10,label=label,zorder=3)
    b.axvline(0,color=GREY,lw=.5)
    b.set(yticks=y,yticklabels=[r'$\lambda_2$',r'$\alpha_{FH}$',r'$\alpha_E$',r'$\gamma_{\mathrm{ov}}$',r'$\theta_{\mathrm{HO}}$',r'$\eta_{\mathrm{detour}}$'],
          xlabel='Loss change (%)',ylim=(5.7,-.7),xlim=(-35,70))
    b.legend(frameon=False,ncol=2,loc='lower right',bbox_to_anchor=(1,-.01),columnspacing=.8,handletextpad=.25)
    save(fig,'ED1')

@plt.rc_context(EDITORIAL_STYLE)
def ed2():
    sys.path.insert(0,str(ROOT/'source_model'))
    from empirical_urban_data import build_36_empirical_cities
    cities,_=build_36_empirical_cities(); by_name={c.name:c for c in cities}
    stored=read('dimension_reduction_36cities.csv').set_index('city_name')
    fig=plt.figure(figsize=(180*MM,86*MM))
    gs=fig.add_gridspec(2,4,left=.075,right=.98,bottom=.18,top=.86,hspace=.34,wspace=.32,height_ratios=[1.15,1])
    for j,(name,arch,color) in enumerate(zip(['Tokyo','Paris','New York City','Houston'],ARCH_SHORT,ARCH_COLORS)):
        city=by_name[name]
        assert abs(city.beta2-float(stored.loc[name,'beta2']))<1e-9, 'Seeded topology no longer matches archive'
        a=fig.add_subplot(gs[0,j]);b=fig.add_subplot(gs[1,j])
        ij=np.transpose(np.nonzero(np.triu(city.A,1)>0))
        a.add_collection(LineCollection(city.coords[ij],colors='#84919D',linewidths=.35,zorder=1))
        a.scatter(city.coords[:,0],city.coords[:,1],s=6,color=color,linewidths=0,zorder=2)
        a.set(xlim=(-1.1,1.1),ylim=(-1.1,1.1),xticks=[],yticks=[]);a.set_aspect('equal')
        for spine in a.spines.values():spine.set_visible(False)
        a.set_title(f'{arch}\n{name}',fontsize=6.3,pad=5,linespacing=1.4)
        if j==0:editorial_panel(a,'a');editorial_panel(b,'b')
        b.hist(city.hyper_deg,bins=8,color=color,edgecolor='white',lw=.35)
        b.set(ylabel='Node count' if j==0 else '')
        b.locator_params(axis='x',nbins=3)
        b.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(nbins=4,integer=True))
    fig.text(.53,.045,r'Weighted hyper-degree $q_i$',ha='center',va='bottom',fontsize=6.5)
    save(fig,'ED2')

CAPTIONS = {'Fig4': 'Simulated accessibility dynamics and recovery inequality across 59 illustrative New York community '
         'districts. a,b, Income-quintile mean accessibility over the 96 h simulation under uncontrolled forcing '
         '(a) and BCMR dispatch with budget 1.6 (b). Q1–Q5 denote increasing income quintiles. The two heatmaps '
         'use the same fixed 0–1 colour scale; darker green denotes higher accessibility. Each row shows the '
         'recomputed quintile mean at the original 0.125 h output intervals, without temporal smoothing or '
         'interpolation between quintiles. These are group means, not individual-district trajectories. c, Lorenz '
         'curves of district accessibility deprivation, defined as one minus trapezoidal time-average '
         'accessibility over 16–96 h. Districts are equally weighted; RDG is 0.148, 0.163 and 0.135 for '
         'uncontrolled, degree-first and BCMR scenarios, respectively. d, Descriptive Kaplan–Meier product-limit '
         'curves for the fraction of districts not yet recovered within each income quintile, comparing '
         "uncontrolled and BCMR scenarios; n denotes the number of districts in that quintile. Each district's "
         'clock begins at its own minimum accessibility, and recovery is the first subsequent crossing of '
         'accessibility 0.75. QN14 (Q2) did not recover by simulation hour 96 and is right-censored at 72.375 h '
         'after its minimum under uncontrolled forcing and 72.0 h under BCMR. Both strategies therefore have one '
         'right-censored district. Plus signs mark these nearly coincident censoring times; each curve ends at '
         'its last observed event or censoring time. All other districts recovered. The curves summarize '
         'deterministic model scenarios; they are not inferred population survival probabilities, and no '
         'confidence intervals, smoothing or extrapolated tails are shown. All results are simulated rather than '
         'observed recovery records.',
 'Fig5': 'Intervention response over time and joint sponge–dispatch effects in the illustrative 59-district '
         'network. a, Mean lifeline functionality for the five strategies across all 769 output times from 0 to '
         '96 h at 0.125 h intervals. Each row is a network mean, not an individual-district trajectory. '
         'Intervention strategies use dispatch budget 1.6; the uncontrolled reference uses zero. The fixed colour '
         'scale spans 0–1. b, Chronological paths of Q1 mean accessibility against the instantaneous maximum '
         'district corridor-load ratio, shown separately for uncontrolled, degree-first and BCMR strategies on '
         'identical axes. Segment colours encode simulation time; thin segments connect adjacent original samples '
         'without smoothing. Open circles mark initial states and filled squares final states; arrowheads '
         'indicate forward time at selected positions. Dotted boundaries denote accessibility 0.45 and load ratio '
         '1.15. The pale rectangle is the diagnostic target region, not a verified invariant set. All three paths '
         'violate at least one target during the event. The instantaneous maximum shown here is distinct from the '
         'post-22 h 98th-percentile summary in Table 2. c, Q1 accessibility difference between each intervention '
         'strategy and the uncontrolled reference at the same output time. Differences are non-negative in these '
         'simulations; the sequential scale begins at zero and reports absolute accessibility gains, not '
         'percentages. d, Raw resilience loss for each of the 20 tested sponge-fraction and dispatch-budget '
         'combinations, using the original five-by-four grid. Darker burgundy denotes larger loss. Every '
         'displayed cell or time sample comes directly from a recomputed output; no smoothing, fitted surface or '
         'uncertainty interval is implied.',
 'ED1': 'Model-comparison atlas and local one-at-a-time parameter sensitivity. a, Four raw metrics for the six '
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
    assert len(read('nyc_59cd_spatiotemporal.csv'))==59
    for fun in [fig4,fig5,fig6,ed1,ed2]:fun()
    from redraw_fig6_results import CAPTION as FIG6_CAPTION
    CAPTIONS['Fig6'] = FIG6_CAPTION
    (ROOT/'scripts'/'figure_captions_4_6_ed.json').write_text(json.dumps(CAPTIONS,indent=2),encoding='utf-8')
