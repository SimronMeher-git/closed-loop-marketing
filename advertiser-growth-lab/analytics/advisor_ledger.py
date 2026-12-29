"""Local SQLite simulation action ledger. Actor labels are not authenticated users."""
import argparse,json,sqlite3
from datetime import datetime,timezone
from pathlib import Path
from diagnostics import ROOT,RESULTS
from advisor import canonical,digest
TRANSITIONS={'PROPOSED':{'REVIEWED','DEFERRED','CLOSED_NO_ACTION'},'REVIEWED':{'PLAN_DRAFTED','DEFERRED','CLOSED_NO_ACTION'},'PLAN_DRAFTED':{'SIMULATION_CHECKED','DEFERRED','CLOSED_NO_ACTION'},'SIMULATION_CHECKED':{'DEFERRED','CLOSED_NO_ACTION'},'DEFERRED':{'PROPOSED','CLOSED_NO_ACTION'},'CLOSED_NO_ACTION':set()}
REVIEWED={'REVIEWED','PLAN_DRAFTED','SIMULATION_CHECKED'}
def connect(path):
    db=sqlite3.connect(path,timeout=10,isolation_level=None)
    db.row_factory=sqlite3.Row;db.execute('PRAGMA foreign_keys=ON')
    db.executescript((ROOT/'analytics/advisor_ledger.sql').read_text())
    return db
def validate_snapshot(snapshot):
    x=dict(snapshot);claimed=x.pop('snapshot_id',None)
    if claimed!=digest(x):raise ValueError('invalid snapshot digest')
    if snapshot.get('simulation') is not True:raise ValueError('not a simulation snapshot')
    recs=snapshot['recommendations'];ids={r['recommendation_id'] for r in recs}
    if len(ids)!=len(recs) or any(r['spend_authorized'] or r['incremental_media_requested_inr']!=0 or r['status']!='PROPOSED' for r in recs):raise ValueError('invalid recommendation baseline')
    for r in recs:
        if not set(r['dependencies'])<=ids or r['recommendation_id'] in r['dependencies']:raise ValueError('invalid dependency baseline')
    return claimed
def init(db,snapshot):
    sid=validate_snapshot(snapshot)
    db.execute('BEGIN IMMEDIATE')
    try:
        old=db.execute("SELECT value FROM meta WHERE key='snapshot_id'").fetchone()
        if old:
            if old['value']!=sid:raise ValueError('snapshot has changed; create a new ledger, prior history retained')
            verify(db,snapshot)
        else:
            if db.execute('SELECT COUNT(*) FROM recommendation').fetchone()[0]:raise ValueError('unexpected orphan records')
            db.execute("INSERT INTO meta VALUES ('snapshot_id',?)",(sid,))
            for r in snapshot['recommendations']:
                db.execute('INSERT INTO recommendation VALUES (?,?,?,?,?,0)',(r['recommendation_id'],canonical(r),digest(r),'PROPOSED',0))
        db.execute('COMMIT')
    except Exception:
        db.execute('ROLLBACK');raise
def verify(db,snapshot=None):
    meta=db.execute("SELECT value FROM meta WHERE key='snapshot_id'").fetchone()
    if not meta:raise ValueError('ledger not initialized')
    if snapshot is not None:
        sid=validate_snapshot(snapshot)
        if meta['value']!=sid:raise ValueError('snapshot mismatch')
        expected={r['recommendation_id']:digest(r) for r in snapshot['recommendations']}
    else:expected=None
    rows=list(db.execute('SELECT * FROM recommendation ORDER BY id'))
    if expected is not None and {r['id'] for r in rows}!=set(expected):raise ValueError('ledger recommendation coverage mismatch')
    for r in rows:
        payload=json.loads(r['payload'])
        if digest(payload)!=r['payload_hash'] or (expected is not None and expected[r['id']]!=r['payload_hash']) or r['spend_authorized']!=0:raise ValueError('recommendation integrity failure')
        previous=r['payload_hash'];status='PROPOSED';revision=0
        for ev in db.execute('SELECT * FROM action_event WHERE recommendation_id=? ORDER BY revision',(r['id'],)):
            d=dict(ev);d.pop('id');hash_=d.pop('event_hash');revision+=1
            if d['revision']!=revision or d['previous_hash']!=previous or d['from_status']!=status or d['to_status'] not in TRANSITIONS[status] or digest(d)!=hash_:raise ValueError('event chain integrity failure')
            previous=hash_;status=d['to_status']
        if status!=r['status'] or revision!=r['revision']:raise ValueError('ledger state not consistent with events')
    return dict(snapshot_id=meta['value'],recommendations=len(rows),events=db.execute('SELECT COUNT(*) FROM action_event').fetchone()[0],integrity='PASS',scope='Local integrity check; no authentication or tamper-proof guarantees')
