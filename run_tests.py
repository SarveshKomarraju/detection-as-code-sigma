import json
from sigma.backends.sqlite import sqlite
from sigma.collection import SigmaCollection
import sqlite3
import re
import sys
backend = sqlite.sqliteBackend()
def regexp(pattern, text):
        return re.search(pattern, text) is not None
with open('tests.json', 'r', encoding='utf-8') as f:
    tests = json.load(f)
failed = False
for test in tests:
    print(test["rule"])
    print(test["sample"])
    with open(test["rule"], 'r', encoding='utf-8') as f:
        sigma_yaml = f.read()
    rule = SigmaCollection.from_yaml(sigma_yaml)
    queries = backend.convert(rule)
    query = queries[0]
    with open(test["sample"], 'r', encoding='utf-8') as f:
        sample = json.load(f)
    print(sample.keys())
    conn = sqlite3.connect(":memory:")
    logs = sample.keys()
    conn.execute("CREATE TABLE logs ({});".format(", ".join(logs)))
    conn.execute("INSERT INTO logs VALUES ({});".format(", ".join(["?"] * len(logs))), tuple(sample.values()))
    conn.create_function("REGEXP", 2, regexp)
    rows = conn.execute(query).fetchall()
    if rows == []:
        print("False")
        matched = False
    else:
        print("True")
        matched = True
    if matched != test["expected_match"]:
        print("FAIL")
        print(test["sample"])
        failed = True
    else:
        print("PASS")
        print(test["sample"])
if failed:
    sys.exit(1)
