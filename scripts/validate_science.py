from pathlib import Path
import argparse, importlib.util, json, sys, time, hashlib
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / 'source_model'
sys.path.insert(0, str(MODEL))
import host_urm_core as current
from empirical_urban_data import build_nyc_59cd_hypergraph
spec = importlib.util.spec_from_file_location('host_urm_core_legacy_validation', MODEL / 'archive' / 'host_urm_core_legacy.py')
legacy = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = legacy
spec.loader.exec_module(legacy)
STRATEGIES = ['Uncontrolled', 'Degree-Centrality Grey', 'BCMR']
ALL_STRATEGIES = ['Uncontrolled','Random NbS','Degree-Centrality Grey','Hyperedge Sponge Only','BCMR']
DTS = [0.5, 0.25, 0.125]
NUMERICAL_TOLERANCE = 1e-3
METRICS = ['resilience_loss','RDG','T80','m_q1_min','max_ov_ratio','final_x']

def metrics(r, city, module):
    p = module.ModelParams()
    diagnostic_load = r['L_hist'] / (city.C_cap[None,:] * np.maximum(r['x_hist'],0.08) + p.delta_cap)
    rhs_load = r['L_hist'] / (city.C_cap[None,:] * r['x_hist'] + p.delta_cap)
    vuln = city.quintile <= 2
    sums = r['u_hist'].sum(axis=1)
    return {**{k:float(r[k]) for k in METRICS},
        'q1_lag_of_mean':float(r['q_lag'][1]),'q5_lag_of_mean':float(r['q_lag'][5]),
        'full_event_q1_min':float(r['q_m_curves'][1].min()),
        'full_event_vulnerable_district_min_access':float(r['m_hist'][:,vuln].min()),
        'full_event_max_diagnostic_load':float(diagnostic_load.max()),
        'full_event_max_rhs_load':float(rhs_load.max()),
        'share_sample_times_any_vulnerable_access_violation':float((r['m_hist'][:,vuln].min(axis=1)<p.m_min_barrier).mean()),
        'share_sample_times_any_load_violation':float((diagnostic_load.max(axis=1)>p.load_limit_ratio).mean()),
        'dispatch_min':float(r['u_hist'].min()), 'dispatch_sum_max':float(sums.max()),
        'state_min':float(min(r['x_hist'].min(),r['b_hist'].min())),
        'state_max':float(max(r['x_hist'].max(),r['b_hist'].max())),
        'finite':bool(all(np.isfinite(r[k]).all() for k in ['x_hist','b_hist','m_hist','L_hist','u_hist']))}

def run_suite(module, label):
    result, raw = {}, {}
    for strategy in STRATEGIES:
        result[strategy] = {}; raw[strategy] = {}
        for dt in DTS:
            city,_ = build_nyc_59cd_hypergraph()
            budget = 0.0 if strategy=='Uncontrolled' else 1.6
            r = module.simulate_host_urm(city,0.82,0.62,strategy=strategy,budget_U=budget,dt=dt)
            raw[strategy][dt] = r
            m = metrics(r,city,module)
            assert m['finite'] and m['state_min']>=0 and m['state_max']<=1
            assert m['dispatch_min']>=0 and m['dispatch_sum_max']<=budget+1e-10
            result[strategy][str(dt)] = m
            print(f'{label}: {strategy}, dt={dt}: loss={m["resilience_loss"]:.9f}, RDG={m["RDG"]:.9f}',flush=True)
        coarse,mid,fine = [raw[strategy][dt] for dt in DTS]
        errors = {}
        for name,r in [('0.5_vs_0.125',coarse),('0.25_vs_0.125',mid)]:
            fmean = np.interp(r['t'],fine['t'],fine['x_mean'])
            
            idx = np.searchsorted(fine['t'],r['t'])
            assert np.allclose(fine['t'][idx],r['t'])
            errors[name] = {'max_abs_x_mean':float(np.max(abs(r['x_mean']-fmean))),
                'max_abs_x_district':float(np.max(abs(r['x_hist']-fine['x_hist'][idx]))),
                'loss_abs_difference':float(abs(r['resilience_loss']-fine['resilience_loss'])),
                'RDG_abs_difference':float(abs(r['RDG']-fine['RDG']))}
        errors['criterion'] = 'max mean-functionality difference and absolute loss difference below 1e-3; chosen numerical screening tolerance, not physical validation'
        errors['dt_0.25_within_screening_tolerance'] = all(errors['0.25_vs_0.125'][k]<NUMERICAL_TOLERANCE for k in ['max_abs_x_mean','loss_abs_difference'])
        result[strategy]['grid_comparison'] = errors
    return result, raw

