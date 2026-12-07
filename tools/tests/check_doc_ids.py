"""Rule IDs in the JSON example of docs/architecture.md must exist in the registry."""
import json
import re
import sys

kit = sys.argv[1]
ids = {x["id"] for x in json.load(open(kit + "/rules/registry.json", encoding="utf-8"))["rules"]}
text = open(kit + "/docs/architecture.md", encoding="utf-8").read()
fence = "`" * 3
block = text[text.index(fence + "json"):]
block = block[:block.index(fence, 7)]
used = set(re.findall(r'^    "([a-z][a-z.-]*)":', block, re.M))
assert used and used <= ids, used - ids
