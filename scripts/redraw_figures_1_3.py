from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Polygon, PathPatch
from matplotlib.path import Path as MplPath
from matplotlib.lines import Line2D
from matplotlib.colors import ListedColormap, LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'source_model' / 'data'
OUT = ROOT / 'figures'
sys.path.insert(0, str(ROOT / 'source_model'))
from host_urm_core import ModelParams
P = ModelParams()
BLUE, ORANGE, GREEN, PURPLE, GREY = '#123B5D', '#A3293D', '#006B61', '#5C3B7A', '#444C55'
HEATMAP = LinearSegmentedColormap.from_list('risk', ['#F1EDEA','#DDBCB8','#BE6A72','#9D273E','#54213B'])
FUNCTION_CMAP = LinearSegmentedColormap.from_list('functionality', ['#CDDADF','#AAC7C8','#5B9F9B','#16766D','#004B48'])
ARCH = ['Polycentric Rail-Dense', 'Monocentric Radial', 'Fragmented Coastal-Delta', 'Sprawling Auto-Grid']
SHORT = ['Polycentric', 'Monocentric', 'Coastal-delta', 'Auto-grid']
COLORS = [GREEN, BLUE, ORANGE, PURPLE]
MARKERS = ['o', 's', '^', 'D']
MM = 1 / 25.4
plt.rcParams.update({
    'font.family':'sans-serif', 'font.sans-serif':['Arial', 'DejaVu Sans'],
    'font.size':6.5, 'axes.labelsize':6.7, 'xtick.labelsize':6.3, 'ytick.labelsize':6.3,
    'legend.fontsize':6.4, 'axes.titlesize':6.7, 'axes.linewidth':0.6,
    'axes.spines.top':False, 'axes.spines.right':False,
    'xtick.major.width':0.6, 'ytick.major.width':0.6,
    'xtick.major.size':2.5, 'ytick.major.size':2.5,
    'pdf.fonttype':42, 'ps.fonttype':42, 'svg.fonttype':'none',
    'lines.linewidth':1.0, 'figure.facecolor':'white', 'axes.facecolor':'white',
    'legend.frameon':False, 'savefig.facecolor':'white', 'mathtext.fontset':'dejavusans'
})

def read(name):
    return pd.read_csv(DATA / name)

def label(ax, s, x=-0.17, y=1.07):
    ax.text(x, y, s, transform=ax.transAxes, fontsize=8, fontweight='bold', va='top', ha='left')

def tidy(ax, axis='y'):
    ax.set_axisbelow(True)
    ax.grid(axis=axis, color='#D9DEE2', linewidth=0.28)

def save(fig, name):
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / (name + '.pdf'))
    fig.savefig(OUT / (name + '.svg'))
    fig.savefig(OUT / (name + '.png'), dpi=400)
    plt.close(fig)

def edges(values):
    a = np.array(values)
    d = np.diff(a) / 2
    return np.r_[a[0]-d[0], a[:-1]+d, a[-1]+d[-1]]

