"""The graph list the harness actually ran (harness_out/result.json, target.params.graphs) is the checked list
tools/geng_6_20.json concatenated by order 6, 8, ..., 20, graph by graph. Also compare the run's
claim with the artifact accepted by verifier/verify.py; fail on any mismatch.
usage: py -3.12 tools/params_identity.py   (from the problem folder)"""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
target = json.loads((root / 'harness_out' / 'result.json').read_text(encoding='utf-8'))['target']
ran = target['params']['graphs']
params = json.loads((root / 'harness_out' / 'params.json').read_text(encoding='utf-8'))['graphs']
artifact = json.loads((root / 'harness_out' / 'artifacts' / 'claim' / 'result.json').read_text(encoding='utf-8'))['value']
lists = {int(k): v for k, v in json.loads((root / 'tools' / 'geng_6_20.json').read_text(encoding='utf-8')).items()}
checked = [g for n in sorted(lists) for g in lists[n]]
digest = lambda graphs: hashlib.sha256('\n'.join(graphs).encode()).hexdigest()
print('graphs in the run:', len(ran), 'sha256 of the newline-joined list', digest(ran))
print('graphs in tools/geng_6_20.json (orders 6..20 joined):', len(checked), 'sha256', digest(checked))
print('identical, same order:', ran == checked)
print('verifier params equal the run inputs:', params == ran)
print('run target.claim.value equals verified artifact value:', target['claim']['value'] == artifact)
print('artifact characters:', len(artifact), 'sha256:', hashlib.sha256(artifact.encode()).hexdigest())
assert ran == checked == params, 'graph inputs differ'
assert isinstance(artifact, str) and target['claim']['value'] == artifact, 'claim strings differ'
assert len(artifact) == 2 * len(checked), 'claim length differs'
