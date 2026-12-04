from pathlib import Path
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import redraw_figures_4_6_ed as base

CAPTION = ('Intervention response over time and joint sponge–dispatch effects in the illustrative 59-district network. a, '
 'Mean lifeline functionality for the five strategies across all 769 output times from 0 to 96 h at 0.125 h '
 'intervals. Each row is a network mean, not an individual-district trajectory. Intervention strategies use '
 'dispatch budget 1.6; the uncontrolled reference uses zero. The fixed colour scale spans 0–1. b, Chronological '
 'paths of Q1 mean accessibility against the instantaneous maximum district corridor-load ratio, overlaid '
 'for uncontrolled, degree-first and BCMR strategies. Colours identify strategies. The adjacent time matrix '
 'shows positive maximum-load exceedance above 1.15, max(load minus 1.15, 0), on a common 0 to 1 scale; '
 'thin segments connect adjacent original samples without smoothing. Open circles mark initial states and filled '
 'squares final states; arrowheads indicate forward time at selected positions. Dotted boundaries denote '
 'accessibility 0.45 and load ratio 1.15. The pale rectangle is the diagnostic target region, not a verified '
 'invariant set. All three paths violate at least one target during the event. The instantaneous maximum shown '
 'here is distinct from the post-22 h 98th-percentile summary in Table 2. c, Q1 accessibility difference between '
 'each intervention strategy and the uncontrolled reference at the same output time. Differences are non-negative '
 'in these simulations; the sequential scale begins at zero and reports absolute accessibility gains, not '
 'percentages. d, Raw resilience loss for each of the 20 tested sponge-fraction and dispatch-budget combinations, '
 'using the original five-by-four grid. Darker burgundy denotes larger loss. Every displayed cell or time sample '
 'comes directly from a recomputed output; no smoothing, fitted surface or uncertainty interval is implied.')

ACCESS = mpl.colors.LinearSegmentedColormap.from_list(
    'functionality_green', ['#FAFCFA','#CCDCD4','#7DA595','#286C58','#073B2F'])
LOSS = mpl.colors.LinearSegmentedColormap.from_list(
    'loss_burgundy', ['#F6F0EF','#DBA9AD','#AF4A59','#722036','#3B1022'])
TIME = mpl.colors.ListedColormap(mpl.colormaps['cividis'](np.linspace(.08,.82,256)))

def letter(fig,label,x,y):
    fig.text(x,y,label,fontsize=8,fontweight='bold',ha='left',va='bottom')

