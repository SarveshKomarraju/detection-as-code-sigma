import json
from sigma.backends.sqlite import sqlite
from sigma.collection import SigmaCollection
import sqlite3
import re
import sys
import yaml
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
    ruleset = set()
    rulevalues = yaml.safe_load(sigma_yaml)
    detection = rulevalues.get("detection", {})
    for key, value in detection.items():
        if isinstance(value, dict):
            value = [value]
        if isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    for field_modifier in item.keys():
                        ruleset.add(field_modifier.split("|")[0])
    print("Fields used in rule: {}".format(ruleset))
    
    conn = sqlite3.connect(":memory:")
    columns = sorted(set(ruleset) | set(sample.keys()))
    placeholders = ", ".join("?" for _ in columns)

    conn.execute(f"CREATE TABLE logs ({', '.join(columns)});")
    values = tuple(sample.get(col, None) for col in columns)
    conn.execute(f"INSERT INTO logs VALUES ({placeholders})", values)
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