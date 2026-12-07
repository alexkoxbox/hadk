"""HADK rule resolver — the only module that reads settings (docs/architecture.md §2–§3).

locate(path)        → project root (nearest folder upwards with .hadk/process.json) or None
effective(project)  → effective rules of a project: core → workspace → project (group, then rule within a layer)
apply(results, eff) → validator results with modes applied (off / relax / hint / na)

Python 3.9+, standard library only. Settings errors raise ConfigError (the project is "broken").
"""

import hashlib
import json
import os
import re

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA = 1  # version of the effective() result
PROCESS_SCHEMA, PROCESS_SCHEMAS = 2, (1, 2, 3)  # written / read; 2 = + scope, locales; 3 = + explanations
WORKSHOP_SCHEMA, WORKSHOP_SCHEMAS = 2, (1, 2, 3)  # 2 = + locales; 3 = + explanations
EXPLANATIONS_SCHEMA = 3  # written only when explanations is set, so an older core says "update the core"
SCOPES = ("pcb", "enclosure", "mechanical", "mcu", "fpga", "algorithm", "connectivity")
MODES = ("on", "relax", "off")
BAD = ("FAIL", "MISSING")
VERSION_RE = re.compile(r"^\d+\.\d+(\.\d+)?$")
LOCALE_RE = re.compile(r"^[a-z]{2,3}(-[A-Za-z0-9]{2,8})*$")
LOCALE_KEYS = {"document_locale", "interaction_locale"}
# how the agent explains things to the owner; fixed texts only — never free text in the session context
EXPLANATIONS = {
    "detailed": "each decision: what it is, why, what happens without it, the options",
    "brief": "concise technical points; every term understandable, reasons and risks kept",
}
EXPLANATIONS_DEFAULT = "detailed"
PROJECT_KEYS = {"schema", "adopted", "layer", "workshop", "rules", "scope", "explanations"} | LOCALE_KEYS
WORKSHOP_KEYS = {"schema", "rules", "projects", "explanations"} | LOCALE_KEYS
RULE_KEYS = {"mode", "params", "reason", "ref"}
LAYER_SOURCES = ("workspace", "project")  # sources of settings written by people


class ConfigError(Exception):
    pass


def core_version():
    return open(os.path.join(KIT, "VERSION"), encoding="utf-8").read().strip()


def vtuple(v):
    return tuple(int(x) for x in v.split("."))[:3] + (0,) * (3 - len(v.split(".")))


def load_json(path):
    return json.load(open(path, encoding="utf-8"))


def registry():
    reg = load_json(os.path.join(KIT, "rules", "registry.json"))
    return {r["id"]: r for r in reg["rules"]}


def compat():
    return load_json(os.path.join(KIT, "rules", "compat.json"))


def document_locales():
    """Locales with a document pack (plus the canonical en)."""
    d = os.path.join(KIT, "locales")
    return {"en"} | {x for x in os.listdir(d) if os.path.isfile(os.path.join(d, x, "pack.json"))}


def _canon(path):
    path = os.path.realpath(os.path.abspath(path))
    while not os.path.exists(path):
        parent = os.path.dirname(path)
        if parent == path:
            break
        path = parent
    return path if os.path.isdir(path) else os.path.dirname(path)


