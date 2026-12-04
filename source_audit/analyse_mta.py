from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
BASE=Path(__file__).resolve().parent
PROJECT=BASE.parent
df=pd.DataFrame(json.loads((BASE/'mta_daily_20210801_20210915.json').read_text()))
df['date']=pd.to_datetime(df.date);df=df.set_index('date').sort_index()
assert len(df)==46 and df.index.equals(pd.date_range('2021-08-01','2021-09-15'))
modes={'Subway':'subways_total_estimated_ridership','Bus':'buses_total_estimated_ridersip','LIRR':'lirr_total_estimated_ridership','Metro-North':'metro_north_total_estimated_ridership'}
event=pd.Timestamp('2021-09-01');impact=pd.Timestamp('2021-09-02');holiday=pd.Timestamp('2021-09-06')
records=[];stats={};baselines={}
for name,col in modes.items():
    counts=pd.to_numeric(df[col],errors='raise');assert counts.notna().all() and (counts>=0).all()
    values={};dates={}
    for weekday in range(7):
        pre=counts[(counts.index<event)&(counts.index.dayofweek==weekday)].tail(4)
        assert len(pre)==4
        values[weekday]=float(pre.median());dates[weekday]=[x.strftime('%Y-%m-%d') for x in pre.index]
    normalized=counts/pd.Series([values[x.dayofweek] for x in counts.index],index=counts.index)
    baselines[name]={'weekday_medians':values,'dates_by_weekday':dates};stats[name]={}
    for day in ['2021-09-01','2021-09-02','2021-09-03','2021-09-06','2021-09-09']:
        t=pd.Timestamp(day);ratio=float(normalized.loc[t]);stats[name][day]={'estimated_ridership':int(counts.loc[t]),'weekday_baseline':values[t.dayofweek],'normalized_ratio':ratio,'percent_difference':100*(ratio-1)}
    for t in counts.index:
        records.append({'date':t.strftime('%Y-%m-%d'),'mode':name,'estimated_ridership':int(counts.loc[t]),'weekday_baseline':values[t.dayofweek],'normalized_ratio':float(normalized.loc[t]),'is_labor_day':t==holiday})
norm=pd.DataFrame(records);norm.to_csv(BASE/'mta_normalized_ridership.csv',index=False)
result={'source':'MTA Daily Ridership Data: 2020 - 2025','dataset_id':'vxuj-8kew','catalog_url':'https://catalog.data.gov/dataset/mta-daily-ridership-data-2020-2025','rows':46,'date_range':['2021-08-01','2021-09-15'],'normalization':'Fixed median of the four most recent matching weekdays strictly before 2021-09-01 for each mode; daily observations divided by that median.','baseline_details':baselines,'key_dates':stats,'limitations':['Systemwide estimated ridership measures trips and demand, not district lifeline functionality or accessibility.','No parameter fitting or model-validation score.','2021-09-06 Labor Day is flagged, not ordinary recovery.','Seasonality, return-to-work/school, pandemic behavior and other weather are uncontrolled; declines cannot be exclusively attributed to Ida.']}
(BASE/'mta_stats.json').write_text(json.dumps(result,indent=2),encoding='utf8')
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','DejaVu Sans'],'font.size':6.5,'axes.labelsize':6.5,'xtick.labelsize':6,'ytick.labelsize':6,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.55,'lines.linewidth':.95,'xtick.major.size':2,'ytick.major.size':2,'xtick.major.width':.5,'ytick.major.width':.5,'axes.labelpad':3,'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none'})
fig,axes=plt.subplots(2,2,figsize=(180/25.4,118/25.4),sharex=True,sharey=True)
fig.subplots_adjust(left=.10,right=.975,bottom=.14,top=.90,wspace=.16,hspace=.25)
navy,red,ochre='#123B5D','#A3293D','#9B651F'
for j,(name,ax) in enumerate(zip(modes,axes.flat)):
    a=norm[(norm['mode']==name)&(norm.date>='2021-08-25')];t=pd.to_datetime(a.date)
    ax.plot(t,a.normalized_ratio,color=navy,marker='o',ms=1.8)
    ax.axhline(1,color='#565D65',ls='--',lw=.55);ax.axvline(impact,color=red,ls='--',lw=.6);ax.axvline(holiday,color=ochre,ls=':',lw=.6)
    for day,c,marker in [(impact,red,'o'),(holiday,ochre,'D')]:ax.scatter([day],[stats[name][day.strftime('%Y-%m-%d')]['normalized_ratio']],s=13,color=c,marker=marker,zorder=4)
    ax.set_title(name,loc='left',fontweight='normal',fontsize=6.5,pad=5);ax.text(-.16,1.025,'abcd'[j],transform=ax.transAxes,fontweight='bold',fontsize=8,va='bottom')
    ax.set_ylim(0,1.6);ax.set_yticks([0,.5,1,1.5]);ax.set_xlim(pd.Timestamp('2021-08-25'),pd.Timestamp('2021-09-15'))
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=5));ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
    ax.grid(axis='y',color='#D9DEE2',lw=.3);ax.set_axisbelow(True)
    if j%2==0:ax.set_ylabel('Ridership / weekday baseline')
    if j>=2:ax.set_xlabel('Date (2021)')