@plt.rc_context(base.EDITORIAL_STYLE)
def fig5():
    trajectories = base.read('equity_quintiles_lorenz.csv')
    synergy = base.read('sponge_bcmr_synergy.csv')
    by_strategy = {s:trajectories.loc[trajectories.strategy==s].sort_values('t') for s in base.STRATEGIES}
    t = by_strategy['Uncontrolled'].t.to_numpy()
    assert len(t)==769 and np.allclose(t,np.arange(769)*.125)
    assert all(np.array_equal(sub.t.to_numpy(),t) for sub in by_strategy.values())
    edges = np.r_[t[0],(t[:-1]+t[1:])/2,t[-1]]
    fig = plt.figure(figsize=(180*base.MM,145*base.MM))

    a = fig.add_axes([.19,.795,.735,.15])
    matrix=np.vstack([by_strategy[s].x_mean.to_numpy() for s in base.STRATEGIES])
    im=a.pcolormesh(edges,np.arange(6),matrix,cmap=ACCESS,vmin=0,vmax=1,
                    shading='flat',rasterized=True)
    a.hlines(range(1,5),0,96,color='white',lw=.4)
    a.set(xlim=(0,96),ylim=(5,0),xticks=[0,24,48,72,96],yticks=np.arange(5)+.5,
          yticklabels=[base.SHORT[s] for s in base.STRATEGIES],xlabel='Time (h)')
    a.tick_params(axis='y',length=0,pad=4)
    for spine in a.spines.values():spine.set_visible(False)
    letter(fig,'a',.05,.963);fig.text(.19,.963,'Functionality response atlas',fontsize=6.5,va='bottom')
    ca=fig.add_axes([.947,.795,.011,.15]);cb=fig.colorbar(im,cax=ca,ticks=[0,.5,1])
    cb.outline.set_linewidth(.4);ca.set_title('Mean\nfunctionality',fontsize=5.8,pad=6)

    letter(fig,'b',.05,.713);fig.text(.09,.713,'Recovery paths and overload exposure',fontsize=6.5,fontweight='bold',va='bottom')
    selected=['Uncontrolled','Degree-Centrality Grey','BCMR']
    colors=[base.GREY,base.ORANGE,base.GREEN]
    ax=fig.add_axes([.09,.415,.39,.25])
    ax.add_patch(Rectangle((.45,.75),.55,.4,facecolor='#E4EEEA',edgecolor='none',zorder=0))
    ax.axvline(.45,color=base.GREY,ls=':',lw=.5)
    ax.axhline(1.15,color=base.GREY,ls=':',lw=.5)
    for strategy,color in zip(selected,colors):
        sub=by_strategy[strategy];xy=sub[['m_Q1','ov_max']].to_numpy()
        ax.plot(xy[:,0],xy[:,1],color=color,lw=1.1,label=base.SHORT[strategy])
        for time in [16,32]:
            idx=int(np.argmin(abs(t-time)))
            ax.annotate('',xy=xy[idx+5],xytext=xy[idx-5],
                        arrowprops=dict(arrowstyle='-|>',color=color,lw=.9,mutation_scale=6,
                                        shrinkA=0,shrinkB=0))
        ax.plot(*xy[0],marker='o',ms=3.5,mfc='white',mec=color,mew=.8,ls='',zorder=4)
        ax.plot(*xy[-1],marker='s',ms=3,mfc=color,mec='white',mew=.3,ls='',zorder=5)
    ax.set(xlim=(0,1.02),ylim=(.75,2.2),xticks=[0,.5,1],yticks=[.8,1.2,1.6,2],
           xlabel='Q1 accessibility',ylabel='Maximum corridor load ratio')
    ax.text(.98,1.08,'Target region',color=base.GREEN,fontsize=5.2,ha='right')
    fig.legend(handles=[Line2D([],[],color=c,lw=1.2,label=base.SHORT[v]) for v,c in zip(selected,colors)],
               loc='lower left',bbox_to_anchor=(.09,.669),ncol=3,fontsize=5.5,
               handlelength=1.2,columnspacing=1,borderpad=0,frameon=False)
    ma=fig.add_axes([.665,.415,.26,.25])
    excess=np.vstack([np.maximum(by_strategy[v].ov_max.to_numpy()-1.15,0) for v in selected])
    im=ma.pcolormesh(edges,np.arange(4),excess,cmap=LOSS,vmin=0,vmax=1,shading='flat',rasterized=True)
    ma.hlines([1,2],0,96,color='white',lw=.6)
    ma.set(xlim=(0,96),ylim=(3,0),xticks=[0,48,96],yticks=np.arange(3)+.5,
           yticklabels=[base.SHORT[v] for v in selected],xlabel='Time (h)')
    ma.tick_params(axis='y',length=0,labelsize=5.8)
    for sp in ma.spines.values():sp.set_visible(False)
    ma.set_title('Overload above target',fontsize=6,loc='left',pad=8)
    ct=fig.add_axes([.947,.415,.011,.25]);cb=fig.colorbar(im,cax=ct,ticks=[0,.5,1])
    cb.outline.set_linewidth(.4);ct.set_title('Excess\nratio',fontsize=5.5,pad=6)

    letter(fig,'c',.05,.345);fig.text(.19,.345,'Q1 accessibility gain',fontsize=6.5,va='bottom')
    c=fig.add_axes([.19,.09,.32,.22])
    baseline=by_strategy['Uncontrolled'].m_Q1.to_numpy()
    gain=np.vstack([by_strategy[s].m_Q1.to_numpy()-baseline for s in base.STRATEGIES[1:]])
    assert gain.min()>=0 and gain.max()<=.35
    im=c.pcolormesh(edges,np.arange(5),gain,cmap=ACCESS,vmin=0,vmax=.35,
                    shading='flat',rasterized=True)
    c.hlines(range(1,4),0,96,color='white',lw=.4)
    c.set(xlim=(0,96),ylim=(4,0),xticks=[0,24,48,72,96],yticks=np.arange(4)+.5,
          yticklabels=[base.SHORT[s] for s in base.STRATEGIES[1:]],xlabel='Time (h)')
    c.tick_params(axis='y',length=0,pad=4)
    for spine in c.spines.values():spine.set_visible(False)
    cg=fig.add_axes([.53,.09,.011,.22]);cb=fig.colorbar(im,cax=cg,ticks=[0,.15,.30])
    cb.outline.set_linewidth(.4);cg.set_title(r'$\Delta m_{Q1}$',fontsize=6,pad=6)

    letter(fig,'d',.60,.345);fig.text(.665,.345,'Joint intervention',fontsize=6.5,va='bottom')
    d=fig.add_axes([.665,.09,.26,.22])
    table=synergy.pivot(index='f_nbs',columns='budget_U',values='resilience_loss').sort_index()
    assert table.shape==(5,4)
    im=d.imshow(table,origin='lower',aspect='auto',interpolation='none',cmap=LOSS,vmin=.13,vmax=.26)
    d.set(xticks=range(4),xticklabels=[f'{v:g}' for v in table.columns],
          yticks=range(5),yticklabels=[f'{v:.2f}' for v in table.index],
          xlabel=r'Dispatch budget $U_{\max}$',ylabel=r'Sponge fraction $f_{\mathrm{NbS}}$')
    d.set_xticks(np.arange(-.5,4,1),minor=True);d.set_yticks(np.arange(-.5,5,1),minor=True)
    d.grid(which='minor',color='white',lw=.45);d.tick_params(which='minor',length=0)
    for i in range(5):
        for j in range(4):
            value=table.iloc[i,j]
            d.text(j,i,f'{value:.3f}',ha='center',va='center',fontsize=5.8,
                   color='white' if value>.185 else '#371421')
    cl=fig.add_axes([.947,.09,.011,.22]);cb=fig.colorbar(im,cax=cl,ticks=[.14,.20,.26])
    cb.outline.set_linewidth(.4);cl.set_title('Loss',fontsize=6,pad=6)
    base.save(fig,'Fig5')

if __name__=='__main__':
    fig5()
    (base.ROOT/'work/fig5_v5_caption.txt').write_text(CAPTION,encoding='utf-8')