def locate(path):
    """Root of the HADK project for a file/folder: nearest folder upwards with .hadk/process.json."""
    d = _canon(path)
    while True:
        if os.path.isfile(os.path.join(d, ".hadk", "process.json")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def find_workshop(path):
    """Nearest folder upwards with .hadk/workshop.json (for /hw:init)."""
    d = _canon(path)
    while True:
        if os.path.isfile(os.path.join(d, ".hadk", "workshop.json")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def _check_rules(entries, where, reg, cmp, diags):
    """Check and canonicalise the rules entries of a layer: old IDs → new ones via compat."""
    out = {}
    if not isinstance(entries, dict):
        raise ConfigError(f"{where}: rules must be an object")
    for rid, e in entries.items():
        cid = rid
        c = cmp.get("ids", {}).get(rid)
        if c and c["status"] == "renamed":
            cid = c["replacement"]
            diags.append(f"{where}: {rid} renamed to {cid} (since {c['since']}) — replace it (/hw:update)")
        elif c and c["status"] == "removed":
            diags.append(f"{where}: {rid} removed from the core in {c['since']} ({c['reason']}) — the entry can go")
            continue
        if cid not in reg:
            raise ConfigError(f"{where}: unknown rule {rid}")
        if cid in out:
            raise ConfigError(f"{where}: {rid} set twice (old and new name)")
        if not isinstance(e, dict) or set(e) - RULE_KEYS:
            raise ConfigError(f"{where}: {rid}: allowed fields {sorted(RULE_KEYS)}")
        mode = e.get("mode")
        r = reg[cid]
        if r["kind"] == "group":
            members = [x for x in reg.values() if x["id"].startswith(cid + ".")]
            bad = [x["id"] for x in members if mode not in x["modes"]]
            if mode not in MODES or bad:
                raise ConfigError(f"{where}: {rid}: mode '{mode}' not supported by {bad or 'the rules'} — set it per rule")
        elif mode not in r["modes"]:
            raise ConfigError(f"{where}: {rid}: mode '{mode}' not one of {r['modes']}")
        reason = e.get("reason")
        if not isinstance(reason, str) or len(reason.strip()) < 3:
            raise ConfigError(f"{where}: {rid}: a reason is required")
        params = e.get("params") or {}
        if not isinstance(params, dict):
            raise ConfigError(f"{where}: {rid}: params must be an object")
        spec = r.get("params", {})
        for k, v in params.items():
            if k not in spec:
                raise ConfigError(f"{where}: {rid}: parameter {k} not one of {sorted(spec)}")
            if not isinstance(v, {"str": str, "int": int}[spec[k]]):
                raise ConfigError(f"{where}: {rid}: parameter {k} must be {spec[k]}")
        if "ref" in e and not isinstance(e["ref"], str):
            raise ConfigError(f"{where}: {rid}: ref must be a string")
        out[cid] = dict(e, params=params)
    return out


def _read(path, keys, where, schemas):
    try:
        cfg = load_json(path)
    except (OSError, ValueError) as ex:
        raise ConfigError(f"{where}: unreadable: {ex}")
    return _check_shape(cfg, keys, where, schemas)


def save_json(path, data):
    """Atomic write: temp file in the same folder → permissions of the old file → fsync → os.replace."""
    import tempfile
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, os.stat(path).st_mode & 0o777 if os.path.exists(path) else 0o644)
        os.replace(tmp, path)
        tmp = None
    finally:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)


def validate_project(project, pcfg=None, wcfg=None):
    """Check project settings (with in-memory candidates instead of files) — ConfigError on error."""
    return effective(project, pcfg=pcfg, wcfg=wcfg)


def _sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:12]


def _check_shape(cfg, keys, where, schemas):
    if not isinstance(cfg, dict) or cfg.get("schema") not in schemas:
        raise ConfigError(f"{where}: an object with schema in {list(schemas)} expected (newer — update the core)")
    extra = set(cfg) - keys
    if extra:
        raise ConfigError(f"{where}: unexpected fields {sorted(extra)}")
    if cfg["schema"] < 2 and (set(cfg) & (LOCALE_KEYS | {"scope"})):
        raise ConfigError(f"{where}: scope and locales need schema 2")
    if "explanations" in cfg:
        if cfg["schema"] < EXPLANATIONS_SCHEMA:
            raise ConfigError(f"{where}: explanations needs schema {EXPLANATIONS_SCHEMA}")
        if cfg["explanations"] not in EXPLANATIONS:
            raise ConfigError(f"{where}: explanations — one of {list(EXPLANATIONS)}")
    if "scope" in cfg:
        sc = cfg["scope"]
        if not isinstance(sc, list) or not sc or len(set(sc)) != len(sc) or set(sc) - set(SCOPES):
            raise ConfigError(f"{where}: scope — a non-empty list without repeats from {list(SCOPES)}")
    for k in LOCALE_KEYS & set(cfg):
        if not isinstance(cfg[k], str) or not LOCALE_RE.match(cfg[k]):
            raise ConfigError(f"{where}: {k} — a BCP-47 tag such as en, ru, de-AT")
    if "document_locale" in cfg and cfg["document_locale"].split("-")[0] not in document_locales():
        raise ConfigError(f"{where}: document_locale {cfg['document_locale']}: no language pack "
                          f"(available: {', '.join(sorted(document_locales()))})")
    return cfg