def archive_check(raw):
    summary=json.loads((MODEL/'archive'/'data'/'summary_metrics.json').read_text(encoding='utf-8'))
    csv=pd.read_csv(MODEL/'archive'/'data'/'equity_quintiles_lorenz.csv')
    checks={}
    for strategy in STRATEGIES:
        r=raw[strategy][.5]; c=csv[csv.strategy==strategy].sort_values('t')
        diffs={k:float(r[k]-summary['strategies'][strategy][k]) for k in METRICS}
        series={k:float(np.max(abs(r[k]-c[k].to_numpy()))) for k in ['x_mean','m_mean']}
        series['m_Q1']=float(np.max(abs(r['q_m_curves'][1]-c.m_Q1.to_numpy())))
        checks[strategy]={'summary_differences':diffs,'CSV_max_abs_differences':series,
            'matches_to_1e-10':bool(max([abs(x) for x in diffs.values()]+list(series.values()))<1e-10)}
    return checks

def export_corrected(raw):
    destination=ROOT/'validation_data'; destination.mkdir(exist_ok=True)
    trajectories=[]; summaries={}
    city,meta=build_nyc_59cd_hypergraph()
    for strategy in ALL_STRATEGIES:
        if strategy in raw: r=raw[strategy][.125]
        else:
            city,_=build_nyc_59cd_hypergraph()
            r=current.simulate_host_urm(city,.82,.62,strategy=strategy,budget_U=1.6,dt=.125)
        summaries[strategy]=metrics(r,city,current)
        summaries[strategy]['budget_U']=0.0 if strategy=='Uncontrolled' else 1.6
        base=raw['Uncontrolled'][.125]['resilience_loss']
        summaries[strategy]['loss_reduction_vs_unc_pct']=100*(base-r['resilience_loss'])/base
        for j,t in enumerate(r['t']):
            trajectories.append({'strategy':strategy,'t':float(t),'x_mean':float(r['x_mean'][j]),'m_mean':float(r['m_mean'][j]),
                **{'m_Q'+str(q):float(r['q_m_curves'][q][j]) for q in range(1,6)},'ov_max':float(r['ov_ratio_max_t'][j])})
    pd.DataFrame(trajectories).to_csv(destination/'nyc_corrected_trajectories.csv',index=False)
    rows=[]
    for i,record in meta.iterrows():
        row=record.to_dict()
        for strategy,suffix in [('Uncontrolled','unc'),('Degree-Centrality Grey','deg'),('BCMR','bcmr')]:
            r=raw[strategy][.125]; m=r['m_hist'][:,i]; t=r['t']; k=int(np.argmin(m)); crossings=np.flatnonzero(m[k:]>=.75)
            row['m_post_'+suffix]=float(np.trapezoid(m[t>=16],t[t>=16])/(t[t>=16][-1]-t[t>=16][0]))
            row['lag_'+suffix]=float(t[k+crossings[0]]-t[k]) if len(crossings) else float(t[-1]-t[k])
            row['lag_'+suffix+'_censored']=bool(not len(crossings))
            for tp in [6,14,26,42,64]: row['x_'+suffix+'_t'+str(tp)]=float(r['x_hist'][np.argmin(abs(t-tp)),i])
        rows.append(row)
    pd.DataFrame(rows).to_csv(destination/'nyc_corrected_districts.csv',index=False)
    (destination/'nyc_corrected_summary.json').write_text(json.dumps(summaries,indent=2),encoding='utf-8')
    return summaries

