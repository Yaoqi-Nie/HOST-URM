from pathlib import Path
import argparse
import json
import os
import shutil

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize, TwoSlopeNorm
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'work'
DATA = ROOT / 'source_model' / 'data'
OUT = ROOT / 'figures'
MM = 1 / 25.4
INK = '#242E34'
GREY = '#77838B'
BLUE = '#173E5C'
GREEN = '#006B61'
WINE = '#A3293D'
PURPLE = '#5C3B7A'
ARCH = ['Polycentric Rail-Dense', 'Monocentric Radial',
        'Fragmented Coastal-Delta', 'Sprawling Auto-Grid']
GROUP = ['Polycentric', 'Monocentric', 'Coastal–delta', 'Auto-grid']
GROUP_COLORS = [GREEN, BLUE, WINE, PURPLE]

def style():
    plt.rcParams.update({
        'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'DejaVu Sans'],
        'font.size': 6, 'axes.labelsize': 6, 'axes.titlesize': 6.2,
        'xtick.labelsize': 5.5, 'ytick.labelsize': 5.5, 'legend.fontsize': 5.8,
        'axes.linewidth': .55, 'axes.spines.top': False,
        'axes.spines.right': False, 'xtick.major.width': .5,
        'ytick.major.width': .5, 'xtick.major.size': 2,
        'ytick.major.size': 2, 'xtick.major.pad': 2,
        'ytick.major.pad': 2, 'pdf.fonttype': 42, 'ps.fonttype': 42,
        'svg.fonttype': 'none', 'legend.frameon': False,
        'figure.facecolor': 'white', 'axes.facecolor': 'white',
        'savefig.facecolor': 'white', 'mathtext.fontset': 'dejavusans',
        'text.color': INK, 'axes.labelcolor': INK,
        'xtick.color': INK, 'ytick.color': INK,
    })

def heading(fig, x, y, letter, title):
    fig.text(x, y, letter, fontsize=8, fontweight='bold', va='top', color='black')
    fig.text(x + .026, y - .001, title, fontsize=7, fontweight='bold', va='top')