def check_project_shape(cfg):
    return _check_shape(cfg, PROJECT_KEYS, ".hadk/process.json", PROCESS_SCHEMAS)


def check_workshop_shape(cfg):
    return _check_shape(cfg, WORKSHOP_KEYS, "workshop.json", WORKSHOP_SCHEMAS)


def _locales(pcfg, wcfg, adopted):
    """(document_locale, interaction_locale, source): project → workspace → default by adopted
    (adopted < 3.0 → ru, the language of 2.x documents; otherwise en)."""
    out = {}
    for k in ("document_locale", "interaction_locale"):
        if k in pcfg:
            out[k] = (pcfg[k], "project")
        elif k in wcfg:
            out[k] = (wcfg[k], "workspace")
        else:
            out[k] = ("ru" if vtuple(adopted) < (3, 0, 0) else "en", "default")
    return out


def effective(project, pcfg=None, wcfg=None):
    """Effective rules of a project. Per rule: settings layers → applicability by scope (na) → project layer (na)
    → deprecated (na when adopted ≥ deprecated_since) → newer than adopted (hint). project=None → core defaults
    (a folder without .hadk/process.json). pcfg/wcfg — in-memory settings candidates (checked before writing)."""
    reg, cmp, core = registry(), compat(), core_version()
    diags, hashes = [], {}
    wroot, cand_w = None, wcfg
    adopted, layer = core, 1
    if not project:
        pcfg, wcfg = {"rules": {}}, {"rules": {}}
    if project:
        ppath = os.path.join(project, ".hadk", "process.json")
        if pcfg is None:
            pcfg = _read(ppath, PROJECT_KEYS, ".hadk/process.json", PROCESS_SCHEMAS)
            hashes["project"] = _sha(ppath)
        else:
            check_project_shape(pcfg)
        adopted = pcfg.get("adopted")
        if not isinstance(adopted, str) or not VERSION_RE.match(adopted):
            raise ConfigError(".hadk/process.json: adopted — a version such as 3.0")
        if vtuple(adopted) > vtuple(core):
            raise ConfigError(f".hadk/process.json: adopted {adopted} is newer than the core {core} (a downgrade?)")
        layer = pcfg.get("layer", 1)
        if layer not in (1, 2):
            raise ConfigError(".hadk/process.json: layer — 1 or 2")
        wcfg = {"rules": {}}
        if "workshop" in pcfg:
            wroot = os.path.normpath(os.path.join(project, pcfg["workshop"]))
            wpath = os.path.join(wroot, ".hadk", "workshop.json")
            if cand_w is not None:
                wcfg = check_workshop_shape(cand_w)
            elif not os.path.isfile(wpath):
                raise ConfigError(f"workshop {pcfg['workshop']}: no .hadk/workshop.json")
            else:
                wcfg = _read(wpath, WORKSHOP_KEYS, "workshop.json", WORKSHOP_SCHEMAS)
                hashes["workshop"] = _sha(wpath)
    layers = [("workspace", _check_rules(wcfg.get("rules", {}), "workshop.json", reg, cmp, diags)),
              ("project", _check_rules(pcfg.get("rules", {}), "process.json", reg, cmp, diags))]
    scope = pcfg.get("scope")  # no field — everything applies
    rules = {}
    for rid, r in reg.items():
        if r["kind"] == "group":
            continue
        cur = {"mode": r["default"], "params": {}, "source": "core", "reason": "", "ref": ""}
        group, exact = rid.split(".")[0], False
        for lname, entries in layers:
            for key in (group, rid):  # the layer beats detail; within a layer — group, then rule
                e = entries.get(key)
                if e:
                    cur = {"mode": e["mode"], "params": dict(e["params"]), "source": lname,
                           "reason": e["reason"], "ref": e.get("ref", "")}
                    exact = key == rid
        applies = (r.get("applies_to") or {}).get("any")
        if applies and scope is not None and not set(applies) & set(scope):
            if cur["source"] in LAYER_SOURCES and exact:
                diags.append(f"{rid}: set in settings ({cur['source']}) but not applicable by scope")
            cur = {"mode": "na", "params": {}, "source": "scope",
                   "reason": f"N/A: scope has no {'/'.join(applies)}", "ref": ""}
        elif r.get("layer", 1) > layer:
            cur = {"mode": "na", "params": {}, "source": f"layer {layer}", "reason": "N/A: layer 2 rule", "ref": ""}
        elif r.get("deprecated_since") and vtuple(adopted) >= vtuple(r["deprecated_since"]):
            if exact:
                diags.append(f"{rid}: set in settings but deprecated since {r['deprecated_since']} — "
                             f"replaced by {r['replaced_by']}")
            cur = {"mode": "na", "params": {}, "source": "core",
                   "reason": f"N/A: deprecated since {r['deprecated_since']}, replaced by {r['replaced_by']}", "ref": ""}
        elif not exact and vtuple(r["since"]) > vtuple(adopted) and cur["mode"] == "on":
            # a rule newer than adopted: a group setting does not accept future rules
            cur = dict(cur, mode="hint", source="core", reason=f"new in {r['since']}; project adopted {adopted}")
        cur.update(title=r["title"], critical=r["critical"], kind=r["kind"], relax=r.get("relax", ""),
                   default=r["default"])
        rules[rid] = cur
    critical = [rid for rid, e in rules.items()
                if e["critical"] and e["mode"] in ("relax", "off") and e["source"] in LAYER_SOURCES]
    critical_hints = [rid for rid, e in rules.items() if e["critical"] and e["mode"] == "hint"]
    loc = _locales(pcfg, wcfg, adopted)
    expl = next(((c["explanations"], src) for c, src in ((pcfg, "project"), (wcfg, "workspace"))
                 if "explanations" in c), (EXPLANATIONS_DEFAULT, "default"))
    return {"schema": SCHEMA, "core_version": core, "adopted": adopted, "layer": layer, "scope": scope,
            "document_locale": loc["document_locale"][0], "interaction_locale": loc["interaction_locale"][0],
            "locale_sources": {k: v[1] for k, v in loc.items()},
            "explanations": expl[0], "explanations_source": expl[1],
            "project": project, "workshop": wroot, "hashes": hashes, "rules": rules,
            "critical_relaxations": critical, "critical_hints": critical_hints, "diagnostics": diags}


