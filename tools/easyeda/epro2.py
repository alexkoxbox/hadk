"""Offline reading of an EasyEDA Pro snapshot (.epro2) — the EasyEDA adapter for the kit's validators.

Extracts FACTS only (process map §9): the components of one design with the attributes of their library
devices, the components of its board, pad nets (PAD_NET), footprint geometry. It invents no expectations.
Any ambiguity is a SnapshotError or an explicit entry in `issues`, never a silent choice.

The .epru format (verified on real EasyEDA Pro projects, 2026):
  a stream `header || body |\\n …`; header = {"type", "ticket", "id"}; DOCHEAD opens a document;
  a JOURNAL: one id has several revisions — the highest ticket wins; an empty body of the last revision =
  the object is deleted (tombstone). Geometry units — mil.
Design model: SCH (schematic) and PCB are linked through BOARD (meta.board); SCH_PAGE → meta.schematic.

Not implemented: schematic connectivity (nets are geometric) — pin nets come from the board only.
"""

import hashlib
import json
import math
import re
import zipfile

MIL_MM = 0.0254


class SnapshotError(Exception):
    pass


def parse_epru(text, member="?"):
    """.epru stream → [{docType, uuid, recs: [(hdr, body)]}]. A broken header — SnapshotError."""
    chunks = text.split("||")
    recs = []
    try:
        hdr = json.loads(chunks[0])
    except ValueError as e:
        raise SnapshotError(f"{member}: broken first header: {e}")
    offset = len(chunks[0])
    for chunk in chunks[1:]:
        cut = chunk.rfind("|\n")
        body, nxt = (chunk, None) if cut == -1 else (chunk[:cut], chunk[cut + 2:])
        recs.append((hdr, body))
        offset += len(chunk) + 2
        if nxt is None:
            break
        try:
            hdr = json.loads(nxt)
        except ValueError as e:
            raise SnapshotError(f"{member}: broken record header near character {offset}: {e}")
    docs, cur = [], None
    for hdr, body in recs:
        if hdr.get("type") == "DOCHEAD":
            try:
                head = json.loads(body)
            except ValueError:
                head = {}
            cur = {"docType": head.get("docType"), "uuid": head.get("uuid"), "recs": []}
            docs.append(cur)
        elif cur is not None:
            cur["recs"].append((hdr, body))
    return docs


def _latest_raw(doc, want_type):
    """id → (ticket, body) of the last revision, tombstones included."""
    best = {}
    for hdr, body in doc["recs"]:
        if hdr.get("type") != want_type:
            continue
        rid = hdr.get("id")
        if isinstance(rid, list):
            rid = json.dumps(rid)
        ticket = hdr.get("ticket", 0)
        if rid not in best or ticket >= best[rid][0]:
            best[rid] = (ticket, body)
    return best


def latest(doc, want_type):
    """id → body of the last revision; deleted ones (tombstones) dropped."""
    return {rid: body for rid, (_, body) in _latest_raw(doc, want_type).items() if body.strip()}


def attrs(doc):
    """(parentId, key) → value. An ATTR tombstone applies by record id, before the value is chosen."""
    best = {}
    for rid, (ticket, body) in _latest_raw(doc, "ATTR").items():
        if not body.strip():
            continue
        try:
            rec = json.loads(body)
        except ValueError:
            continue
        key = (rec.get("parentId"), rec.get("key"))
        if key not in best or ticket >= best[key][0]:
            best[key] = (ticket, rec.get("value"))
    return {k: v for k, (_, v) in best.items()}


def meta_json(doc):
    """The last revision of a document's META."""
    raw = _latest_raw(doc, "META")
    if not raw:
        return {}
    _, body = max(raw.values(), key=lambda tb: tb[0])
    try:
        return json.loads(body) if body.strip() else {}
    except ValueError:
        return {}


def meta_title(doc):
    return meta_json(doc).get("title")


def pad_nets(doc):
    """((componentID, pinNum) → net, conflicts). PAD_NET id = [PAD_NET, componentID, pinNum, padID]."""
    nets, conflicts = {}, {}
    for rid, (_, body) in _latest_raw(doc, "PAD_NET").items():
        if not body.strip():
            continue
        try:
            key = json.loads(rid) if isinstance(rid, str) else rid
            net = json.loads(body).get("padNet")
        except (ValueError, AttributeError):
            continue
        if not isinstance(key, list) or len(key) < 3:
            continue
        key = [str(v) for v in key]
        comp, pin = (key[1], key[2]) if key[0] == "PAD_NET" else (key[0], key[1])
        if (comp, pin) in nets and nets[(comp, pin)] != net:
            conflicts.setdefault((comp, pin), {nets[(comp, pin)]}).add(net)
        nets[(comp, pin)] = net
    return nets, conflicts


