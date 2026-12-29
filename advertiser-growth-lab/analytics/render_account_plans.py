"""Render human-readable plans directly from validated Phase 6 JSON."""
import json
from diagnostics import ROOT,RESULTS
def money(x):return f'₹{x/100000:,.2f}L'
def render(obj):
    lines=['# Joint business plans: four fictional advertisers','All values and relationships are simulated; forecasts not commitments. No spend authorization.']
    for a in sorted(obj['accounts'],key=lambda a:a['prioritisation']['rank']):
        q=a['next_quarter'];h=a['health'];s=a['stakeholders'];f=q['forecast']
        lines += [f"\n## {a['name']} — priority {a['prioritisation']['rank']}",f"**Objective:** {a['objective']}. **Risk:** {h['retention_risk']} ({h['score']}/100 analytic score; relationship unassessed).",'','| KPI | Historical synthetic actual | Next-quarter target | Downside | Base | Upside |','|---|---:|---:|---:|---:|---:|']
        for k,n in [('ads_spend_inr','Media spend'),('total_business_net_revenue_inr','Business net revenue'),('new_customers','New customers')]:
            fmt=(lambda x:f'{x:,.0f}') if k=='new_customers' else money
            lines.append('| '+' | '.join([n,fmt(a['history'][k]),fmt(q['targets'][k])]+[fmt(q['forecast_vs_target'][t][k]['forecast']) for t in ('downside','base','upside')])+' |')
        r=a['opportunities'][0];lines += ['',f"**Commercial assessment:** downside hypothetical incremental contribution {money(f['downside']['hypothetical_incremental_contribution'])}. Same-spend full repair bundle modeled attributed-revenue difference {money(r['illustrative_same_spend_attributed_revenue_change_inr'])}, contribution difference {money(r['illustrative_same_spend_incremental_contribution_change_inr'])}, assumed repair cost {money(r['assumed_remediation_cost_inr'])}. No observed causal effect, no strict growth certification, no qualified incremental media.",f"**Discovery:** {s['discovery']}","",f"**Objection:** {s['objection']} **Response:** {s['response']}","", '| Stakeholder | Rhythm | Decision request |','|---|---|---|']
        for c in s['cadence']:lines.append(f"| {c['role']} | {c['meeting']} | {c['ask']} |")
        lines+=['','| Window | Owner | Deliverable | Success and gate |','|---|---|---|---|']
        for r in a['roadmap_90_day']:lines.append(f"| {r['window']} | {r['owner']} | {r['deliverable']} | {r['success']}; {r['gate']} |")
        lines+=['','| Opportunity | Stage | Next action |','|---|---|---|']
        for o in a['opportunities']:lines.append(f"| {o['title']} | {o['stage']} | {o['next_action']} |")
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    (ROOT/'docs/phase6-joint-business-plans.md').write_text(render(json.loads((RESULTS/'account_growth.json').read_text())),encoding='utf-8')
