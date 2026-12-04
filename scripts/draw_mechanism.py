import numpy as np
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch, Circle

NAVY, TEAL, RED = '#123B5D', '#006B61', '#A3293D'

def draw_mechanism(ax):
    ax.set(xlim=(0,100),ylim=(0,34)); ax.axis('off')
    ax.text(-2,33,'a',fontsize=8,fontweight='bold',va='top')
    
    def block(x,y,w,h,col,height=1.0):
        ax.add_patch(Polygon([(x,y),(x+w,y),(x+w+.7,y+.65),(x+.7,y+.65)],fc=col,ec='white',lw=.3,zorder=4))
        if height:
            ax.add_patch(Polygon([(x,y),(x+w,y),(x+w,y+height),(x,y+height)],fc=col,ec='white',lw=.3,zorder=5))
            ax.add_patch(Polygon([(x+w,y),(x+w+.7,y+.65),(x+w+.7,y+height+.65),(x+w,y+height)],fc=NAVY,ec='white',lw=.3,zorder=5))
            ax.add_patch(Polygon([(x,y+height),(x+w,y+height),(x+w+.7,y+height+.65),(x+.7,y+height+.65)],fc='#6D8D9F',ec='white',lw=.3,zorder=6))
    def arrow(a,b,col,rad=0,lw=.8):
        ax.add_patch(FancyArrowPatch(a,b,connectionstyle=f'arc3,rad={rad}',arrowstyle='-|>',mutation_scale=5,color=col,lw=lw,zorder=8))
    for c,title,col in [(15,'Ecological buffer',TEAL),(50,'Lifeline infrastructure',NAVY),(85,'Mobility and services',NAVY)]:
        ax.text(c,26,title,ha='center',fontsize=6.7,color=col)
        ax.add_patch(Polygon([(c-13,8),(c+9,8),(c+14,19),(c-8,19)],fc='#F0F3F3',ec='#C6D0D4',lw=.4,zorder=0))
    
    riverx=np.linspace(3,27,90); rivery=11.4+1.1*np.sin((riverx-3)/4.8)
    ax.plot(riverx,rivery,color='#2E687D',lw=3.5,solid_capstyle='round',zorder=2)
    ax.plot(riverx,rivery+.15,color='#90B9C3',lw=.55,zorder=3)
    for x,y,w in [(5,15,5.2),(16,8.4,6),(21,16,4)]:
        ax.add_patch(Polygon([(x,y),(x+w,y),(x+w+1.5,y+2.1),(x+1.5,y+2.1)],fc=TEAL,ec='white',lw=.5,zorder=5))
        for t in np.linspace(.8,w-.6,3):
            ax.plot([x+t,x+t+1.5],[y+.25,y+1.85],color='#98C1AD',lw=.45,zorder=6)
    for x,y in [(4,18),(7,19),(13,17),(23,20),(26,18),(13,7)]:
        ax.plot([x,x],[y-.55,y+.5],color=TEAL,lw=.5,zorder=6)
        ax.add_patch(Circle((x,y+.8),.65,fc=TEAL,ec='white',lw=.25,zorder=7))
    block(9,15.5,2.3,2,NAVY,2.0); block(25,12,1.8,2,NAVY,2.4)
    ax.text(15,4.9,r'$b_i$  buffer state  ·  $f_{\mathrm{NbS},i}$  coverage',ha='center',fontsize=6.1,color=NAVY)
    
    for x,y,w,h in [(39,13,2.4,2.2),(43,17,2.8,4.4),(53,17,3.2,3.0),(57,12.4,2.0,3.8),(48,9,2.4,1.6)]:
        block(x,y,w,2,NAVY,h)
    pts=np.array([[39,11],[43,16],[49,12],[55,16],[61,10],[51,8]])
    ax.add_patch(Polygon(pts[[1,2,3]],fc='#E9CBD0',ec=RED,lw=.65,zorder=7))
    for i,j in [(0,1),(1,2),(2,3),(3,4),(4,5),(5,0),(1,3)]:
        ax.plot(pts[[i,j],0],pts[[i,j],1],color=NAVY,lw=.75,zorder=8)
    ax.scatter(pts[:,0],pts[:,1],s=12,c=RED,edgecolors='white',linewidths=.5,zorder=9)
    ax.text(50,4.9,r'$x_i$  function  ·  $A_{ij}$, $B_{ijk}$  interactions',ha='center',fontsize=6.1,color=NAVY)
    
    routes=np.array([[74,10],[78,17],[84,11],[90,18],[96,11],[86,7]])
    for i,j in [(0,1),(0,2),(2,3),(1,3),(2,4),(4,3),(5,2)]:
        arrow(routes[i],routes[j],NAVY,lw=.65)
    ax.scatter(routes[:,0],routes[:,1],s=10,c=NAVY,edgecolors='white',lw=.4,zorder=9)
    for x,y in [routes[1],routes[3]]:
        block(x-1.5,y,3,2,NAVY,2.4)
        ax.add_patch(Rectangle((x-.33,y+.15),.66,.95,fc='white',ec='none',zorder=10))
        for dx in [-.85,.45]: ax.add_patch(Rectangle((x+dx,y+1.5),.45,.45,fc='white',ec='none',zorder=10))
    arrow(routes[0],routes[3],RED,rad=-.38,lw=1.0)
    ax.text(85,4.9,r'$m_i$  accessibility  ·  $L_i$  load',ha='center',fontsize=6.1,color=NAVY)
    
    ax.text(33,31,'Flood + heat',ha='center',fontsize=6.5,color=RED)
    ax.plot([15,15,50,50],[28,29.4,29.4,28],color=RED,lw=.65)
    arrow((15,29),(15,27.4),RED); arrow((50,29),(50,27.4),RED)
    arrow((29,17.5),(36,17.5),TEAL); ax.text(32.5,19,'Buffer',ha='center',fontsize=5.7,color=TEAL)
    arrow((64,17.5),(71,17.5),NAVY); ax.text(67.5,19,'Supply',ha='center',fontsize=5.7,color=NAVY)
    arrow((71,14),(64,14),TEAL); ax.text(67.5,15,'Recovery',ha='center',fontsize=5.7,color=TEAL)
    arrow((71,10),(64,10),RED); ax.text(67.5,7.5,'Overload',ha='center',fontsize=5.7,color=RED)