def implementation_checks():
    city,_=build_nyc_59cd_hypergraph();p=current.ModelParams()
    x0=np.zeros(city.N);x1=np.ones(city.N);sf=.82*city.flood_vuln;sh=.62*city.heat_vuln
    dx0,db1,_,_=current.host_urm_rhs(x0,x1,sf,sh,x0,city,p)
    dx1,db0,_,_=current.host_urm_rhs(x1,x0,sf,sh,x0,city,p)
    signs=bool((dx0>=-1e-12).all() and (dx1<=1e-12).all() and (db0>=-1e-12).all() and (db1<=1e-12).all())
    assert signs
    odd=current.simulate_host_urm(city,.82,.62,strategy='BCMR',budget_U=1.6,dt=.3)
    knots=bool(all(np.any(np.isclose(odd['t'],v,rtol=0,atol=1e-12)) for v in [6,8,16,34,96]))
    activation=bool(np.all(odd['u_hist'][odd['t']<8]==0) and np.allclose(odd['u_hist'][odd['t']>=8].sum(axis=1),1.6))
    assert knots and activation
    return {'sampled_boundary_sign_checks_pass':signs,'noncommensurate_dt_0_3_includes_event_knots':knots,'dispatch_activation_and_budget_pass':activation,
      'scope':'Configured NYC scenario and boundary test states only; not a general formal proof.'}

