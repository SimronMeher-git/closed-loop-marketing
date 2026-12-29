"""Preregistered experiment proposals and independently generated simulation fixtures.
All fixture assignments/outcomes synthetic; no real experiment executed.
"""
import argparse,json,math,itertools
import numpy as np
from scipy.stats import norm,chi2,fisher_exact,t
from diagnostics import RESULTS,read
from measurement import run as measure,SOURCE
FAMILY_ALPHA=.05
FAMILY_SIZE=4 # four repair hypotheses; separate exploratory lift proposals not executed
ALPHA=FAMILY_ALPHA/FAMILY_SIZE
POWER=.8
def probability(p,strict=False):
    if not isinstance(p,(int,float)) or not math.isfinite(p) or not (0<p<1 if strict else 0<=p<=1):raise ValueError('invalid probability')
    return p
def sample_size(p0,p1,alpha=ALPHA,power=POWER):
    """Equal allocation, normal approximation, two-sided difference in proportions."""
    probability(p0,True);probability(p1,True);probability(alpha,True);probability(power,True)
    if p1<=p0 or power<=.5:raise ValueError('positive MDE and power > .5 required')
    p=(p0+p1)/2
    return math.ceil((norm.ppf(1-alpha/2)*math.sqrt(2*p*(1-p))+norm.ppf(power)*math.sqrt(p0*(1-p0)+p1*(1-p1)))**2/(p1-p0)**2)
def wilson(k,n,alpha):
    p=k/n;z=norm.ppf(1-alpha/2);den=1+z*z/n
    mid=(p+z*z/(2*n))/den;hw=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0.,mid-hw),min(1.,mid+hw)
def validate_counts(k,n):
    if isinstance(k,bool) or isinstance(n,bool) or not isinstance(k,(int,np.integer)) or not isinstance(n,(int,np.integer)) or n<=0 or k<0 or k>n:raise ValueError('invalid binary counts')
def two_proportions(c_k,c_n,t_k,t_n,alpha=ALPHA):
    validate_counts(c_k,c_n);validate_counts(t_k,t_n);probability(alpha,True)
    pc=c_k/c_n;pt=t_k/t_n;delta=pt-pc;pool=(c_k+t_k)/(c_n+t_n)
    se=math.sqrt(pool*(1-pool)*(1/c_n+1/t_n))
    if min(c_n*pool,c_n*(1-pool),t_n*pool,t_n*(1-pool))<5:
        p=float(fisher_exact([[c_k,c_n-c_k],[t_k,t_n-t_k]]).pvalue);method='Fisher exact two-sided'
    else:p=float(2*norm.sf(abs(delta/se))) if se else 1.;method='pooled two-proportion z-test'
    cl,ch=wilson(c_k,c_n,alpha);tl,th=wilson(t_k,t_n,alpha)
    # Newcombe hybrid Wilson difference interval, valid also at extreme proportions.
    ci=[max(-1,delta-math.hypot(pt-tl,ch-pc)),min(1,delta+math.hypot(th-pt,pc-cl))]
    return dict(control_rate=pc,treatment_rate=pt,absolute_lift=delta,relative_lift=delta/pc if pc else None,p_value=p,confidence_level=1-alpha,absolute_lift_ci=ci,test=method)
def srm(c,t,n_expected_share=.5):
    validate_counts(c,c+t);validate_counts(t,c+t);probability(n_expected_share,True)
    n=c+t;ec=n*n_expected_share;et=n-ec
    if min(ec,et)<5:raise ValueError('SRM chi-square expected count too small')
    stat=(c-ec)**2/ec+(t-et)**2/et
    return float(chi2.sf(stat,1))
def mean_diff(control,treatment,alpha=ALPHA):
    """Welch mean difference CI. Arrays include zero value/outcome for nonconverters."""
    a=np.asarray(control,dtype=float);b=np.asarray(treatment,dtype=float)
    if a.ndim!=1 or b.ndim!=1 or len(a)<2 or len(b)<2 or not np.isfinite(a).all() or not np.isfinite(b).all():raise ValueError('invalid unit-level values')
    va=a.var(ddof=1)/len(a);vb=b.var(ddof=1)/len(b);d=float(b.mean()-a.mean());se=math.sqrt(va+vb)
    if not se:return dict(mean_difference=d,ci=[d,d],method='degenerate constant fixture')
    df=(va+vb)**2/(va**2/(len(a)-1)+vb**2/(len(b)-1))
    hw=float(t.ppf(1-alpha/2,df))*se
    return dict(mean_difference=d,ci=[d-hw,d+hw],method='Welch t interval, independent units')