def transition(db,snapshot,rid,to_status,expected_revision,actor,note,simulation=False):
    if simulation is not True:raise ValueError('explicit simulation acknowledgement required')
    if not isinstance(expected_revision,int) or isinstance(expected_revision,bool) or expected_revision<0:raise ValueError('invalid expected revision')
    if not isinstance(actor,str) or not actor.strip() or len(actor)>100 or not isinstance(note,str) or len(note.strip())<12 or len(note)>2000:raise ValueError('actor label and substantive evidence note required')
    db.execute('BEGIN IMMEDIATE')
    try:
        verify(db,snapshot)
        r=db.execute('SELECT * FROM recommendation WHERE id=?',(rid,)).fetchone()
        if r is None:raise ValueError('unknown recommendation')
        if r['revision']!=expected_revision:raise ValueError('stale revision; reload before editing')
        if to_status not in TRANSITIONS[r['status']]:raise ValueError('invalid status transition')
        # Dependency review is needed for plan drafting/checking, but never clears actual gates.
        payload=json.loads(r['payload'])
        if to_status in ('PLAN_DRAFTED','SIMULATION_CHECKED'):
            for dep in payload['dependencies']:
                state=db.execute('SELECT status FROM recommendation WHERE id=?',(dep,)).fetchone()
                if not state or state['status'] not in REVIEWED:raise ValueError('dependency requires review: '+dep)
        last=db.execute('SELECT event_hash FROM action_event WHERE recommendation_id=? ORDER BY revision DESC LIMIT 1',(rid,)).fetchone()
        event=dict(recommendation_id=rid,revision=expected_revision+1,from_status=r['status'],to_status=to_status,actor_label=actor.strip(),evidence_note=note.strip(),created_at_utc=datetime.now(timezone.utc).isoformat(),previous_hash=last['event_hash'] if last else r['payload_hash'])
        event['event_hash']=digest(event)
        db.execute('INSERT INTO action_event(recommendation_id,revision,from_status,to_status,actor_label,evidence_note,created_at_utc,previous_hash,event_hash) VALUES (?,?,?,?,?,?,?,?,?)',tuple(event[k] for k in ('recommendation_id','revision','from_status','to_status','actor_label','evidence_note','created_at_utc','previous_hash','event_hash')))
        db.execute('UPDATE recommendation SET status=?,revision=? WHERE id=? AND revision=?',(to_status,event['revision'],rid,expected_revision))
        db.execute('COMMIT')
        return dict(**event,scenario_only=True,spend_authorized=False,actual_outcome=None)
    except Exception:
        db.execute('ROLLBACK');raise
def export(db,snapshot):
    integrity=verify(db,snapshot)
    actions=[]
    for r in db.execute('SELECT * FROM recommendation ORDER BY id'):
        p=json.loads(r['payload'])
        actions.append(dict(recommendation_id=r['id'],account_id=p['account_id'],title=p['title'],owner=p['owner'],due_day=p['due_day'],status=r['status'],revision=r['revision'],expected_outcome=p['expected_outcome'],actual_outcome=None,spend_authorized=False,dependencies=p['dependencies']))
    return dict(integrity=integrity,actions=actions,events=[dict(r) for r in db.execute('SELECT * FROM action_event ORDER BY id')],simulation_only=True,notes='REVIEWED/DRAFTED/CHECKED are local planning statuses; no implementation, test execution or client approval asserted. Actor labels are unauthenticated.')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--db',required=True);p.add_argument('--snapshot',default=str(RESULTS/'advisor.json'));sub=p.add_subparsers(dest='cmd',required=True)
    sub.add_parser('init');sub.add_parser('list');sub.add_parser('verify');x=sub.add_parser('transition');x.add_argument('recommendation');x.add_argument('to_status');x.add_argument('--expected-revision',type=int,required=True);x.add_argument('--actor',required=True);x.add_argument('--note',required=True);x.add_argument('--simulation',action='store_true')
    a=p.parse_args();snapshot=json.loads(Path(a.snapshot).read_text());db=connect(a.db)
    try:
        if a.cmd=='init':init(db,snapshot);result=verify(db,snapshot)
        elif a.cmd=='list':result=export(db,snapshot)
        elif a.cmd=='verify':result=verify(db,snapshot)
        else:result=transition(db,snapshot,a.recommendation,a.to_status,a.expected_revision,a.actor,a.note,a.simulation)
        print(json.dumps(result,indent=2,allow_nan=False))
    except (ValueError,sqlite3.Error) as exc:p.error(str(exc))
    finally:db.close()
if __name__=='__main__':main()
