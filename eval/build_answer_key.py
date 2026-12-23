"""Run every answer_sql in questions.yaml against the warehouse and write the answer key."""
import csv
import decimal
import pathlib

import duckdb
import yaml

ROOT = pathlib.Path(__file__).resolve().parent
DB = ROOT.parent / "dbt_project" / "warehouse.duckdb"

questions = yaml.safe_load((ROOT / "questions.yaml").read_text())["questions"]
con = duckdb.connect(str(DB), read_only=True)

rows = []
for q in questions:
    value = con.execute(q["answer_sql"]).fetchone()[0]
    if isinstance(value, (float, decimal.Decimal)):
        value = round(float(value), 4)
    rows.append({"id": q["id"], "level": q["level"], "question": q["question"].strip(), "answer": value})
    print(f"{q['id']:<4} {q['level']:<11} {value}")

with open(ROOT / "answer_key.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["id", "level", "question", "answer"])
    writer.writeheader()
    writer.writerows(rows)

print(f"\nWrote {len(rows)} answers to {ROOT / 'answer_key.csv'}")