def evaluate(control,treatment,*,planned_per_arm,mde_relative,expected_share=.5,alpha=ALPHA,repair_cost=0,missing_outcomes=0,mature=True):
    """ITT, fixed horizon, no post-randomization exclusions and no real campaign approval."""
    probability(alpha,True)
    if not isinstance(planned_per_arm,int) or planned_per_arm<2 or not math.isfinite(mde_relative) or mde_relative<=0 or not math.isfinite(repair_cost) or repair_cost<0:raise ValueError('invalid preregistration')
    if isinstance(missing_outcomes,bool) or not isinstance(missing_outcomes,int) or missing_outcomes<0:raise ValueError('invalid missing outcome count')
    def arm(a):
        ids=a['ids'];y=np.asarray(a['converted']);net=np.asarray(a['net_value'],dtype=float);cost=np.asarray(a['media_cost'],dtype=float);margin=float(a['margin'])
        if len(ids)!=len(y) or y.ndim!=1 or len(y)<2 or net.shape!=y.shape or cost.shape!=y.shape or len(set(ids))!=len(ids) or not np.isin(y,[0,1]).all() or not np.isfinite(net).all() or not np.isfinite(cost).all() or (net<0).any() or (cost<0).any() or (net[y==0]!=0).any() or not 0<margin<=1:raise ValueError('invalid arm observations')
        return y,net,cost,margin
    c,cn,cc,cm=arm(control);b,bn,bc,bm=arm(treatment)
    if set(control['ids'])&set(treatment['ids']) or cm!=bm:raise ValueError('duplicate assignment or inconsistent margins')
    primary=two_proportions(int(c.sum()),len(c),int(b.sum()),len(b),alpha)
    sr=srm(len(c),len(b),expected_share);scale=len(b)/len(c)
    # ITT difference per randomized person scaled to treatment size; fixed repair cost charged once.
    revenue=mean_diff(cn,bn,alpha);profit=mean_diff(cn*cm-cc,bn*bm-bc-repair_cost/len(b),alpha)
    inc=primary['absolute_lift']*len(b)
    media_delta=float(bc.sum()-cc.sum()*scale)
    inc_rev=revenue['mean_difference']*len(b);inc_prof=profit['mean_difference']*len(b)
    if missing_outcomes or sr<.01:decision='INVALID_QA'
    elif not mature or min(len(c),len(b))<planned_per_arm:decision='INCONCLUSIVE_SAMPLE_OR_LAG'
    elif primary['absolute_lift_ci'][1]<0 and primary['p_value']<alpha:decision='NEGATIVE_EFFECT'
    elif primary['p_value']>=alpha or primary['absolute_lift_ci'][0]<=0:decision='INCONCLUSIVE'
    elif primary['relative_lift'] is None or primary['relative_lift']<mde_relative:decision='BELOW_COMMERCIAL_MDE'
    elif profit['ci'][0]<0:decision='GUARDRAIL_NOT_MET'
    else:decision='PASS_SIMULATED'
    return dict(decision=decision,control_n=len(c),treatment_n=len(b),control_conversions=int(c.sum()),treatment_conversions=int(b.sum()),sample_ratio_mismatch_p=sr,missing_outcomes=missing_outcomes,mature=mature,planned_per_arm=planned_per_arm,primary=primary,estimated_incremental_outcomes=inc,estimated_incremental_outcomes_ci=[v*len(b) for v in primary['absolute_lift_ci']],estimated_incremental_net_revenue=inc_rev,estimated_incremental_net_revenue_ci=[v*len(b) for v in revenue['ci']],incremental_media_cost=media_delta,incremental_repair_cost=repair_cost,estimated_incremental_contribution=inc_prof,estimated_incremental_contribution_ci=[v*len(b) for v in profit['ci']],incremental_media_roas=inc_rev/media_delta if media_delta>0 else None,incremental_media_cpa=media_delta/inc if media_delta>0 and inc>0 else None,decision_scope='Synthetic ITT only; no actual spend authorized',actual_experiment=False,spend_authorized=False)