def main():
    df = read('dimension_reduction_36cities.csv')
    phases = read('cusp_2d_surface.csv')
    hyst = read('phase_diagram_hysteresis.csv')
    eq = read('equity_quintiles_lorenz.csv')
    summary = json.loads((DATA/'summary_metrics.json').read_text())
    assert len(df) == 36 and df.city_name.nunique() == 36
    assert np.isfinite(df[['x_full_eff','x_2d_analytical']]).all().all()
    assert np.allclose(abs(df.x_full_eff-df.x_2d_analytical), df.abs_err)
    assert len(phases) == phases.beta1.nunique()*phases.beta2.nunique()

    fig = plt.figure(figsize=(180*MM, 140*MM))
    from draw_mechanism import draw_mechanism
    ax=fig.add_axes([.055,.57,.91,.385]); draw_mechanism(ax)

    ax=fig.add_axes([.105,.335,.215,.125]);label(ax,'b',x=-.32,y=1.22)
    b=np.linspace(0,1,160)
    ax.plot(b,np.exp(-P.alpha_E*b),color=BLUE,lw=1.0,label='Flood')
    ax.plot(b,(1+P.alpha_H*.8+P.alpha_FH*.8)*np.exp(-P.alpha_E*b),color=ORANGE,lw=1.0,ls='--',label='Flood + heat')
    ax.set(xlim=(0,1),ylim=(0,2.05),xlabel=r'Sponge state $b_i$',ylabel=r'$\sigma_i/\sigma_0$')
    ax.set_xticks([0,.5,1]);ax.set_yticks([0,1,2]);ax.legend(loc='upper right',handlelength=1.5,fontsize=6.4,borderaxespad=.1,labelspacing=.2)
    ax=fig.add_axes([.105,.115,.215,.125]); r=np.linspace(.5,2.2,170)
    ax.plot(r,np.minimum(1.25,np.maximum(r-1,0)**2),color=BLUE,lw=1.0)
    ax.axvline(P.load_limit_ratio,color=ORANGE,ls='--',lw=1.05)
    ax.text(1.22,1.02,'1.15 reference',fontsize=6.4,color=ORANGE)
    ax.set(xlim=(.5,2.2),ylim=(0,1.35),xlabel=r'Load ratio $L_i/(C_i x_i+\delta)$',ylabel=r'$\Psi_{\mathrm{ov}}$')
    ax.set_xticks([.5,1,1.5,2]);ax.set_yticks([0,.5,1])
    ax=fig.add_axes([.43,.115,.215,.345]);label(ax,'c',x=-.32,y=1.08)
    pivot=phases.pivot(index='beta2',columns='beta1',values='bistable_gap')
    mesh=ax.pcolormesh(edges(pivot.columns),edges(pivot.index),pivot.values,cmap=HEATMAP,vmin=0,vmax=.8,shading='flat',rasterized=False)
    ax.set(xlabel=r'Pairwise connectivity $\beta_1$',ylabel=r'Co-exposure $\beta_2$')
    cbax=fig.add_axes([.43,.505,.215,.014]);cb=fig.colorbar(mesh,cax=cbax,orientation='horizontal',ticks=[0,.4,.8]);cb.set_label(r'Initial-state gap $\Delta x^*$',labelpad=2);cb.ax.xaxis.set_label_position('top');cb.ax.tick_params(labelsize=7);cb.outline.set_linewidth(.7)
    ax=fig.add_axes([.765,.115,.215,.345]);label(ax,'d',x=-.32,y=1.08);tidy(ax)
    for strategy,c,ls in [('Uncontrolled',GREY,'--'),('BCMR',GREEN,'-')]:
        d=eq[eq.strategy==strategy];ax.plot(d.t,d.x_mean,color=c,ls=ls,label=strategy,lw=1.1)
    ax.set(xlim=(0,96),ylim=(0,1.04),xlabel='Time (h)',ylabel=r'Mean functionality $\bar{x}$')
    ax.set_xticks([0,24,48,72,96]);ax.set_yticks([0,.25,.5,.75,1]);ax.legend(loc='lower right',fontsize=6.4,handlelength=1.6)
    save(fig,'Fig1')

    if (ROOT/'scripts'/'redraw_fig2_atlas.py').exists():
        from redraw_fig2_atlas import main as redraw_fig2
        redraw_fig2()

    districts=read('nyc_59cd_spatiotemporal.csv')
    hazards=read('compound_hazard_matrix.csv')
    archetypes=read('archetype_36cities_results.csv')
    warning=read('early_warning_sscsdi.csv')
    assert len(districts)==59 and districts.cd_code.nunique()==59
    fig=plt.figure(figsize=(180*MM,148*MM))
    gs=fig.add_gridspec(2,2,left=.105,right=.935,bottom=.085,top=.95,wspace=.36,hspace=.37,height_ratios=[1.05,1.13])
    
    geo=json.loads((ROOT/'source_audit'/'nyc_community_districts.geojson').read_text(encoding='utf8'))
    assert {f['properties']['cd_code'] for f in geo['features']}==set(districts.cd_code)
    sub=gs[0,0].subgridspec(3,2,height_ratios=[1,1,.075],hspace=.08,wspace=.04)
    norm=plt.Normalize(0,1)
    for j,t in enumerate([6,14,26,42]):
        ax=fig.add_subplot(sub[j//2,j%2]);values=districts.set_index('cd_code')[f'x_t{t}']
        for feature in geo['features']:
            value=float(values.loc[feature['properties']['cd_code']])
            polygons=feature['geometry']['coordinates'] if feature['geometry']['type']=='MultiPolygon' else [feature['geometry']['coordinates']]
            for rings in polygons:
                verts=[];codes=[]
                for ring in rings:
                    pts=np.asarray(ring)[:,:2]
                    verts.extend(pts);codes.extend([MplPath.MOVETO]+[MplPath.LINETO]*(len(pts)-2)+[MplPath.CLOSEPOLY])
                ax.add_patch(PathPatch(MplPath(verts,codes),facecolor=FUNCTION_CMAP(norm(value)),edgecolor='white',linewidth=.25))
        ax.set(xlim=(-74.27,-73.68),ylim=(40.49,40.93));ax.set_aspect(1/np.cos(np.deg2rad(40.7)));ax.axis('off')
        ax.text(.03,.99,f'{t} h',transform=ax.transAxes,ha='left',va='top',fontsize=6.5,fontweight='bold')
        if j==0:
            label(ax,'a',x=-.19,y=1.20)
            lon0,lat0=-73.95,40.505;length=10/(111.32*np.cos(np.deg2rad(lat0)))
            ax.plot([lon0,lon0+length],[lat0,lat0],color='#202020',lw=1.3)
            ax.text(lon0+length/2,lat0+.015,'10 km',ha='center',fontsize=6.5)
    cax=fig.add_subplot(sub[2,:]);cb=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=FUNCTION_CMAP),cax=cax,orientation='horizontal',ticks=[0,.5,1]);cb.set_label(r'Simulated functionality $x_i$',labelpad=2);cb.outline.set_linewidth(.5)

    ax=fig.add_subplot(gs[0,1]);label(ax,'b')
    pivot=hazards.pivot(index='S_heat',columns='S_flood',values='amplification_ratio')
    mesh=ax.pcolormesh(edges(pivot.columns),edges(pivot.index),pivot.values,cmap=HEATMAP,shading='flat',vmin=1,vmax=4.5)
    ax.set(xlabel=r'Flood forcing $S_{\mathrm{flood}}$',ylabel=r'Heat forcing $S_{\mathrm{heat}}$')
    ax.set_xticks([0,.45,.9,1.35]);ax.set_yticks([0,.45,.9,1.35])
    ax.scatter([.82],[.62],marker='o',s=28,facecolors='none',edgecolors='white',linewidth=1.1)
    cb=fig.colorbar(mesh,ax=ax,pad=.03,fraction=.045,ticks=[1,2,3,4]);cb.set_label('Loss amplification',labelpad=3);cb.outline.set_linewidth(.5)

    subc=gs[1,0].subgridspec(2,2,hspace=.42,wspace=.24)
    for i,k in enumerate(ARCH):
        ax=fig.add_subplot(subc[i//2,i%2]);d=archetypes[archetypes.archetype==k]
        for col,colr,style in [('loss_single',BLUE,'-'),('loss_compound',ORANGE,'--')]:
            vals=np.sort(d[col].to_numpy()); xx=np.r_[0,vals,1.0]; yy=np.r_[0,np.arange(1,len(vals)+1)/len(vals),1]
            ax.step(xx,yy,where='post',color=colr,ls=style,lw=1.0)
        ax.set(xlim=(0,1),ylim=(0,1.04),xticks=[0,.5,1],yticks=[0,.5,1])
        ax.set_title(SHORT[i],fontsize=6.5,loc='left',pad=3)
        if i==0:label(ax,'c',x=-.36,y=1.24)
        if i%2==0:ax.set_ylabel('Fraction of scenarios',fontsize=6)
        else:ax.set_yticklabels([])
        if i//2==1:ax.set_xlabel('Resilience loss',fontsize=6.2)
        else:ax.set_xticklabels([])
        if i==0:ax.legend(handles=[Line2D([],[],color=BLUE,lw=1,label='Flood'),Line2D([],[],color=ORANGE,lw=1,ls='--',label='Flood + heat')],loc='lower right',fontsize=5.5,handlelength=1.5,labelspacing=.15,borderpad=.2)

    sub=gs[1,1].subgridspec(2,1,height_ratios=[.45,1],hspace=.13)
    ax=fig.add_subplot(sub[0]);label(ax,'d',y=1.2)
    ax.plot(warning.t,warning.x_mean,color=BLUE)
    ax.axvline(63,color=ORANGE,ls='--',lw=.8)
    ax.set(xlim=(0,120),ylim=(0,1.03),ylabel=r'$\bar{x}$');ax.set_xticklabels([]);ax.set_yticks([0,.5,1])
    ax=fig.add_subplot(sub[1]);tidy(ax)
    for col,c,ls,l in [('ss_csdi',GREEN,'-','SS-CSDI'),('z_ar1',ORANGE,'--','AR(1)'),('z_tvar',BLUE,':','Variance')]:
        ax.plot(warning.t,warning[col],color=c,ls=ls,label=l)
    ax.axhline(2,color=GREY,ls='--',lw=.7);ax.axvline(63,color=ORANGE,ls='--',lw=.8)
    
    ax.set(xlim=(0,120),ylim=(-1.4,12.6),xlabel='Time (h)',ylabel='Warning score')
    ax.set_yticks([0,4,8,12]);ax.legend(loc='upper left',fontsize=6.4,handlelength=1.6)
    ax.text(66,10.4,'Tipping\n63 h',ha='left',va='top',color=ORANGE,fontsize=6.4)
    save(fig,'Fig3')

    captions = {'Fig1': {'title': 'Model structure and simulated dynamical responses.',
              'caption': 'a, Conceptual coupling of ecological buffer state, physical infrastructure and algebraic '
                         'mobility/accessibility. Directed links distinguish ecological buffering, service supply and '
                         'recovery/overload feedback. Spatial arrangements, buildings, service hubs and network edges '
                         'are illustrative. b, Constitutive model functions: normalized damage under flood forcing '
                         '1.0 with heat forcing 0 or 0.8 (top), and capped overload damage as a function of '
                         'regularized load ratio (bottom). The vertical line is the reference ratio 1.15, not '
                         'evidence of controller feasibility. c, Maximum equilibrium difference between initial '
                         'functionality 0.95 and 0.08 in the recomputed reduced-model scan over pairwise and '
                         'higher-order connectivity. For each grid cell, the maximum is taken over flood forcing '
                         '0.54, 0.64, 0.74 and 0.84, with heat forcing 0.35 times flood forcing, sponge fraction 0.30 '
                         'and relaxation time 120 h. Grid cells are shown without smoothing; they do not locate an '
                         'analytical cusp. d, Mean functionality under uncontrolled dynamics and BCMR for the '
                         'illustrative 59-district network, reproduced from the recomputed trajectory table.'},
     'Fig2': {'title': 'A structural atlas links constructed scenarios to model agreement and hysteresis.',
              'caption': 'a, All 36 constructed city-labelled scenarios, grouped by prescribed morphology and ordered '
                         'within each group by increasing higher-order descriptor beta2. IDs retain the original row '
                         'numbers in dimension_reduction_36cities.csv. The three columns show pairwise connectivity '
                         'beta1, higher-order co-exposure beta2 and mean assigned sponge fraction. Cell labels are '
                         'raw values rounded to two decimals. Each column has its own raw-value colour scale; '
                         'identical colour intensity across columns does not imply equal values or units. b, '
                         'Full-model spectrally weighted equilibria and reduced-model equilibria for the same 36 '
                         'cases in exactly the order shown in a. Coloured group bands follow the morphology headings '
                         'in a. Lines connect ordered cases as visual guides, not a continuous response to scenario '
                         'ID. The narrow strip shows signed reduced-minus-full error on a separate diverging scale. '
                         'R2 and RMSE use all 36 unrounded pairs. c, Increasing-stress (solid) and decreasing-stress '
                         '(dashed) sweeps in four model settings; arrows indicate scan direction, and pale shading '
                         'spans the two computed branches. Each branch contains 61 original samples at stress spacing '
                         '0.025. Delta S is the range of sampled stress values at which the branch difference exceeds '
                         '0.12. Connecting segments and shading do not add samples or identify an analytical '
                         'bifurcation boundary. All quantities are dimensionless. City names identify model '
                         'scenarios.'},
     'Fig3': {'title': 'Compound-hazard response and warning signals in illustrative network simulations.',
              'caption': 'a, Simulated lifeline functionality at four times on official New York City Department of '
                         'City Planning community-district boundaries (release 26c; NYC Open Data dataset 5crt-au7u; '
                         'downloaded 3 December 2026). All 59 residential district identifiers match the model table; '
                         'the 12 Joint Interest Areas are excluded. The 2026 boundaries provide geographic context '
                         'and are not asserted to be historical 2021 boundaries. Colours represent model outputs, not '
                         'observed district functionality; deeper teal denotes higher functionality. b, Recomputed 11 '
                         'by 11 grid of compound-loss amplification relative to the sum of isolated flood and heat '
                         'losses. Axis-only values are set to one by the original calculation; the open circle marks '
                         'the nominal scenario forcing (0.82, 0.62). Deeper burgundy denotes greater amplification; '
                         'cells are not interpolated. c, Cumulative distributions of single-flood and compound losses '
                         'across the same nine constructed scenarios per morphology. Step heights are multiples of '
                         'one ninth; no density smoothing or uncertainty estimate is applied. d, Mean functionality '
                         '(top) and simulated warning scores (bottom) in a separate ramp-forcing simulation. The '
                         'horizontal dashed line denotes score 2 and the vertical line the reported tipping time 63 '
                         'h. These are simulated warning signals, not an external forecast validation.'}}
    captions['Fig2'] = json.loads((ROOT/'work/fig2_v4_caption.json').read_text(encoding='utf8'))['Fig2']
    (ROOT/'scripts'/'figure_captions_1_3.json').write_text(json.dumps(captions,indent=2),encoding='utf8')
    print('Wrote Fig1-Fig3: 180 mm PDF/SVG and 400 dpi PNG; data assertions passed.')

if __name__ == '__main__':
    main()