def regular_pitch(pads):
    """Row/grid pitch: only if all pads are on one line or in a rectangular grid with one pitch.
    Otherwise None — a "minimum distance" for relays, DB9 or mounting pads is misleading."""
    if len(pads) < 2:
        return None
    nn = set()
    for a in pads:
        d = min(math.hypot(a["x"] - b["x"], a["y"] - b["y"]) for b in pads if b is not a)
        nn.add(round(d, 2))
    return nn.pop() if len(nn) == 1 else None


def footprint_geometry(doc):
    pads = []
    for body in latest(doc, "PAD").values():
        try:
            p = json.loads(body)
        except ValueError:
            continue
        if "centerX" not in p:
            continue
        hole = p.get("hole") or {}
        od = p.get("defaultPad") or {}
        hw, hh = hole.get("width"), hole.get("height") or hole.get("width")
        ow, oh = od.get("width"), od.get("height") or od.get("width")
        ring = None
        if hw and ow and ow > hw and oh > hh and p.get("plated", True):
            ring = round(min((ow - hw) / 2, (oh - hh) / 2) * MIL_MM, 3)
        pads.append({"num": str(p.get("num", "")).strip(),
                     "x": p["centerX"] * MIL_MM, "y": p["centerY"] * MIL_MM,
                     "drill": round(hw * MIL_MM, 3) if hw else None,
                     "pad": round(ow * MIL_MM, 3) if ow else None, "ring": ring})
    if not pads:
        return None
    signal = [p for p in pads if p["num"].isdigit()] or pads
    xs, ys = [p["x"] for p in pads], [p["y"] for p in pads]
    rings = [p["ring"] for p in pads if p["ring"] is not None]
    return {"pads": pads, "n_pads": len(pads),
            "pitch_mm": regular_pitch(signal),
            "drills_mm": sorted(p["drill"] for p in signal if p["drill"]),
            "ring_min_mm": min(rings) if rings else None,
            "span_mm": (round(max(xs) - min(xs), 2), round(max(ys) - min(ys), 2))}


