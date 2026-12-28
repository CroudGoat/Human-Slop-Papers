import csv, random, re
from pathlib import Path
import duckdb

scope = {}
exec(Path("scoring.txt").read_text(), scope)
score = scope["string_match_all"]

def predict(task, text, seed):
    if task == 'cwe':
        words = re.split(r'\d+\. ', text.splitlines()[-2])[1:]
        idx = list(range(len(words)))
        random.Random(seed).shuffle(idx)
        return [words[idx.index(i)].strip() for i in range(10)]
    if task == 'fwe':
        words = text.split('coded words. ',1)[1].split('Question:')[0].split()
        idx = list(range(len(words)))
        random.Random(seed).shuffle(idx)
        return [words[idx.index(int(len(words)*p))] for p in (.70,.80,.85)]
    if task == 'vt':
        return re.findall(r'VAR ([A-Z]{5}) =', text)
    return re.findall(r'One of the special magic \w+ for [^ ]+ is: ([\w-]+)', text)

with open('scores.csv','w') as out:
    writer = csv.writer(out,lineterminator="\n")
    writer.writerow(['task','index','score','set_equal','control_seed43'])
    for path in sorted(Path('.').glob('*.parquet')):
        task = path.stem
        rows = duckdb.read_parquet(str(path)).fetchall()
        results = []
        for i,text,refs,length in rows:
            pred = predict(task,text,42)
            control = predict(task,text,43)
            metrics = [score([' '.join(pred)],[refs]), int(set(pred)==set(refs)),score([' '.join(control)],[refs])]
            writer.writerow([task,i,*metrics])
            results.append(metrics)
        print(task,len(rows),[sum(x)/len(x) for x in zip(*results)])