REPAIR={
'A01':('Mobile checkout improvement','Eligible mobile visitors randomized once; hold ad acquisition mix and pricing fixed','Existing mobile checkout','Fewer validated checkout steps and error fixes','Mobile completed order per assigned visitor','mobile','Protect mobile checkout error rate, refund rate and desktop spillover; incremental contribution after implementation cost'),
'A02':('Product feed remediation pilot','Randomize mutually exclusive product-category clusters matched by history; avoid SKU overlap; no user-level z-test on clusters','Existing compliant feed fields; no withholding mandatory fixes','Improved titles, images and attributes on already compliant items','Completed new-buyer outcome per eligible cluster','all','Feed approval ≥95%; commission margin and stock/service levels protected; cluster inference'),
'A03':('Serviceability targeting repair','After CRM measurement QA, randomly assign eligible independent traffic/users only where feasible; otherwise matched geo clusters','Current eligible search settings','Serviceable geographic/query restrictions with equivalent other settings','Completed paid booking per assigned eligible unit','all','Absolute matched tracking gap ≤5%; service availability and booking quality; cluster inference if geo'),
'A04':('Trial activation A/B test','Eligible trial users randomized once, before onboarding treatment; retain all assigned users','Current trial onboarding','Revised course onboarding sequence and reminders','First paid subscription per assigned trial user','all','Guardrail refund/churn, consent and contribution after onboarding cost')}
def cluster_sensitivity(independent_n,cluster_size=100,iccs=(.01,.05,.10)):
    """Illustrative equal-sized-cluster design effect; not final cluster power."""
    if independent_n<=0 or cluster_size<2:raise ValueError('invalid sample assumptions')
    result=[]
    for icc in iccs:
        probability(icc)
        de=1+(cluster_size-1)*icc
        result.append(dict(icc=icc,assumed_cluster_size=cluster_size,design_effect=de,approx_clusters_per_arm=math.ceil(independent_n*de/cluster_size)))
    return result
def paired_cluster_randomization(differences):
    """Exact two-sided sign-flip randomization test for independently randomized matched pairs.
    Pair-level rates weighted equally; assumes exposure sizes comparable and prespecified.
    """
    x=np.asarray(differences,dtype=float)
    if x.ndim!=1 or not 2<=len(x)<=18 or not np.isfinite(x).all():raise ValueError('requires 2–18 finite matched-pair differences')
    observed=float(x.mean())
    vals=[abs(float(np.dot(sign,x)/len(x))) for sign in itertools.product((-1,1),repeat=len(x))]
    p=sum(v>=abs(observed)-1e-12 for v in vals)/len(vals)
    return dict(pairs=len(x),mean_pair_rate_difference=observed,exact_two_sided_p=p,assignments=len(vals),analysis='Pair-level exact sign-flip test; not individual-level z-test',actual_experiment=False)
def plans(measurement,accounts):
    output=[]
    for a in measurement['accounts']:
        aid=a['account_id'];c=accounts[aid];cfg=REPAIR[aid];recent=a['recent']
        proxy=(next(d['recent'] for d in a['device'] if d['device']=='mobile') if cfg[5]=='mobile' else recent)
        # Click or intent counts are planning proxies only, not unique eligible users.
        p0=proxy['step_rates']['verified_outcomes'] if aid=='A04' else proxy['click_to_outcome']
        p1=min(.999,p0*1.15);n=sample_size(p0,p1)
        clustered=aid=='A02'
        output.append(dict(experiment_id=aid+'-R',account_id=aid,type='repair experiment',title=cfg[0],hypothesis='Treatment improves '+cfg[4]+' by at least 15% relative without harming commercial guardrails.',randomization=cfg[1],control=cfg[2],treatment=cfg[3],primary=cfg[4],guardrails=cfg[6],control_rate_proxy=p0,relative_mde=.15,absolute_mde=p1-p0,alpha=ALPHA,power=POWER,independent_unit_n_per_arm=None if clustered else n,illustrative_independent_unit_reference_n_per_arm=n,required_eligible_units_per_week_if_4_weeks=None if clustered else math.ceil(2*n/4),sample_status='Planning proxy, not confirmed eligible user volume'+('; cluster ICC/size and power required before launch' if clustered else ''),cluster_design_sensitivity=cluster_sensitivity(n) if clustered else None,statistical_analysis='Cluster-level randomization inference / matched-pair analysis and cluster-based power; not standard individual-level z-test' if clustered else 'ITT two-sided difference in proportions; Newcombe CI; SRM QA; adjusted alpha; Welch interval for unit-level profit',prelaunch='Consent, assignment audit, outcome deduplication, approved scope, baseline eligible-user rate and volume, no overlapping test',planned_enrolment_weeks=4,conversion_lag_days=a['plan']['lag_days'],status='PROPOSED_NOT_EXECUTED',source=SOURCE['experiment']))
        # Holdout with lower relative MDE on first new customer event, planning proxy only.
        p0=recent['counts']['verified_new_customers']/recent['counts']['clicks'];p1=min(.999,p0*1.20);n=sample_size(p0,p1,alpha=.05)
        output.append(dict(experiment_id=aid+'-L',account_id=aid,type='incrementality / holdout',title='Incremental new customer lift from candidate media',hypothesis='Ad eligibility produces a positive incremental new-customer effect and contribution after incremental media cost; 20% relative MDE for planning.',randomization='Eligible user-based randomized holdout if platform/account eligibility verified; otherwise prepowered matched geo cluster design, no user-level inference',control='Not eligible for candidate media exposure; other media and promotions held constant',treatment='Eligible for candidate media; exposure not guaranteed; analyse randomized assignment',primary='Verified first-time completed business outcome per assigned eligible unit',guardrails='Incremental net revenue × variable margin − incremental media/repair cost; service capacity, consent, refund/churn, contamination; no expansion if conservative bound negative',control_rate_proxy=p0,relative_mde=.20,absolute_mde=p1-p0,alpha=.05,power=POWER,independent_unit_n_per_arm=n,illustrative_independent_unit_reference_n_per_arm=n,required_eligible_units_per_week_if_4_weeks=math.ceil(2*n/4),sample_status='Click-derived proxy only; holdout population may have very different rate. Separate prospective protocol; correct multiplicity if joint tests.',statistical_analysis='ITT user-level lift if randomized users, otherwise cluster randomization or matched-geo analysis; no causal claim from attribution',prelaunch='Verify Conversion Lift availability with Google account team; power with eligible unit count, approve study, no parallel overlap, verify assignment and conversion lag',planned_enrolment_weeks=4,conversion_lag_days=a['plan']['lag_days'],status='PROPOSED_NOT_EXECUTED',source=SOURCE['lift']))
    return output