def apply(results, eff):
    """(rule, subject, status, message_id, params) → (rule, subject, status', message_id, params, note):
    off → OFF; na (scope / layer / deprecated) → N/A with the resolver's reason; relax/hint → WARN instead of
    FAIL/MISSING (note = mode). A result outside the contract — results.ContractError."""
    import results as RS
    out = []
    for item in results:
        rule, subject, st, msg, params = RS.check(item)
        if rule not in eff["rules"]:
            raise RS.ContractError(f"result with an unknown rule {rule} ({subject})")
        mode, note = eff["rules"][rule]["mode"], None
        if mode == "off":
            st = "OFF"
        elif mode == "na":
            st, msg, params = "N/A", "rule.na", {"reason": eff["rules"][rule]["reason"]}
        elif mode in ("relax", "hint") and st in BAD:
            st, note = "WARN", mode
        out.append((rule, subject, st, msg, params, note))
    return out


def summary(eff):
    """Header lines of a validator: version, tailoring, CRITICAL ones — loudly."""
    lines = []
    if not eff["project"]:
        lines.append(f"rules: core {eff['core_version']} · no .hadk/process.json — core defaults")
    else:
        changed = [r for r, e in eff["rules"].items() if e["source"] in LAYER_SOURCES]
        hints = [r for r, e in eff["rules"].items() if e["mode"] == "hint"]
        lines.append(f"rules: core {eff['core_version']} · adopted {eff['adopted']} · layer {eff['layer']} · "
                     f"scope {','.join(eff['scope']) if eff['scope'] else 'all'} · "
                     f"docs {eff['document_locale']} · tailored {len(changed)} · new-as-hints {len(hints)}")
    for rid in eff.get("critical_hints", []):
        lines.append(f"!! NEW CRITICAL RULE {rid} works as a hint until adopted is raised (/hw:update)")
    for rid in eff["critical_relaxations"]:
        e = eff["rules"][rid]
        lines.append(f"!! CRITICAL TAILORING {rid} = {e['mode']} ({e['source']}): {e['reason']}")
    for d in eff["diagnostics"]:
        lines.append(f"!  {d}")
    return lines
