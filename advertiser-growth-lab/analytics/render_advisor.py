"""Render client-ready planning memos from advisor JSON, not live client reviews."""
import json
from diagnostics import ROOT,RESULTS
def money(v):return f'₹{v/100000:,.2f}L'
def render(obj):
    lines=['# Client-ready account strategy memos — fictional advertisers','**Independent portfolio simulation, not client communications or implemented advice.** Each plan contains proposed work; no spend is authorized, no real client has approved it, no results have been achieved. Overlapping CVR-recovery sensitivities are not additive.','Snapshot: '+obj['snapshot_id']]
    for account in sorted(obj['accounts'],key=lambda a:a['account_priority']):
        aid=account['account_id'];lines += [f"\n## {account['name']} — priority {account['account_priority']}",f"Objective: {account['objective']}",f"**Commercial stance:** {account['decision']}. Base modeled media target gap {money(account['forecast_media_target_gap_inr'])}; downside hypothetical contribution {money(account['downside_hypothetical_incremental_contribution_inr'])}. Actual relationship health is unassessed.",f"**Sponsor:** {account['stakeholder']} (illustrative role). {account['account_plan']}"]
        for r in [r for r in obj['recommendations'] if r['account_id']==aid]:
            lines += [f"\n### {r['account_rank']}. {r['title']}",f"**Action ID:** {r['recommendation_id']} · Tier {r['tier']} · {r['kind']} · Owner: {r['owner']} · Review by day {r['due_day']}",f"**Why:** {r['commercial_problem']}",f"**Proposed action:** {r['action']}",f"**Success criterion:** {r['expected_outcome']['criterion']}",f"**Dependencies:** {', '.join(r['dependencies']) or 'None (actual measurement and commercial gates still apply)'}",f"**Exposed recent campaign media:** {money(r['commercial_exposure']['recent_4week_media_spend_inr'])}; non-additive scenario value sensitivity {money(r['commercial_exposure']['reference_cvr_recovery_net_value_sensitivity_inr'])}. No incremental media requested."]
            kpi=r['expected_outcome'].get('numeric_acceptance_target')
            if kpi:
                fmt=lambda v: ('Unmeasured' if v is None else f'{v*100:.2f}%' if kpi['unit']=='fraction' else f'₹{v:.2f}')
                lines += [f"**Acceptance threshold, not forecast:** {kpi['metric']}: current {fmt(kpi['current'])}, {kpi['direction'].replace('_',' ')} {fmt(kpi['target'])}."]
            if r['product']:lines += [f"**Product:** {r['product']} · {r['product_readiness']} · fit: {r['product_fit']}",f"**Measurement:** {r['product_measurement']}",f"**Risks:** {r['product_risks']}"]
            for v in r['evidence'][:4]:
                val=json.dumps(v['value'],ensure_ascii=False,sort_keys=True,allow_nan=False)
                lines+=[f"- Evidence: `{v['file']}` / `{v['selector']}` / {v['metric']}: {val}"]
        lines+=['','Decision at review: agree evidence and responsible owner; do not claim implementation, causal uplift or confirmed budget. Revisit after lag and approved experiments.']
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    (ROOT/'docs/phase8-client-strategy-memos.md').write_text(render(json.loads((RESULTS/'advisor.json').read_text())),encoding='utf-8')