fig.text(.10,.965,'Official MTA estimates',fontsize=6.5,color=navy);fig.text(.43,.965,'Sep 2: Ida aftermath',fontsize=6.3,color=red);fig.text(.70,.965,'Sep 6: Labor Day',fontsize=6.3,color=ochre)
for ext in ['pdf','svg','png']:fig.savefig(PROJECT/'figures'/f'SFig1.{ext}',dpi=400)
plt.close(fig)
caption='Independent systemwide mobility benchmark around Hurricane Ida. Official daily estimated ridership for subway (a), bus (b), Long Island Rail Road (c) and Metro-North Railroad (d), 25 August to 15 September 2021, divided by a fixed weekday-specific baseline. Each baseline is the median of the four most recent matching weekdays strictly before 1 September 2021, using data downloaded for 1 August to 15 September. Navy lines connect daily estimates; the horizontal dashed line denotes baseline 1.0. Burgundy markers identify 2 September and ochre diamonds identify Labor Day, 6 September. Source: MTA daily ridership dataset vxuj-8kew, downloaded 3 December 2026. This external benchmark describes aggregate mobility, not district accessibility or lifeline function, and is not used to fit or validate HOST-URM. Holiday effects, pandemic travel patterns and other demand changes prevent causal attribution from this descriptive series alone.'
(BASE/'mta_caption.json').write_text(json.dumps({'SFig1':{'title':'Independent systemwide mobility benchmark around Hurricane Ida.','caption':caption}},indent=2),encoding='utf8')
ratios=[stats[n]['2021-09-02']['normalized_ratio'] for n in modes]
text=r'''\subsection*{Independent public mobility benchmark}
We downloaded official MTA daily estimated ridership for 1 August--15 September 2021 from dataset \texttt{vxuj-8kew} (\url{https://data.ny.gov/d/vxuj-8kew}; 46 daily records; retrieved 3 December 2026). For each mode and weekday, we computed a fixed baseline as the median of the four most recent matching weekdays strictly before 1 September. Daily estimates were divided by this baseline. We examined subway, bus, Long Island Rail Road and Metro-North ridership around the 1--2 September Ida event and explicitly marked 6 September (Labor Day). We did not fit model parameters to these data or compute district-level validation scores. The responses, metadata, baseline dates and reproducible analysis are included in \texttt{source\_audit}.

'''
text+=f'On 2 September, ridership was {ratios[0]:.3f}, {ratios[1]:.3f}, {ratios[2]:.3f} and {ratios[3]:.3f} times the weekday baseline for subway, bus, Long Island Rail Road and Metro-North, respectively (Supplementary Fig.~1). These systemwide estimates provide an independent mobility benchmark. They measure trips and travel demand, not district accessibility or infrastructure functionality. Holiday effects, pandemic travel patterns, school and workplace schedules and other weather remain uncontrolled; the series neither establishes causal attribution to Ida nor validates the district model.\n\n'
text+=r'''\begin{figure}[p]
\centering
\includegraphics[width=\textwidth]{figures/SFig1.pdf}
\caption{'''+caption+r'''}
\label{fig:mta-benchmark}
\end{figure}
'''
(PROJECT.parents[1]/'work'/'mta_section.tex').write_text(text,encoding='utf8')
print(json.dumps({n:stats[n]['2021-09-02'] for n in modes},indent=2));print('SFig1 and MTA stats/caption/LaTeX complete.')