def pipeline_check():
    path=MODEL/'data'/'summary_metrics.json'
    summary=json.loads(path.read_text(encoding='utf-8'))
    protocol=summary.get('numerical_protocol',{})
    if not protocol.get('all_experiments_rerun'):
        return {'complete':False,'note':'Full pipeline has not yet completed.'}
    check={}
    reference=json.loads((ROOT/'validation_data'/'nyc_corrected_summary.json').read_text(encoding='utf-8'))
    for s in ALL_STRATEGIES:
        diffs={k:float(summary['strategies'][s][k]-reference[s][k]) for k in METRICS}
        assert max(abs(v) for v in diffs.values())<1e-10
        check[s]=diffs
    produced=pd.read_csv(MODEL/'data'/'equity_quintiles_lorenz.csv').sort_values(['strategy','t']).reset_index(drop=True)
    independent=pd.read_csv(ROOT/'validation_data'/'nyc_corrected_trajectories.csv').sort_values(['strategy','t']).reset_index(drop=True)
    assert produced.shape==independent.shape and produced.strategy.equals(independent.strategy)
    csv_diffs={k:float(np.max(abs(produced[k]-independent[k]))) for k in produced.columns if k!='strategy'}
    assert max(csv_diffs.values())<1e-10
    produced_dist=pd.read_csv(MODEL/'data'/'nyc_59cd_spatiotemporal.csv').sort_values('cd_code').reset_index(drop=True)
    independent_dist=pd.read_csv(ROOT/'validation_data'/'nyc_corrected_districts.csv').sort_values('cd_code').reset_index(drop=True)
    district_diffs={k:float(np.max(abs(produced_dist[k]-independent_dist[k]))) for k in ['m_post_unc','m_post_deg','m_post_bcmr','lag_unc','lag_bcmr']}
    assert max(district_diffs.values())<1e-10
    data_inventory={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((MODEL/'data').glob('*')) if p.is_file()}
    return {'complete':True,'protocol':protocol,'main_summary_differences_vs_independent_rerun':check,'trajectory_csv_max_abs_differences':csv_diffs,'district_csv_max_abs_differences':district_diffs,'source_data_sha256':data_inventory,
      'scope':'All pipeline experiments recomputed. Timestep convergence established only for the three named main NYC strategies; EWS and steady-state solvers retain separately documented algorithms.'}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--legacy-only',action='store_true'); args=parser.parse_args()
    legacy_results,legacy_raw=run_suite(legacy,'legacy')
    report={'scenario':{'N':59,'T_h':96,'flood_peak':.82,'heat_peak':.62,'dt_h':DTS},'legacy':legacy_results,'archive_reproduction':archive_check(legacy_raw)}
    (ROOT/'validation_data'/'legacy_validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    if args.legacy_only:return
    corrected,raw=run_suite(current,'corrected')
    report['corrected']=corrected
    report['corrected_main_scenarios']=export_corrected(raw)
    report['implementation_checks']=implementation_checks()
    report['parameters_unchanged_from_archive']=bool(current.ModelParams().__dict__ == legacy.ModelParams().__dict__)
    assert report['parameters_unchanged_from_archive']
    report['fixes']=['Evaluate forcing and feedback at every RK4 stage; split forcing/control events.', 'Use dt=0.125 h for all transient pipeline experiments.', 'Use trapezoidal time means for post-shock accessibility and RDG.', 'Record actual algebraic accessibility/load in overload ablation instead of fictitious constants.', 'Export censoring flags and recovered-only T80 summaries.']
    report['full_pipeline']=pipeline_check()
    report['software']={'python':sys.version.split()[0],'numpy':np.__version__,'pandas':pd.__version__}
    report['source_sha256']={f:hashlib.sha256((MODEL/f).read_bytes()).hexdigest() for f in ['host_urm_core.py','empirical_urban_data.py','run_experiments.py']}
    table=[]
    for mode,results in [('legacy',legacy_results),('corrected',corrected)]:
        for strategy in STRATEGIES:
            for dt in DTS:
                table.append({'implementation':mode,'strategy':strategy,'dt_h':dt,**{k:results[strategy][str(dt)][k] for k in METRICS}})
    pd.DataFrame(table).to_csv(ROOT/'validation_data'/'timestep_convergence.csv',index=False)
    report['interpretation']={
      'empirical_validation':False,
      'cbf_derivative_constraint_implemented':False,
      'budget_feasible_in_tested_trajectories':True,
      'strict_accessibility_and_overload_invariance':False,
      'reason':'The controller normalizes nonnegative heuristic scores; it has no h-dot constraints or feasible-set projection. Full-event trajectories violate both reference targets.',
      'remaining_limitations':['Inputs lack independent observational provenance.','Timestep convergence checks cover the three named NYC strategies. Full-pipeline rerun status and separate EWS/steady-state algorithms are recorded in full_pipeline.','No statistical confidence intervals arise from deterministic timestep refinement.','State clipping remains part of the numerical implementation.']}
    (ROOT/'science_validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    text=['SCIENCE VALIDATION: numerical implementation and model scope','Archived inputs and parameters were not tuned.','Legacy dt=0.5 output reproduces the archived summary/CSV to numerical roundoff.','']
    for strategy in STRATEGIES:
        z=corrected[strategy]; text.append(strategy)
        for dt in DTS:
            m=z[str(dt)];text.append(f'  dt={dt}: loss={m["resilience_loss"]:.9f}, RDG={m["RDG"]:.9f}, T80={m["T80"]:.3f}')
        text.append('  Comparison: '+json.dumps(z['grid_comparison']))
    text += ['', 'Budget non-negativity and sum<=1.6 passed for all tested trajectories. This is not a CBF certificate.',
      'The algorithm contains no barrier derivative constraint and full-event accessibility and load violations remain.',
      'Corrected main-scene independent reruns are in validation_data/. All pipeline source data are separately regenerated in source_model/data; original data are retained in source_model/archive/data.',
      'Full-pipeline rerun complete: '+str(report['full_pipeline']['complete']),
      'EWS remains Euler dt=0.25 h; full constant-stress steady model remains Euler dt=0.35 h; reduced steady model remains RK4 dt=0.25 h. Their timestep convergence was not established by these main-scene checks.',
      'No empirical calibration or observed-event validation was performed.']
    (ROOT/'science_validation.txt').write_text('\n'.join(text)+'\n',encoding='utf-8')
    print('Validation report and corrected NYC outputs written.',flush=True)
if __name__=='__main__':main()