def fixture(aid,nc,nt,p0,p1,cost_c,cost_t,seed,accounts,repair_cost=0):
    rng=np.random.default_rng(seed);a=accounts[aid];value=float(a['order_value'])*float(a['revenue_share']);margin=float(a['variable_margin'])
    def make(n,p,c,arm):
        y=rng.binomial(1,p,n);v=y*value*rng.lognormal(-.5*.15**2,.15,n)
        return dict(ids=[f'{aid}-{arm}-{i}' for i in range(n)],converted=y,net_value=v,media_cost=np.repeat(c,n),margin=margin)
    out=evaluate(make(nc,p0,cost_c,'C'),make(nt,p1,cost_t,'T'),planned_per_arm=5000,mde_relative=.15,repair_cost=repair_cost)
    return dict(account_id=aid,fixture_seed=seed,fixture_independent_users=True,fixture_inputs=dict(control_probability=p0,treatment_probability=p1,control_media_cost_per_unit=cost_c,treatment_media_cost_per_unit=cost_t),**out)
def monte_carlo_validation(seed=707,replicates=2000):
    # Independent binomial draws at preregistered sample size. This checks the planned
    # two-sided primary test, not the composite profitability decision.
    rng=np.random.default_rng(seed);p0=.05;p1=.06;n=sample_size(p0,p1);result=[]
    for label,p in [('null',p0),('alternative',p1)]:
        a=rng.binomial(n,p0,replicates);b=rng.binomial(n,p,replicates)
        count=sum(two_proportions(int(x),n,int(y),n)['p_value']<ALPHA for x,y in zip(a,b))
        result.append(dict(case=label,replicates=replicates,n_per_arm=n,rejections=count,rate=count/replicates,monte_carlo_95_ci=wilson(count,replicates,.05)))
    return dict(seed=seed,planned_alpha=ALPHA,planned_power=POWER,results=result,note='Synthetic Bernoulli test size/power only; not real advertiser lift and not composite decision power.')
def run():
    m=measure();accounts={a['account_id']:a for a in read('advertisers.csv')};rp=plans(m,accounts)
    # Standalone independent-unit statistical fixtures, not proposed account experiment results.
    sims=[fixture('A01',20000,20000,.05,.065,10,10,701,accounts,10000),
          fixture('A02',10000,13000,.05,.07,7,7,702,accounts),
          fixture('A03',20000,20000,.06,.045,12,12,703,accounts),
          fixture('A04',20000,20000,.05,.07,12,100,704,accounts)]
    cluster_fixture=paired_cluster_randomization([.012,.008,.016,.010,.004,.011,.006,.013]);obj=dict(proposed_experiments=rp,synthetic_statistical_fixtures=sims,synthetic_cluster_fixture=cluster_fixture,monte_carlo_primary_validation=monte_carlo_validation(),actual_experiments_executed=0,scope='Fixture results test the statistical decision engine; not executions of proposed experiments. A02 fixture is SRM test, not cluster inference.',multiplicity='Four repair primaries Bonferroni alpha=.0125; future lift studies use stand-alone alpha=.05 subject to protocol-level multiplicity adjustment')
    (RESULTS/'experiments.json').write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n');return obj
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--account',choices=('A01','A02','A03','A04'));args=p.parse_args();r=run()
    if args.account:print(json.dumps({'plans':[x for x in r['proposed_experiments'] if x['account_id']==args.account],'fixtures':[x for x in r['synthetic_statistical_fixtures'] if x['account_id']==args.account]},indent=2))
    else:print([(s['account_id'],s['decision'],s['primary']['relative_lift']) for s in r['synthetic_statistical_fixtures']])
