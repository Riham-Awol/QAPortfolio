"""Runs checks.sql against one or more PaySim databases and writes the results as JSON.
    python3 run_checks.py out.json db1.sqlite [db2.sqlite ...]"""
import json, re, sqlite3, sys

def checks(path="checks.sql"):
    text = open(path, encoding="utf-8").read()
    for block in re.split(r"\n(?=-- name: )", text):
        m = re.search(r"-- name: (.+)\n-- expect: (.+)\n([\s\S]+)", block)
        if m: yield m.group(1).strip(), m.group(2).strip(), m.group(3).strip()

def run(db):
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    out = []
    for name, expect, sql in checks():
        cur = c.execute(sql); cols = [d[0] for d in cur.description]; rows = cur.fetchall()
        ok = None if expect.startswith("rows") else (len(rows) == 0)
        out.append({"name": name, "expect": expect, "sql": sql, "columns": cols, "rows": rows[:12], "row_count": len(rows), "passed": ok})
    return out

if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    res = {os.path.basename(db): run(db) for db in sys.argv[2:]}
    json.dump(res, open(sys.argv[1], "w"), indent=1, default=str)
    for db, rs in res.items():
        print(db); [print(f"  {'PASS' if r['passed'] else ('FAIL' if r['passed'] is False else 'INFO')} {r['name']} ({r['row_count']} rows)") for r in rs]
