"""Additional robustness checks and event-date tests for the FOMC study.

Run after analyze.py. No prices or trade bars are printed or published.
The local break check tests the restricted gold log ratio, not the full
cointegrating vector or causation by a particular FOMC announcement.
"""
from pathlib import Path
import json
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
from statsmodels.tsa.stattools import adfuller
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from analyze import DATA, OUT, validate_intraday, five_minute_returns, daily_close

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
                     'axes.spines.right':False,'figure.facecolor':'white',
                     'axes.titleweight':'bold','savefig.dpi':180})
BLUE='#147f79'; GRAY='#879da9'; DARK='#10243a'
RNG=np.random.default_rng(31501)
N_BOOT=5000


def pearson(x,y):
    x=x-np.mean(x,axis=-1,keepdims=True); y=y-np.mean(y,axis=-1,keepdims=True)
    return np.sum(x*y,axis=-1)/np.sqrt(np.sum(x*x,axis=-1)*np.sum(y*y,axis=-1))


def cluster_bootstrap_no_first(returns):
    # Drop the first five minutes of both windows, symmetrically for both days.
    sub=returns[returns.minute.mod(30)!=0]
    meetings=sorted(sub.meeting_date.unique()); arrays={}
    for typ in ['FOMC','PriorWeek']:
        for window in ['Before','Statement']:
            sel=sub[(sub.session_type==typ)&(sub.window==window)]
            arrays[(typ,window)]=np.stack([sel[sel.meeting_date==m][['SPY_return_bp','GLD_return_bp']].to_numpy()
                                          for m in meetings])
            assert arrays[(typ,window)].shape==(24,5,2)
    index=RNG.integers(0,24,(N_BOOT,24)); boot={}; point={}
    for key,arr in arrays.items():
        flat=arr.reshape(-1,2); point[key]=float(pearson(flat[:,0],flat[:,1]))
        sample=arr[index].reshape(N_BOOT,-1,2)
        boot[key]=pearson(sample[:,:,0],sample[:,:,1])
    delta=(point[('FOMC','Statement')]-point[('FOMC','Before')])-(point[('PriorWeek','Statement')]-point[('PriorWeek','Before')])
    draws=(boot[('FOMC','Statement')]-boot[('FOMC','Before')])-(boot[('PriorWeek','Statement')]-boot[('PriorWeek','Before')])
    return {'pooled_correlations':{f'{a}_{b}':v for (a,b),v in point.items()},
            'difference_in_changes':float(delta),'bootstrap_95':np.quantile(draws,[.025,.975]).tolist(),
            'n_per_window':120}


def local_ratio_breaks(daily, event_days):
    # 20 daily observations before; event-day close and 19 after. HAC(3) Wald
    # test of intercept and slope changes at the event date. Neighboring windows
    # overlap, so use Bonferroni separately for the two predeclared families.
    z=daily.copy().sort_index(); z['ratio_bp']=10000*np.log(z.GLD/z.IAU)
    dates=pd.DatetimeIndex(z.index); records=[]
    for _,ev in event_days.iterrows():
        date=pd.Timestamp(ev.session_date)
        idx=dates.get_indexer([date])[0]
        if idx<20 or idx+19>=len(z): raise ValueError(f'Incomplete 40-session window for {date}')
        values=z.ratio_bp.iloc[idx-20:idx+20].to_numpy()
        t=np.arange(-20,20,dtype=float); post=(t>=0).astype(float)
        X=np.column_stack([np.ones(40),t,post,t*post])
        fit=sm.OLS(values,X).fit(cov_type='HAC',cov_kwds={'maxlags':3})
        test=fit.wald_test(np.array([[0,0,1,0],[0,0,0,1]]),scalar=True)
        records.append({'meeting_date':ev.meeting_date,'session_date':ev.session_date,
                        'session_type':ev.session_type,'level_shift_bp':float(fit.params[2]),
                        'slope_change_bp_per_day':float(fit.params[3]),
                        'wald_pvalue':float(test.pvalue),'n_sessions':40})
    out=pd.DataFrame(records)
    out['bonferroni_pvalue']=np.nan
    for typ,g in out.groupby('session_type'):
        out.loc[g.index,'bonferroni_pvalue']=multipletests(g.wald_pvalue,method='bonferroni')[1]
    return out


