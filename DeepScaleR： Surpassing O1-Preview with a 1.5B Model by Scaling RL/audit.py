from collections import Counter, defaultdict
from pathlib import Path
import json, re, hashlib
data = json.loads(Path('deep.json').read_text())
groups = defaultdict(list)
for i, row in enumerate(data, 1):
    groups[row['problem']].append((i, row['answer']))
conflicts = {}
for key, pairs in groups.items():
    values = Counter(int(v) for _, v in pairs if re.fullmatch(r'-?[0-9]+', v))
    if len(values) > 1:
        conflicts[key] = dict(rows=pairs, counts=values, lower_bound=values.total()-max(values.values()))
matches = {}
for row in map(json.loads,Path('m500.jsonl').read_text().splitlines()):
    if row['problem'] in groups:
        matches[row['unique_id']] = dict(problem=row['problem'], answer=row['answer'], train=groups[row['problem']])
summary = dict(train=len(data), unique_questions=len(groups), unique_pairs=len({(r['problem'],r['answer']) for r in data}), conflicts=len(conflicts), lower_bound=sum(x['lower_bound'] for x in conflicts.values()), overlap=len(matches))
print(summary)
Path('audit.json').write_text(json.dumps(dict(summary=summary, hashes={f:hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in ['deep.json','m500.jsonl']}, matches=matches, conflicts=conflicts), indent=2))
report = json.loads(Path("audit.json").read_text())
report["conflicts"] = list(report["conflicts"].values())
for record in report["matches"].values():
    record.pop("problem")
Path("conflicts.json").write_text(json.dumps(report, indent=2))
