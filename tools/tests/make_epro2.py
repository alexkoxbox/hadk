"""A synthetic .epro2 with traps for the easyeda/audit.py regression (no live projects).

Traps: two designs (legacy without a board), ATTR tombstone (R9 deleted), duplicate footprint title with different
uuids, PAD_NET conflict (D2.1), pin without a net (D2.2), TP on the bottom layer, unknown layer (X5),
board component without a schematic (X5).
"""
import json
import sys
import zipfile

recs = []
tick = [0]


def rec(typ, rid, body):
    tick[0] += 1
    recs.append((json.dumps({"type": typ, "ticket": tick[0], "id": rid}), body if isinstance(body, str) else json.dumps(body)))


def doc(dtype, uuid):
    rec("DOCHEAD", "h-" + uuid, {"docType": dtype, "uuid": uuid})


def pad(fid, n, x, drill=30, size=60):
    rec("PAD", f"{fid}-p{n}", {"num": str(n), "centerX": x, "centerY": 0,
                                "hole": {"width": drill, "height": drill}, "defaultPad": {"width": size, "height": size}})


def attr(rid, parent, key, value):
    rec("ATTR", rid, {"parentId": parent, "key": key, "value": value})


doc("FOOTPRINT", "fpA"); rec("META", "META", {"title": "FP-2PIN"}); pad("fpA", 1, -50); pad("fpA", 2, 50)
doc("FOOTPRINT", "fpB"); rec("META", "META", {"title": "FP-2PIN"}); pad("fpB", 1, -100); pad("fpB", 2, 100)
doc("FOOTPRINT", "fpT"); rec("META", "META", {"title": "TESTPOINT"}); pad("fpT", 1, 0)
doc("DEVICE", "devD"); rec("META", "META", {"title": "diode", "attributes": {"Footprint": "fpA"}})
doc("BOARD", "b1"); rec("META", "META", {"title": "board"})
doc("SCH", "s1"); rec("META", "META", {"title": "main", "board": "b1"})
doc("SCH", "s2"); rec("META", "META", {"title": "legacy", "board": "b2"})
doc("SCH_PAGE", "p1"); rec("META", "META", {"title": "01", "schematic": "s1"})
for cid, des in (("c1", "D1"), ("c2", "D2"), ("c3", "TP1"), ("c4", "R9"), ("c5", "D3")):
    rec("COMPONENT", cid, {"partId": "x", "x": 0, "y": 0})
    attr(f"a-{cid}", cid, "Designator", des)
    attr(f"d-{cid}", cid, "Device", "devD")
rec("ATTR", "a-c4", "")          # tombstone: R9 deleted
rec("COMPONENT", "c4", "")
doc("SCH_PAGE", "p2"); rec("META", "META", {"title": "old", "schematic": "s2"})
rec("COMPONENT", "c9", {"partId": "x"}); attr("a-c9", "c9", "Designator", "LEG1")
doc("PCB", "pcb1"); rec("META", "META", {"title": "PCB", "board": "b1"})
for cid, des, fp, layer in (("k1", "D1", "fpA", 1), ("k2", "D2", "fpB", 1), ("k3", "TP1", "fpT", 2), ("k4", "X5", "fpA", 7), ("k5", "D3", "fpMISSING", 1)):
    rec("COMPONENT", cid, {"layerId": layer, "x": 0, "y": 0, "angle": 0})
    attr(f"pa-{cid}", cid, "Designator", des)
    attr(f"pf-{cid}", cid, "Footprint", fp)
rec("PAD_NET", json.dumps(["PAD_NET", "k1", "1", "q1"]), {"padNet": "GND"})
rec("PAD_NET", json.dumps(["PAD_NET", "k1", "2", "q2"]), {"padNet": "SIG"})
rec("PAD_NET", json.dumps(["PAD_NET", "k2", "1", "q3"]), {"padNet": "NETA"})
rec("PAD_NET", json.dumps(["PAD_NET", "k2", "1", "q4"]), {"padNet": "NETB"})   # conflict
rec("PAD_NET", json.dumps(["PAD_NET", "k3", "1", "q5"]), {"padNet": "+5V"})

text = "||".join([recs[0][0]] + [b + "|\n" + h for (h, _), (_, b) in zip(recs[1:], recs[:-1])] + [recs[-1][1]])
with zipfile.ZipFile(sys.argv[1], "w") as zf:
    zf.writestr("FIX.epru", text)