def main():
    raw=pd.read_csv(DATA/'spy_gld_sip_5min.csv')
    bars=validate_intraday(raw,['SPY','GLD'],24); ret=five_minute_returns(bars)
    no_first=cluster_bootstrap_no_first(ret)
    years=[]
    for (year,typ,window),g in ret.groupby([ret.meeting_date.str[:4],'session_type','window'],observed=True):
        years.append({'year':year,'session_type':typ,'window':str(window),'n':len(g),
                      'correlation':float(g.SPY_return_bp.corr(g.GLD_return_bp))})
    years=pd.DataFrame(years); years.to_csv(OUT/'correlations_by_year.csv',index=False)

    original=pd.read_csv(OUT/'meeting_correlations.csv')
    event=original[original.session_type=='FOMC'].pivot(index='meeting',columns='window',values='corr')
    control=original[original.session_type=='PriorWeek'].pivot(index='meeting',columns='window',values='corr')
    event_change=(event.Statement-event.Before).to_numpy()
    control_change=(control.Statement-control.Before).to_numpy()
    median_diff=event_change-control_change
    idx=RNG.integers(0,24,(N_BOOT,24))
    individual_summary={'fomc_median_within_day_change':float(np.median(event_change)),
                        'fomc_count_increased':int((event_change>0).sum()),
                        'control_count_increased':int((control_change>0).sum()),
                        'median_matched_difference_of_changes':float(np.median(median_diff)),
                        'median_matched_difference_bootstrap_95':np.quantile(np.median(median_diff[idx],axis=1),[.025,.975]).tolist()}

    daily=daily_close(DATA/'spy_gld_sip_daily_2018_2025.csv')[['GLD']].join(daily_close(DATA/'iau_sip_daily_2022_2025.csv'),how='inner')
    extension=daily_close(DATA/'gld_iau_sip_daily_2026_01_02.csv')
    daily=pd.concat([daily,extension[['GLD','IAU']]]).sort_index()
    assert daily.index.is_unique and daily.notna().all().all()
    event_days=raw[(raw.symbol=='GLD')&(raw.meeting_date>='2024-01-01')][['meeting_date','session_date','session_type']].drop_duplicates()
    breaks=local_ratio_breaks(daily,event_days); breaks.to_csv(OUT/'local_ratio_breaks.csv',index=False)
    break_summary={typ:{'tests':int(len(g)),'unadjusted_p_lt_0_05':int((g.wald_pvalue<.05).sum()),
                        'bonferroni_p_lt_0_05':int((g.bonferroni_pvalue<.05).sum()),
                        'median_abs_level_shift_bp':float(g.level_shift_bp.abs().median())}
                   for typ,g in breaks.groupby('session_type')}
    gold=pd.read_csv(OUT/'gold_pair_hedged_changes.csv')
    g=gold.pivot(index='meeting',columns=['session_type','window'],values='absolute_hedged_change_bp')
    changes=((g[('FOMC','Statement')]-g[('FOMC','Before')])-(g[('PriorWeek','Statement')]-g[('PriorWeek','Before')])).to_numpy()
    ii=RNG.integers(0,16,(N_BOOT,16)); gold_diff={'median_paired_difference_in_changes_bp':float(np.median(changes)),
        'bootstrap_95_bp':np.quantile(np.median(changes[ii],axis=1),[.025,.975]).tolist(), 'positive_count':int((changes>0).sum())}

    # Independent-calendar split: extrapolate a trend fitted only on 2022–23.
    sample=daily.loc[daily.index<=pd.Timestamp('2025-12-31').date()].copy()
    sample['ratio_bp']=10000*np.log(sample.GLD/sample.IAU); sample['t']=np.arange(len(sample))
    split=501; tr=sample.iloc[:split]; te=sample.iloc[split:]
    mod=sm.OLS(tr.ratio_bp,sm.add_constant(tr[['t']])).fit()
    residual=te.ratio_bp-mod.predict(sm.add_constant(te[['t']]))
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',FutureWarning); adf=float(adfuller(residual,regression='c',autolag='AIC')[1])
    stability={'training_trend_bp_per_day':float(mod.params['t']),'out_of_sample_mean_residual_bp':float(residual.mean()),
               'out_of_sample_residual_sd_bp':float(residual.std(ddof=1)), 'frozen_trend_residual_adf_p':adf}
    result={'first_five_minutes_excluded':no_first,'individual_meetings':individual_summary,
            'local_ratio_break_tests':break_summary,'gold_matched_difference_of_changes':gold_diff,
            'fixed_training_trend_out_of_sample':stability}
    (OUT/'additional_summary.json').write_text(json.dumps(result,indent=2,allow_nan=False),encoding='utf-8')

    corr=pd.read_csv(OUT/'correlations.csv'); phases=['Before','Statement','Press conference']
    fig,ax=plt.subplots(figsize=(7.4,3.7),layout='constrained')
    for typ,color,label in [('FOMC',BLUE,'FOMC day'),('PriorWeek',GRAY,'Prior week')]:
        a=corr[corr.session_type==typ].set_index('window').loc[phases]
        ax.errorbar(range(3),a.correlation,yerr=[a.correlation-a.ci_low,a.ci_high-a.correlation],
                    color=color,label=label,marker='o',capsize=4,linewidth=2)
    ax.axhline(0,color='#bccbd2',linewidth=.8);ax.set_ylim(-.6,1.05);ax.set_xticks(range(3),phases)
    ax.set_ylabel('Pooled Pearson correlation');ax.set_title('SPY–GLD correlations by event window')
    ax.legend(frameon=False,ncol=2,loc='upper left');ax.grid(axis='y',alpha=.15)
    fig.savefig(OUT/'correlation_intervals.png');plt.close(fig)

    fig,ax=plt.subplots(figsize=(7.4,3.7),layout='constrained')
    rows=np.arange(len(event)); ax.axvline(0,color='#bac9d0',linewidth=.8)
    changes_sorted=np.sort(event_change);ax.barh(rows,changes_sorted,color=[BLUE if v>=0 else '#b7836b' for v in changes_sorted])
    ax.set_yticks([]);ax.set_xlabel('Statement-window correlation minus pre-statement correlation')
    ax.set_title('Within-meeting correlation changes (24 events)');ax.grid(axis='x',alpha=.15)
    fig.savefig(OUT/'meeting_changes.png');plt.close(fig)

    fig,ax=plt.subplots(figsize=(7.4,3.7),layout='constrained')
    goldsum=pd.read_csv(OUT/'gold_pair_summary.csv');x=np.arange(3); width=.32
    for j,(typ,color,label) in enumerate([('FOMC',BLUE,'FOMC day'),('PriorWeek',GRAY,'Prior week')]):
        a=goldsum[goldsum.session_type==typ].set_index('window').loc[phases];ax.bar(x+(j-.5)*width,a['median'],width,color=color,label=label)
    ax.set_xticks(x,phases);ax.set_ylim(0,2.35);ax.set_ylabel('Median absolute 30-minute ratio change (bp)')
    ax.set_title('GLD–IAU ratio movements');ax.legend(frameon=False,ncol=2);ax.grid(axis='y',alpha=.15)
    fig.savefig(OUT/'gold_ratio_movements.png');plt.close(fig)
    print(json.dumps(result,indent=2))


if __name__=='__main__': main()