class Snapshot:
    """Facts of one design of a snapshot: schematic, board, footprints, coverage and ambiguities."""

    def __init__(self, path, design=None, pcb=None):
        self.path = path
        self.sha256 = sha256(path)
        self.issues = []
        with zipfile.ZipFile(path) as zf:
            members = sorted(n for n in zf.namelist() if n.endswith(".epru"))
            if not members:
                raise SnapshotError(f"{path}: no .epru inside")
            self.docs = []
            for m in members:
                self.docs.extend(parse_epru(zf.read(m).decode("utf-8"), m))

        self.footprints = {}
        for d in self.docs:
            if d["docType"] != "FOOTPRINT":
                continue
            geo = footprint_geometry(d)
            if d["uuid"] not in self.footprints or (geo and not self.footprints[d["uuid"]]["geo"]):
                self.footprints[d["uuid"]] = {"title": meta_title(d), "geo": geo}

        self.devices = {}
        for d in self.docs:
            if d["docType"] == "DEVICE":
                a = meta_json(d).get("attributes") or {}
                if a or d["uuid"] not in self.devices:
                    self.devices[d["uuid"]] = a

        meta = {d["uuid"]: meta_json(d) for d in self.docs}
        schs = [d for d in self.docs if d["docType"] == "SCH"]
        pcbs = [d for d in self.docs if d["docType"] == "PCB" and latest(d, "COMPONENT")]
        pages = [d for d in self.docs if d["docType"] == "SCH_PAGE"
                 and not any(h.get("type") == "DELETE_DOC" for h, _ in d["recs"])]

        self.designs = []
        for d in schs:
            m = meta[d["uuid"]]
            board_pcbs = [p for p in pcbs if m.get("board") and meta[p["uuid"]].get("board") == m.get("board")]
            mypages = [p for p in pages if meta[p["uuid"]].get("schematic") == d["uuid"]]
            self.designs.append({"uuid": d["uuid"], "title": m.get("title"), "board": m.get("board"),
                                 "pcbs": board_pcbs, "pages": mypages,
                                 "n_comp": sum(len(latest(p, "COMPONENT")) for p in mypages)})
        names = ", ".join(f'"{x["title"]}" ({x["uuid"]})' for x in self.designs)
        if design:
            chosen = [x for x in self.designs if design in (x["uuid"], x["title"], x["board"])]
            if not chosen:
                raise SnapshotError(f"design '{design}' not found; available: {names}")
            chosen = chosen[0]
        else:
            with_pcb = [x for x in self.designs if x["pcbs"]]
            with_comp = [x for x in self.designs if x["n_comp"]]
            pool = with_pcb or with_comp
            if len(pool) > 1:
                raise SnapshotError(f"the snapshot has several designs — give --design: {names}")
            chosen = pool[0] if pool else {"uuid": None, "title": None, "board": None,
                                           "pcbs": [], "pages": pages, "n_comp": 0}
        if pcb:
            chosen_pcb = [p for p in chosen["pcbs"] if pcb in (p["uuid"], meta[p["uuid"]].get("title"))]
            if not chosen_pcb:
                raise SnapshotError(f"board '{pcb}' not found in design '{chosen['title']}'")
            chosen_pcb = chosen_pcb[0]
        elif len(chosen["pcbs"]) > 1:
            raise SnapshotError("the design has several boards — give --pcb: "
                                + ", ".join(f'"{meta[p["uuid"]].get("title")}"' for p in chosen["pcbs"]))
        else:
            chosen_pcb = chosen["pcbs"][0] if chosen["pcbs"] else None
        self.design = {"title": chosen["title"], "uuid": chosen["uuid"], "pages": len(chosen["pages"]),
                       "pcb": meta[chosen_pcb["uuid"]].get("title") if chosen_pcb else None}

        # Schematic: designator → attributes (sections of one package — one designator).
        self.sch = {}
        for d in chosen["pages"]:
            alive = latest(d, "COMPONENT")
            per = {}
            for (parent, key), value in attrs(d).items():
                if parent in alive:
                    per.setdefault(parent, {})[key] = value
            for cid, own in per.items():
                des = own.get("Designator")
                if not des:
                    continue
                dev = self.devices.get(own.get("Device")) or {}
                a = {**dev, **{k: v for k, v in own.items() if v is not None}}
                entry = self.sch.setdefault(des, dict(a, _page=meta[d["uuid"]].get("title"), _sections=0))
                entry["_sections"] += 1

        self.board = None
        self.pcb = {}
        self.coverage = {"pcb_components": 0, "pads": 0, "pads_with_net": 0, "pad_net_conflicts": 0}
        if chosen_pcb:
            b = chosen_pcb
            self.board = b["uuid"]
            battrs = attrs(b)
            nets, conflicts = pad_nets(b)
            self.coverage["pad_net_conflicts"] = len(conflicts)
            for (comp, pin), vals in conflicts.items():
                self.issues.append(f"PAD_NET: pin {comp}/{pin} has several nets {sorted(map(str, vals))}")
            for cid, body in latest(b, "COMPONENT").items():
                des = battrs.get((cid, "Designator"))
                if not des:
                    continue
                try:
                    rec = json.loads(body)
                except ValueError:
                    self.issues.append(f"COMPONENT {cid}: body is not JSON")
                    continue
                if des in self.pcb:
                    self.issues.append(f"{des}: two board components share one designator")
                fp = battrs.get((cid, "Footprint"))
                if not fp:
                    self.issues.append(f"{des}: board component without Footprint")
                elif fp not in self.footprints:
                    self.issues.append(f"{des}: no FOOTPRINT document {fp}")
                elif not (self.footprints[fp].get("geo") or {}).get("pads"):
                    self.issues.append(f"{des}: footprint {self.footprints[fp].get('title')} has no recognized PAD")
                geo = (self.footprints.get(fp) or {}).get("geo") or {}
                pins = {p["num"]: nets.get((cid, p["num"])) for p in geo.get("pads", [])}
                conf = {p for (c, p) in conflicts if c == cid}
                self.pcb[des] = {"cid": cid, "footprint": fp, "layer": rec.get("layerId"),
                                 "angle": rec.get("angle", 0), "pin_nets": pins, "conflict_pins": conf}
                self.coverage["pcb_components"] += 1
                self.coverage["pads"] += len(pins)
                self.coverage["pads_with_net"] += sum(1 for v in pins.values() if v)

    def footprint_of(self, des):
        if des in self.pcb:
            return self.pcb[des]["footprint"]
        return (self.sch.get(des) or {}).get("Footprint")

    def on_board(self, des):
        """Should the part be on the board: attribute "Convert to PCB" (default yes)."""
        v = str((self.sch.get(des) or {}).get("Convert to PCB", "yes")).strip().lower()
        return v not in ("no", "false", "0", "n")

    def designators(self):
        return sorted(set(self.sch) | set(self.pcb), key=natural_key)


def layer_name(layer_id):
    return {"1": "top", "2": "bottom"}.get(str(layer_id), "unknown")


def natural_key(s):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s or "")]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()
