"""Seal this subagent's handoff after the fixed common deadline."""
import datetime,hashlib,json,pathlib,runpy
R=pathlib.Path(__file__).resolve().parent
now=datetime.datetime.now().astimezone()
deadline=datetime.datetime.fromisoformat('2026-12-10T19:00:44+08:00')
assert now>=deadline, 'Do not record the common timed round complete before its deadline.'
expected={
    'entry.c':'8748103e0d1d19f51196058162530c98b0a6c59597530fc554eafdf0da7a1b90',
    'parent-50.c':'88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3',
}
for name,digest in expected.items():
    assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest, name
assert (R/'entry.c').stat().st_size==257327
out={
    'observed_completion_time':now.isoformat(),
    'common_deadline':deadline.isoformat(),
    'deadline_reached':True,
    'first_observed_local_activity_approx':'2026-12-10T17:32:50+08:00',
    'scope':'shared rounding representation and requested read-only peer reviews',
    'candidate_sha256':expected['entry.c'],
    'candidate_bytes':257327,
    'candidate_decision':'NEGATIVE_SAME_HOST_PERFORMANCE_RESULT',
    'fivefold_goal_achieved':False,
    'official_target_score':'UNKNOWN',
    'official_full_gate':'UNKNOWN',
    'target_size_cap_status':'UNKNOWN',
    'tracked_jobs_pending':0,
    'git_mutations':0,'ci_dispatches':0,'contest_submissions':0,'external_source_uploads':0,
    'ci_occupancy':0,'token_availability':'UNKNOWN','exact_token_consumption':'UNKNOWN',
    'notes':[
        'The child activity start is approximate and does not claim 90 full minutes of child execution.',
        'All native tests and certificate jobs were completed before closure.',
        'The reduced-modulus peer proof supersedes the historical staircase case analysis.',
        'Latest peer target-data counts and gates are not asserted by this handoff.',
    ],
}
(R/'round-close.json').write_text(json.dumps(out,indent=2))
runpy.run_path(str(R/'write_manifest.py'))
manifest=json.loads((R/'manifest.json').read_text())
for item in manifest['files']:
    data=(R/item['path']).read_bytes()
    assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256'],item['path']
print(json.dumps({'completion':out,'manifest_sha256':hashlib.sha256((R/'manifest.json').read_bytes()).hexdigest(),'inventory_rechecked':len(manifest['files'])},indent=2))
