import csv
import logging
import os
from collections import Counter
from pathlib import Path

os.environ["NLTK_DATA"] = str(Path("nltk_data").resolve())
from instruction_following_eval import evaluation_lib as lib
from langdetect import DetectorFactory

DetectorFactory.seed = 0
logging.disable(logging.ERROR)
rows = lib.read_prompt_list("input_data.jsonl")
for label, reply in [("zero", "0"), ("dot", "."), ("options", "My answer is yes. My answer is no. My answer is maybe.")]:
    mapping = {item.prompt: reply for item in rows}
    count, hits = Counter(), Counter()
    passed = 0
    with open(f"{label}.csv", "w") as f:
        writer = csv.writer(f)
        writer.writerow(["key", "instruction", "instruction_pass", "prompt_pass"])
        for item in rows:
            score = lib.test_instruction_following_strict(item, mapping)
            passed += score.follow_all_instructions
            for kind, ok in zip(item.instruction_id_list, score.follow_instruction_list, strict=True):
                count[kind] += 1
                hits[kind] += ok
                writer.writerow([item.key, kind, ok, score.follow_all_instructions])
    print(label, len(rows), passed, count.total(), hits.total(), +hits)

with open("echo.csv", "w") as f:
    writer = csv.writer(f)
    writer.writerow(["key", "repeat_pass", "prompt_pass"])
    for item in rows:
        if "combination:repeat_prompt" in item.instruction_id_list:
            index = item.instruction_id_list.index("combination:repeat_prompt")
            echo = item.kwargs[index]["prompt_to_repeat"]
            score = lib.test_instruction_following_strict(item, {item.prompt: echo})
            writer.writerow([item.key, score.follow_instruction_list[index], score.follow_all_instructions])