def _render(publish=True):
    style()
    frame = pd.read_csv(DATA / 'dimension_reduction_36cities.csv')
    hyst = pd.read_csv(DATA / 'phase_diagram_hysteresis.csv')
    summary = json.loads((DATA / 'summary_metrics.json').read_text(encoding='utf8'))
    assert len(frame) == 36 and frame.city_name.nunique() == 36
    frame['source_id'] = np.arange(1, 37)
    
    ordered = pd.concat([
        frame[frame.archetype.eq(group)].sort_values(['beta2', 'source_id'])
        for group in ARCH
    ], ignore_index=True)
    assert sorted(ordered.source_id) == list(range(1, 37))
    assert all(ordered.archetype.value_counts().reindex(ARCH).eq(9))
    error = ordered.x_2d_analytical.to_numpy() - ordered.x_full_eff.to_numpy()
    assert np.allclose(np.abs(error), ordered.abs_err)
    assert np.isfinite(ordered[['beta1', 'beta2', 'mean_f_nbs',
                               'x_full_eff', 'x_2d_analytical']]).all().all()
    fig = plt.figure(figsize=(180 * MM, 158 * MM))

    heading(fig, .022, .973, 'a', 'Structural atlas')
    fig.text(.048, .945, '36 constructed scenarios', fontsize=5.8, color=GREY)
    
    ax = fig.add_axes([.022, .125, .455, .79])
    ax.set(xlim=(0, 1), ylim=(40, 0))
    ax.axis('off')
    cols = [('beta1', r'$\beta_1$', BLUE),
            ('beta2', r'$\beta_2$', WINE),
            ('mean_f_nbs', r'$\bar f_{\mathrm{NbS}}$', GREEN)]
    col_x = [.545, .695, .845]
    cell_w = .14
    maps, norms = {}, {}
    for name, label, color in cols:
        maps[name] = LinearSegmentedColormap.from_list(name, ['#F5F6F5', color])
        norms[name] = Normalize(float(ordered[name].min()), float(ordered[name].max()))
    ax.text(.012, -.40, 'ID', fontsize=5.2, color=GREY, va='bottom')
    ax.text(.100, -.40, 'Scenario label', fontsize=5.2, color=GREY, va='bottom')
    for x, (name, label, _) in zip(col_x, cols):
        ax.text(x + cell_w/2, -.40, label, fontsize=6.6, ha='center', va='bottom')
    row = 0
    for gi, (group, label, group_color) in enumerate(zip(ARCH, GROUP, GROUP_COLORS)):
        ax.text(.012, row + .55, label, fontsize=6.0, fontweight='bold',
                color=group_color, va='center')
        ax.plot([.31, .985], [row + .56, row + .56], color=group_color, lw=.45, alpha=.5)
        row += 1
        d = ordered[ordered.archetype.eq(group)]
        for _, rec in d.iterrows():
            y = row + .50
            label = rec.city_name
            ax.text(.012, y, f'{int(rec.source_id):02}', fontsize=5.2, color=GREY, va='center')
            ax.text(.100, y, label, fontsize=5.45, color=INK, va='center')
            for x, (name, _, _) in zip(col_x, cols):
                v = float(rec[name]); norm = float(norms[name](v))
                ax.add_patch(Rectangle((x, row+.07), cell_w, .86,
                                      facecolor=maps[name](norm), edgecolor='none'))
                ax.text(x + cell_w/2, y, f'{v:.2f}', ha='center', va='center',
                        color='white' if norm > .54 else INK, fontsize=5.25)
            row += 1

    for x, (name, label, _) in zip(col_x, cols):
        cax = fig.add_axes([.026 + .455*x, .087, .455*cell_w-.008, .011])
        lo, hi = norms[name].vmin, norms[name].vmax
        cb = fig.colorbar(plt.cm.ScalarMappable(norm=norms[name], cmap=maps[name]),
                          cax=cax, orientation='horizontal', ticks=[lo, hi])
        cb.ax.set_xticklabels([f'{lo:.2f}', f'{hi:.2f}'])
        cb.ax.get_xticklabels()[0].set_ha('left')
        cb.ax.get_xticklabels()[-1].set_ha('right')
        cb.ax.tick_params(labelsize=5, length=1.7, pad=1.7)
        cb.outline.set_visible(False)
    fig.text(.022, .090, 'Raw scale\nfor each column', fontsize=5.4, color=GREY, va='top')
    fig.text(.022, .044, 'Rows: morphology, then increasing '+r'$\beta_2$'+'.',
             fontsize=5.4, color=GREY)
    fig.text(.022, .025, 'IDs retain input-table row numbers; names label model scenarios.',
             fontsize=5.2, color=GREY)

    heading(fig, .535, .973, 'b', 'Matched model responses')
    score = summary['dimension_reduction']
    fig.text(.562, .945, rf'$R^2={score["r2"]:.3f}$   RMSE = {score["rmse"]:.3f}',
             fontsize=6.2)
    response_cmap = LinearSegmentedColormap.from_list('response', ['#F4F5EF', '#7BA9A0', '#004C43'])
    err_cmap = LinearSegmentedColormap.from_list('signed_error', [BLUE, '#F7F7F5', WINE])
    err_norm = TwoSlopeNorm(vmin=-.06, vcenter=0, vmax=.06)
    for gi, (group, name, color) in enumerate(zip(ARCH, GROUP, GROUP_COLORS)):
        block = ordered[ordered.archetype.eq(group)]
        y = .855 - gi * .073
        fig.text(.562, y+.046, name, color=color, fontsize=5.7, fontweight='bold')
        ax = fig.add_axes([.629, y, .348, .037])
        values = np.vstack([block.x_full_eff, block.x_2d_analytical])
        ax.imshow(values, aspect='auto', cmap=response_cmap, vmin=0, vmax=1, interpolation='none')
        ax.set(yticks=[0,1], yticklabels=['Full','Reduced'], xticks=[])
        ax.tick_params(axis='y', length=0, labelsize=5.1, pad=3)
        ax.set_xticks(np.arange(-.5,9,1),minor=True)
        ax.set_yticks([.5],minor=True)
        ax.grid(which='minor',color='white',lw=.6)
        ax.tick_params(which='minor',bottom=False,left=False)
        for spine in ax.spines.values(): spine.set_visible(False)
        ea=fig.add_axes([.629,y-.012,.348,.008])
        ea.imshow((block.x_2d_analytical-block.x_full_eff).to_numpy()[None,:],
                  aspect='auto',cmap=err_cmap,norm=err_norm,interpolation='none')
        ea.set(yticks=[],xticks=np.arange(9))
        ea.set_xticklabels([f'{n:02}' for n in block.source_id],fontsize=4.8)
        ea.tick_params(length=0,pad=1)
        ea.text(-.025,.5,r'$\epsilon$',transform=ea.transAxes,ha='right',va='center',fontsize=5.2)
        for spine in ea.spines.values(): spine.set_visible(False)
    for x,w,cmap,norm,ticks,title in [
        (.575,.165,response_cmap,Normalize(0,1),[0,.5,1],r'Equilibrium $x^*$'),
        (.805,.172,err_cmap,err_norm,[-.06,0,.06],r'Error $\epsilon$ (2D minus full)')]:
        cax=fig.add_axes([x,.580,w,.009])
        cb=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=cmap),cax=cax,
                        orientation='horizontal',ticks=ticks)
        cb.outline.set_visible(False)
        cb.ax.tick_params(labelsize=4.8,length=1.4,pad=1)
        fig.text(x,.596,title,fontsize=5.4)

    heading(fig, .535, .556, 'c', 'Mechanisms of hysteresis')
    scenes = ['Dyadic Baseline (lambda2=0)',
              'HOST-URM (Low Sponge, beta2=3.6)',
              'HOST-URM (High Co-Exposure, beta2=5.2)',
              'HOST-URM + Sponge Decoupling (f_NbS=0.65)']
    names = ['Pairwise baseline', r'Higher order: $\beta_2=3.6$',
             r'Higher order: $\beta_2=5.2$', 'Sponge decoupling']
    colors=[BLUE,PURPLE,WINE,GREEN]
    short=['Pairwise',r'HO: $\beta_2=3.6$',r'HO: $\beta_2=5.2$','Sponge']
    ax=fig.add_axes([.595,.105,.382,.225])
    gaps=[]
    for scene,name,color in zip(scenes,short,colors):
        d=hyst[hyst.scenario.eq(scene)].sort_values('S_flood')
        assert len(d)==61 and d.S_flood.nunique()==61
        ax.fill_between(d.S_flood,d.x_forward,d.x_backward,color=color,alpha=.15,lw=0)
        ax.plot(d.S_flood,d.x_forward,color=color,lw=1.1,label=name)
        ax.plot(d.S_flood,d.x_backward,color=color,lw=.9,ls=(0,(3,1.7)))
        gaps.append(abs(d.x_forward.to_numpy()-d.x_backward.to_numpy()))
    ax.set(xlim=(0,1.57),ylim=(-.02,1.04),xticks=[0,.5,1,1.5],yticks=[0,.5,1],
           xlabel=r'Flood forcing $S_{\mathrm{flood}}$',ylabel=r'Equilibrium $x^*$')
    ax.legend(loc='upper right',fontsize=5.2,handlelength=1.3,labelspacing=.3)
    ax.annotate('',xy=(.30,.08),xytext=(.10,.08),xycoords='axes fraction',
                arrowprops={'arrowstyle':'->','color':INK,'lw':.7,'mutation_scale':6})
    ax.annotate('',xy=(.10,.15),xytext=(.30,.15),xycoords='axes fraction',
                arrowprops={'arrowstyle':'->','color':INK,'lw':.7,'linestyle':'--','mutation_scale':6})
    ga=fig.add_axes([.595,.375,.382,.088])
    gapmap=LinearSegmentedColormap.from_list('branch_gap',['#F6F3EF','#C88790','#78243D'])
    gapim=ga.imshow(np.array(gaps),aspect='auto',cmap=gapmap,vmin=0,vmax=1,
                   interpolation='none',extent=(.0375,1.5625,3.5,-.5))
    ga.set(xlim=(0,1.57),yticks=range(4),yticklabels=short,xticks=[0,.5,1,1.5])
    ga.tick_params(axis='y',length=0,labelsize=5.0,pad=3)
    ga.tick_params(axis='x',length=0,labelbottom=False)
    ga.hlines([.5,1.5,2.5],0,1.55,color='white',lw=.6)
    for tick,color in zip(ga.get_yticklabels(),colors): tick.set_color(color)
    for sp in ga.spines.values():sp.set_visible(False)
    for i,scene in enumerate(scenes):
        ga.text(1.50,i,rf'$\Delta S={summary["hysteresis_widths"][scene]:.2f}$',
                ha='right',va='center',fontsize=4.9,color=INK)
    fig.text(.595,.476,'Branch separation '+r'$|x^*_{\uparrow}-x^*_{\downarrow}|$',fontsize=5.5)
    ca=fig.add_axes([.840,.478,.137,.008])
    cb=fig.colorbar(gapim,cax=ca,orientation='horizontal',ticks=[0,.5,1])
    cb.ax.xaxis.set_ticks_position('top');cb.ax.tick_params(labelsize=4.7,length=1.5,pad=1)
    cb.outline.set_visible(False)
    fig.legend(handles=[Line2D([],[],color=INK,lw=.9,label='Increasing stress'),
                        Line2D([],[],color=INK,lw=.9,ls=(0,(3,1.7)),label='Decreasing stress')],
               loc='center',bbox_to_anchor=(.768,.521),ncol=2,
               handlelength=1.8,columnspacing=1.1,fontsize=5.3)

    title = 'A structural atlas links constructed scenarios to model agreement and hysteresis.'
    caption = (
        'a, All 36 constructed city-labelled scenarios, grouped by prescribed morphology '
        'and ordered within each group by increasing higher-order descriptor beta2. '
        'IDs retain the original row numbers in dimension_reduction_36cities.csv. '
        'The three columns show pairwise connectivity beta1, higher-order co-exposure beta2 '
        'and mean assigned sponge fraction. Cell labels are raw values rounded to two decimals. '
        'Each column has its own raw-value colour scale; identical colour intensity across '
        'columns does not imply equal values or units. b, Full-model spectrally weighted '
        'equilibria and reduced-model equilibria for the same 36 cases in exactly the order '
        'shown in a. Within each morphology, paired rows show full and reduced equilibria on '
        'one common 0 to 1 colour scale. IDs identify the corresponding input rows. Narrow '
        'strips show signed reduced-minus-full error on a separate diverging scale. '
        'R2 and RMSE use all 36 unrounded pairs. c, Increasing-stress (solid) and '
        'decreasing-stress (dashed) sweeps overlaid for four model settings; the aligned '
        'upper matrix shows absolute branch separation at each sampled stress. Arrows indicate scan '
        'direction, and pale shading spans the two computed branches. Each branch contains '
        '61 original samples at stress spacing 0.025. Delta S is the range of sampled '
        'stress values at which the branch difference exceeds 0.12. Connecting segments '
        'and shading do not add samples or identify an analytical bifurcation boundary. '
        'All quantities are dimensionless. City names identify model scenarios.'
    )
    tmp = WORK / 'fig2_v4'
    tmp.mkdir(parents=True, exist_ok=True)
    for ext in ('pdf', 'svg', 'png'):
        fig.savefig(tmp / f'Fig2.{ext}', dpi=450 if ext == 'png' else None)
    plt.close(fig)
    (WORK / 'fig2_v4_caption.json').write_text(
        json.dumps({'Fig2': {'title': title, 'caption': caption}}, indent=2), encoding='utf8')
    if publish:
        backup = WORK / 'fig2_v3'
        backup.mkdir(parents=True, exist_ok=True)
        for ext in ('pdf', 'svg', 'png'):
            current = OUT / f'Fig2.{ext}'
            if current.exists() and not (backup / current.name).exists():
                shutil.copy2(current, backup / current.name)
        for ext in ('pdf', 'svg', 'png'):
            current = OUT / f'Fig2.{ext}'
            staged = OUT / f'.Fig2.v4.{ext}'
            shutil.copy2(tmp / f'Fig2.{ext}', staged)
            os.replace(staged, current)
    print(f'Fig2 atlas: 36 scenarios, 4 x 61-point sweeps; publish={publish}')
    return {'preview': str(tmp/'Fig2.png'), 'published': publish}

def main(publish=True):
    
    with plt.rc_context():
        return _render(publish=publish)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview', action='store_true')
    main(publish=not parser.parse_args().preview)
