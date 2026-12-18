import json
from sigma.backends.sqlite import sqlite
from sigma.collection import SigmaCollection
import sqlite3
backend = sqlite.sqliteBackend()
with open('tests.json', 'r', encoding='utf-8') as f:
    tests = json.load(f)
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