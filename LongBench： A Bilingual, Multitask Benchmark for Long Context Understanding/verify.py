import csv
import json
import zipfile
from pathlib import Path

from fuzzywuzzy import fuzz

source = Path("metrics.txt").read_text()
fragment = source[source.index("def code_sim_score"):source.index("def classification_score")]
exec(fragment, globals())
with zipfile.ZipFile("data.zip") as data, open("results.csv", "w") as out:
    writer = csv.writer(out,lineterminator="\n")
    writer.writerow(["split","line","id","score"])
    for split in ["lcc", "repobench-p", "lcc_e", "repobench-p_e"]:
        scores = []
        for n, raw in enumerate(data.open(f"data/{split}.jsonl"), 1):
            row = json.loads(raw)
            answer, = row["answers"]
            score = code_sim_score(answer, answer)
            scores.append(score)
            writer.writerow([split,n,row["_id"],score])
            assert score == int(not any(marker in answer for marker in ["#", "//", chr(96)]))
        print(split, len(scores), scores.count(0))
