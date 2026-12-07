#!/usr/bin/env python3
"""HADK CLI: connecting projects and the workspace, rule settings, languages, update diagnostics.

  hadk.py locate [path]                         root of the HADK project (exit 1 — not a project)
  hadk.py show   [path] [--md] [--all]          effective rules of the project
  hadk.py json   [path]                         the same, machine-readable (schema 1)
  hadk.py set    <rule> <on|relax|off> --reason "…" [--param k=v] [--ref PF-NNN] [--path P] [--workshop]
  hadk.py unset  <rule> [--path P] [--workshop]
  hadk.py layer  <1|2> --reason "…" [--path P]  project layer (2 — production release)
  hadk.py scope  <pcb,mcu,…|all> --reason "…" [--path P]   product composition: which rules apply
  hadk.py adopt  --reason "…" [--path P]        accept the rules of the current core version (adopted)
  hadk.py init   [path] [--scope …] [--documents <lang>] [--interaction <lang>] [--explanations detailed|brief]
                                                connect a project (.hadk/process.json, journal, crosswalk,
                                                activation block in CLAUDE.md/AGENTS.md)
  hadk.py init-workshop [path]                  workspace layer (.hadk/workshop.json, journal)
  hadk.py locale [--documents <lang>] [--interaction <lang>] --reason "…" [--path P] [--workshop]
                                                languages of the project; changing the document language
                                                requires all tables anchored (hadk.py anchors --write)
  hadk.py explanations <detailed|brief|inherit> [--path P] [--workshop]
                                                how the agent explains to the owner (not set — detailed;
                                                inherit — drop the setting, take the workspace default)
  hadk.py anchors [path] [--write]              preview / add language-independent anchors to project documents
  hadk.py template <name> [--path P]            a template in the project's document language
  hadk.py gates  [path] [--json]                gates and targets that apply to the project (for /hw:gate menus)
  hadk.py doctor [path]                         diagnostics: versions, old IDs, hints, anchors, 1.x traces, news
  hadk.py status [path]                         one status line (for SessionStart)

Settings files are written only by this script: temp file + atomic replace. Python 3.9+.
"""

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules as R  # noqa: E402

BLOCK_START, BLOCK_END = "<!-- hadk:start -->", "<!-- hadk:end -->"
BLOCK = f"""{BLOCK_START}
## HADK process
This project follows HADK (settings — `.hadk/`; the core — Claude Code plugin `hw` or a clone of the kit). When
**editing** engineering artifacts (`docs/`, EDA snapshot, firmware) the map's invariants and the project's rules apply.
Before irreversible steps (platform commitment, ordering PCB/panel/enclosure, fuses/OTP/keys, firmware release, first
power-on) — a gate: in Claude Code `/hw:gate`; in other agents `<kit>/tools/hadk.py gates` and
`<kit>/tools/check-docs.py <project> --gate …`. Product decisions (features, controls, indicators, panel,
character) are the owner's: the agent offers options with consequences and never decides them itself. Each owner
decision goes into the decision index (`decisions.md`, a D-ID) in the same turn it is made — status accepted, the ADR
later if needed; a ban on changing documents does not cover recording decisions; the agent assembles an ADR from the
owner's answers and does not ask to re-confirm them point by point. An ADR holds only what was decided: an
implementation the agent or a review proposed and nobody verified stays outside it, marked unverified. A remark of the
owner about the process or about how the agent works (explanations, behavior, a check), and a process or tool defect
the agent hits itself (a crash, a wrong check, a misleading template) — record it in `.hadk/feedback.md`
in the same turn (the owner's words verbatim), without asking first (entry format — `/hw:retro`).
Talk to the owner in the project's interaction language and explain at the depth set in `hadk.py status`
(`explanations`; not set — detailed); any answer must be understandable — terms and abbreviations in plain words.
{BLOCK_END}
"""


def die(msg, code=1):
    print(msg, file=sys.stderr)
    sys.exit(code)


def write_json(path, data):
    R.save_json(path, data)


def write_text(path, text):
    """Atomic text write keeping permissions (temp file in the same folder → os.replace)."""
    import tempfile
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, os.stat(path).st_mode & 0o777 if os.path.exists(path) else 0o644)
        os.replace(tmp, path)
        tmp = None
    finally:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)


def project_or_die(path):
    root = R.locate(path or os.getcwd())
    if not root:
        die(f"{os.path.abspath(path or '.')}: not a HADK project (no .hadk/process.json above) — connect: /hw:init")
    return root


def load_eff(root):
    try:
        return R.effective(root)
    except R.ConfigError as e:
        die(f"!! HADK: project settings are broken — {e}\n   gates and irreversible actions: NO-GO until fixed")


def cmd_locate(a):
    root = R.locate(a.path or os.getcwd())
    if not root:
        return 1
    print(root)
    return 0


def cmd_show(a):
    root = R.locate(a.path or os.getcwd())
    eff = load_eff(root)
    name = os.path.basename(root) if root else "—"
    if a.md:
        print(f"**Effective HADK rules** · project {name} · core {eff['core_version']} · adopted {eff['adopted']}"
              f" · layer {eff['layer']} · settings hashes: "
              + (", ".join(f"{k} {v}" for k, v in eff["hashes"].items()) or "—") + "\n")
        print(f"Scope: {', '.join(eff['scope']) if eff['scope'] else 'all (not set)'} · documents "
              f"{eff['document_locale']} · interaction {eff['interaction_locale']} · explanations "
              f"{eff['explanations']} ({eff['explanations_source']})\n")
        print("| Rule | Mode | Source | Reason |\n|---|---|---|---|")
        for rid, e in eff["rules"].items():
            if e["source"] in R.LAYER_SOURCES or e["mode"] == "hint":
                crit = " **CRITICAL**" if rid in eff["critical_relaxations"] else ""
                ref = f" ({e['ref']})" if e["ref"] else ""
                print(f"| `{rid}`{crit} | {e['mode']} | {e['source']} | {e['reason']}{ref} |")
        na = [rid for rid, e in eff["rules"].items() if e["source"] == "scope"]
        if na:
            print("\nNot applicable by scope (N/A): " + ", ".join(f"`{r}`" for r in na))
        off = [rid for rid, e in eff["rules"].items() if e["source"] == "core" and e["default"] == "off"
               and e["mode"] == "off"]
        print("\nOther rules — core defaults (`on`" + (f"; off by default: {', '.join(off)}" if off else "") + ").")
        for line in R.summary(eff)[1:]:
            print(f"\n{line}")
        return 0
    for line in R.summary(eff):
        print(line)
    for rid, e in eff["rules"].items():
        if a.all or e["source"] in R.LAYER_SOURCES + ("scope",) or e["mode"] == "hint":
            p = " ".join(f"{k}={v}" for k, v in e["params"].items())
            ref = f" ({e['ref']})" if e["ref"] else ""
            print(f"{rid:22s} {e['mode']:6s} {e['source']:10s} {p} {e['reason']}{ref}".rstrip())
    if not a.all:
        print("the rest — core defaults (on; off-by-default rules — off; layer 2 rules in a layer 1 project — na); "
              "all rules: --all")
    return 0


def cmd_json(a):
    root = R.locate(a.path or os.getcwd())
    print(json.dumps(load_eff(root), ensure_ascii=False, indent=1))
    return 0


def workshop_of(start):
    """Workspace to edit: for a project — strictly from its process.json; outside a project — the nearest above."""
    root = R.locate(start)
    if root:
        cfg = json.load(open(os.path.join(root, ".hadk", "process.json"), encoding="utf-8"))
        if "workshop" not in cfg:
            die(f"project {root} has no workspace layer (field workshop)")
        return os.path.normpath(os.path.join(root, cfg["workshop"]))
    ws = R.find_workshop(start)
    if not ws:
        die("no workspace layer above (hadk.py init-workshop)")
    return ws


def save_validated(path, cfg, projects, workshop_cfg=False):
    """Check the in-memory candidate for every affected project, then write atomically."""
    try:
        if workshop_cfg:
            R.check_workshop_shape(cfg)
            R._check_rules(cfg.get("rules", {}), "workshop.json", R.registry(), R.compat(), [])
            for proj in projects:
                if R.locate(proj) == os.path.realpath(proj):
                    R.effective(proj, wcfg=cfg)
        else:
            R.effective(projects[0], pcfg=cfg)
    except (R.ConfigError, KeyError, TypeError, ValueError) as e:
        die(f"cancelled, file unchanged: {e}")
    write_json(path, cfg)
    print(f"✓ {path}")


def edit_rules(a, change):
    start = os.path.realpath(a.path or os.getcwd())
    if a.workshop:
        ws = workshop_of(start)
        path = os.path.join(ws, ".hadk", "workshop.json")
        cfg = json.load(open(path, encoding="utf-8"))
        change(cfg.setdefault("rules", {}))
        save_validated(path, cfg, [os.path.join(ws, p) for p in cfg.get("projects", [])], workshop_cfg=True)
    else:
        root = project_or_die(a.path)
        path = os.path.join(root, ".hadk", "process.json")
        cfg = json.load(open(path, encoding="utf-8"))
        change(cfg.setdefault("rules", {}))
        save_validated(path, cfg, [root])
    return 0


def cmd_set(a):
    params = {}
    for kv in a.param or []:
        k, _, v = kv.partition("=")
        params[k] = int(v) if v.isdigit() else v

    def change(rules):
        e = {"mode": a.mode, "reason": a.reason}
        if params:
            e["params"] = params
        if a.ref:
            e["ref"] = a.ref
        rules[a.rule] = e
    return edit_rules(a, change)


def cmd_unset(a):
    return edit_rules(a, lambda rules: rules.pop(a.rule, None))


def project_cfg(a):
    root = project_or_die(a.path)
    path = os.path.join(root, ".hadk", "process.json")
    return root, path, json.load(open(path, encoding="utf-8"))


def cmd_layer(a):
    root, path, cfg = project_cfg(a)
    cfg["layer"] = int(a.layer)
    save_validated(path, cfg, [root])
    print(f"  layer {a.layer}: {a.reason}")
    return 0


def parse_scope(text):
    if text == "all":
        return None
    sc = [x.strip() for x in text.split(",") if x.strip()]
    bad = [x for x in sc if x not in R.SCOPES]
    if bad or not sc or len(set(sc)) != len(sc):
        die(f"scope: {', '.join(bad) or 'empty or repeated'} — allowed {', '.join(R.SCOPES)} without repeats, or all")
    return sc


def cmd_scope(a):
    root, path, cfg = project_cfg(a)
    sc = parse_scope(a.scope)
    if sc is None:
        cfg.pop("scope", None)
    else:
        cfg["scope"] = sc
        cfg["schema"] = max(cfg.get("schema", 1), 2)
    save_validated(path, cfg, [root])
    print(f"  scope: {', '.join(sc) if sc else 'all'} ({a.reason})")
    return 0


def cmd_adopt(a):
    root, path, cfg = project_cfg(a)
    before = load_eff(root)
    v = R.core_version().split(".")
    if "document_locale" not in cfg and R.vtuple(before["adopted"]) < (3, 0, 0) <= R.vtuple(R.core_version()):
        cfg["document_locale"] = before["document_locale"]  # keep the 2.x default (ru) explicit
        cfg["interaction_locale"] = cfg.get("interaction_locale", before["interaction_locale"])
        cfg["schema"] = max(cfg.get("schema", 1), 2)
    cfg["adopted"] = f"{v[0]}.{v[1]}"
    save_validated(path, cfg, [root])
    on = [r for r, e in before["rules"].items() if e["mode"] == "hint"]
    print(f"  adopted {before['adopted']} → {cfg['adopted']} ({a.reason}); now enabled: {', '.join(on) or '—'}")
    return 0


# ───────────────────────── languages and templates ─────────────────────────

def pack(locale):
    p = os.path.join(R.KIT, "locales", locale.split("-")[0], "pack.json")
    return json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else {}


def template_text(name, locale):
    """A template in a document language (en — templates/, others — locales/<lang>/templates/)."""
    lang = (locale or "en").split("-")[0]
    p = os.path.join(R.KIT, "locales", lang, "templates", name)
    if lang == "en" or not os.path.isfile(p):
        p = os.path.join(R.KIT, "templates", name)
    if not os.path.isfile(p):
        die(f"no template {name} (see templates/)")
    return open(p, encoding="utf-8").read()


def fill(text, locale, project=None, workspace=None):
    ph = pack(locale or "en").get("placeholders", {})
    for key, val in (("project", project), ("workspace", workspace)):
        if val:
            text = text.replace(f"<{key}>", val)  # the English placeholder works in every language
            if key in ph:
                text = text.replace(ph[key], val)
    return text


def journal_template(locale):
    text = template_text("process-feedback.md", locale)
    return text[:text.index("\n---\n") + 5]  # the example entry stays in the template only


GATE_MENU = [  # (gate, target, rule, scope that makes the target relevant — None: always, what it protects)
    ("A", "platform", "gate.a-platform", None, "before committing to MCU/DSP/FPGA/SoC, toolchain, licenses"),
    ("A", "schematic", "gate.a", {"pcb"}, "before schematic capture"),
    ("B", "pcb", "gate.b", {"pcb"}, "before ordering the PCB"),
    ("B", "panel", "gate.b", {"enclosure"}, "before ordering the front panel"),
    ("B", "case", "gate.b", {"enclosure", "mechanical"}, "before ordering the enclosure / mechanical parts"),
    ("B", "lock", "gate.b", {"mcu", "fpga"}, "before fuses / OTP / read-out protection / keys"),
    ("B", "fw", "gate.b", {"mcu", "fpga", "algorithm"}, "before releasing firmware beyond the bench"),
    ("C", None, "gate.c", None, "before the first power-on"),
    ("D", None, "gate.d", None, "prototype done"),
    ("E", "release", "gate.e", None, "before a repeat build / sale"),
]


def gate_options(eff):
    """Gates and targets that apply to the project: rule mode not off/na and the target relevant to the scope."""
    out = []
    for gate, target, rule, needs, what in GATE_MENU:
        e = eff["rules"][rule]
        if e["mode"] in ("off", "na"):
            continue
        if needs and eff["scope"] is not None and not needs & set(eff["scope"]):
            continue
        out.append({"gate": gate, "target": target, "id": gate + (f"/{target}" if target else ""),
                    "rule": rule, "mode": e["mode"], "advisory": e["mode"] == "hint", "protects": what,
                    "check_docs_args": ["--gate", gate] + (["--target", target] if target else [])
                    + (["--advisory"] if e["mode"] == "hint" else [])})
    return out


def cmd_gates(a):
    root = project_or_die(a.path)
    eff = load_eff(root)
    opts = gate_options(eff)
    if a.json:
        print(json.dumps(opts, ensure_ascii=False, indent=1))
        return 0
    for o in opts:
        print(f"{o['id']:12s} {o['mode']:5s} {o['protects']}" + (" (advisory: newer than adopted)" if o["advisory"] else ""))
    return 0


def cmd_template(a):
    root = R.locate(a.path or os.getcwd())
    eff = load_eff(root)
    print(template_text(a.name, eff["document_locale"]), end="")
    return 0


def check_locale_arg(tag, documents):
    if tag is None:
        return
    if not R.LOCALE_RE.match(tag):
        die(f"{tag}: a BCP-47 tag such as en, ru, de-AT expected")
    if documents and tag.split("-")[0] not in R.document_locales():
        die(f"{tag}: no document language pack (available: {', '.join(sorted(R.document_locales()))})")


def docs_anchor_report(root, v):
    """[(path, Counter)] for project documents — how tables/columns are recognized."""
    import docmodel as DM
    return [(p, DM.stats(open(p, encoding="utf-8").read(), v, kind)) for kind, p in DM.markdown_files(root, v)]


def anchoring_problems(root, locale):
    """[text] — documents of a project with unanchored tables/columns or anchor errors (blocks a language switch)."""
    import docmodel as DM
    from results import render
    v = DM.vocab(locale)
    out = []
    for kind, p in DM.markdown_files(root, v):
        text = open(p, encoding="utf-8").read()
        c = DM.stats(text, v, kind)
        n = sum(x for k, x in c.items() if not k.endswith("anchored"))
        if n:
            out.append(f"{os.path.relpath(p, root)}: {n} without anchors")
        out += [f"{os.path.relpath(p, root)}:{line}: {render(msg, params)}" for line, msg, params in DM.anchor_problems(text, v, kind)]
    return out


def cmd_locale_workshop(a):
    ws = workshop_of(os.path.realpath(a.path or os.getcwd()))
    path = os.path.join(ws, ".hadk", "workshop.json")
    cfg = json.load(open(path, encoding="utf-8"))
    check_locale_arg(a.documents, True)
    check_locale_arg(a.interaction, False)
    projects = [os.path.join(ws, p) for p in cfg.get("projects", [])]
    if a.documents:
        for proj in projects:  # projects that inherit the workspace default must be ready for the switch
            if R.locate(proj) != os.path.realpath(proj):
                continue
            eff = load_eff(proj)
            if eff["locale_sources"]["document_locale"] != "project" and eff["document_locale"] != a.documents:
                problems = anchoring_problems(proj, eff["document_locale"])
                if problems:
                    die(f"{os.path.relpath(proj, ws)} inherits the document language and is not ready:\n"
                        + "\n".join(f"  {x}" for x in problems))
        cfg["document_locale"] = a.documents
    if a.interaction:
        cfg["interaction_locale"] = a.interaction
    cfg["schema"] = max(cfg.get("schema", 1), 2)
    save_validated(path, cfg, projects, workshop_cfg=True)
    print(f"  workspace languages: documents {cfg.get('document_locale', '—')} · interaction "
          f"{cfg.get('interaction_locale', '—')} ({a.reason})")
    return 0


def cmd_explanations(a):
    if a.workshop:
        ws = workshop_of(os.path.realpath(a.path or os.getcwd()))
        path = os.path.join(ws, ".hadk", "workshop.json")
        cfg = json.load(open(path, encoding="utf-8"))
        targets = [os.path.join(ws, p) for p in cfg.get("projects", [])]
    else:
        root, path, cfg = project_cfg(a)
        targets = [root]
    if a.style == "inherit":
        cfg.pop("explanations", None)
    else:
        cfg["explanations"] = a.style
        cfg["schema"] = max(cfg.get("schema", 1), R.EXPLANATIONS_SCHEMA)
    save_validated(path, cfg, targets, workshop_cfg=a.workshop)
    if a.workshop:
        print(f"  workspace explanations {cfg.get('explanations', '— (projects: ' + R.EXPLANATIONS_DEFAULT + ')')}")
    else:
        eff = load_eff(targets[0])
        print(f"  explanations {eff['explanations']} ({eff['explanations_source']}) — "
              f"{R.EXPLANATIONS[eff['explanations']]}")
    return 0


def cmd_locale(a):
    if a.workshop:
        return cmd_locale_workshop(a)
    root, path, cfg = project_cfg(a)
    eff = load_eff(root)
    check_locale_arg(a.documents, True)
    check_locale_arg(a.interaction, False)
    if not a.documents and not a.interaction:
        die("give --documents and/or --interaction")
    if a.documents and a.documents != eff["document_locale"]:
        problems = anchoring_problems(root, eff["document_locale"])
        if problems:
            die("changing the document language needs every recognized table and column anchored and no anchor "
                "errors — hadk.py anchors --write, then fix:\n" + "\n".join(f"  {x}" for x in problems))
        cfg["document_locale"] = a.documents
    if a.interaction:
        cfg["interaction_locale"] = a.interaction
    cfg["schema"] = max(cfg.get("schema", 1), 2)
    save_validated(path, cfg, [root])
    print(f"  documents {cfg.get('document_locale', eff['document_locale'])} · interaction "
          f"{cfg.get('interaction_locale', eff['interaction_locale'])} ({a.reason})")
    if a.documents and a.documents != eff["document_locale"]:
        print("  existing documents keep their text — translate the prose; anchors keep tables machine-readable; "
              "accepted ADRs stay as they are (their status words are still recognized)")
    return 0


def cmd_anchors(a):
    import docmodel as DM
    root = project_or_die(a.path)
    eff = load_eff(root)
    v = DM.vocab(eff["document_locale"])
    total = 0
    for kind, p in DM.markdown_files(root, v):
        text = open(p, encoding="utf-8").read()
        new, n = DM.anchorize(text, v, kind)
        if not n:
            continue
        total += n
        print(f"{'✓' if a.write else '~'} {os.path.relpath(p, root)}: {n} anchor line(s)")
        if a.write:
            write_text(p, new)
    if not total:
        print("all recognized tables and columns are anchored")
    elif not a.write:
        print("preview only — write with --write (accepted ADRs are never touched)")
    return 0


# ───────────────────────── init ─────────────────────────

def claude_md_needed(root):
    """Does the project need CLAUDE.md: it exists, or CLAUDE.md exists above (then AGENTS.md is not read)."""
    if os.path.isfile(os.path.join(root, "CLAUDE.md")):
        return True
    d = os.path.dirname(root)
    while True:
        if any(os.path.isfile(os.path.join(d, n)) for n in ("CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md")):
            return True
        if os.path.dirname(d) == d:
            return False
        d = os.path.dirname(d)


def with_block(text):
    """Text with the activation block (insert or replace); unpaired markers — ValueError."""
    a, b = text.count(BLOCK_START), text.count(BLOCK_END)
    if (a, b) not in ((0, 0), (1, 1)) or (a and text.index(BLOCK_START) > text.index(BLOCK_END)):
        raise ValueError("hadk:start/end markers are unpaired — fix by hand")
    if a:
        i, j = text.index(BLOCK_START), text.index(BLOCK_END) + len(BLOCK_END)
        return text[:i] + BLOCK.rstrip("\n") + text[j:]
    return (text.rstrip("\n") + "\n\n" if text.strip() else "") + BLOCK


def read_or_empty(path):
    return open(path, encoding="utf-8").read() if os.path.exists(path) else ""


def instruction_plan(root):
    """[(path, new text)]: the block goes to AGENTS.md (canonical for all agents); CLAUDE.md imports it with
    @AGENTS.md when needed; if CLAUDE.md exists without the import, the block is duplicated there."""
    agents = os.path.join(root, "AGENTS.md")
    plan = [(agents, with_block(read_or_empty(agents)))]
    if claude_md_needed(root):
        claude = os.path.join(root, "CLAUDE.md")
        text = read_or_empty(claude)
        if not text.strip():
            plan.append((claude, "@AGENTS.md\n"))
        elif "@AGENTS.md" not in text:
            plan.append((claude, with_block(text)))
    return plan


def stale_instructions(root):
    """Project instruction files whose activation block differs from the current core's (missing, outdated or broken
    markers) — relative paths; `hadk.py init` again refreshes only the block."""
    try:
        return [os.path.relpath(p, root) for p, text in instruction_plan(root) if read_or_empty(p) != text]
    except ValueError:
        return ["AGENTS.md/CLAUDE.md (unpaired hadk:start/end markers — fix by hand)"]


def cmd_init(a):
    root = os.path.realpath(a.path or os.getcwd())
    hadk = os.path.join(root, ".hadk")
    scope = parse_scope(a.scope) if a.scope else None
    check_locale_arg(a.documents, True)
    check_locale_arg(a.interaction, False)
    # ── checks first: nothing is written until everything is checked
    if os.path.islink(hadk):
        die(f"{root}/.hadk — a HADK 1.x link: migrate first (docs/architecture.md, section arch-migration)")
    if os.path.isfile(os.path.join(hadk, "workshop.json")):
        die(f"{root}: this is a workspace (workshop.json) — a project is connected in its own folder: /hw:init <path>")
    outer = R.locate(os.path.dirname(root))
    if outer:
        die(f"{root}: inside project {outer} — a project inside a project is not supported")
    if any(R.locate(os.path.join(dp, d)) == os.path.join(dp, d) for dp, ds, _ in os.walk(root)
           for d in ds if not d.startswith(".")):
        die(f"{root}: HADK projects inside — this is a workspace (hadk.py init-workshop), not a project")
    cfg_path = os.path.join(hadk, "process.json")
    existing = os.path.isfile(cfg_path)
    if existing:
        load_eff(root)  # broken settings — refuse, no partial changes
    ws = R.find_workshop(os.path.dirname(root))
    try:
        plan = instruction_plan(root)
    except ValueError as e:
        die(f"{root}: {e}")
    cfg = None
    if not existing:  # the settings candidate is checked before any write
        v = R.core_version().split(".")
        cfg = {"schema": R.PROCESS_SCHEMA, "adopted": f"{v[0]}.{v[1]}", "layer": 1}
        if scope:
            cfg["scope"] = scope
        if a.documents:
            cfg["document_locale"] = a.documents
        if a.interaction:
            cfg["interaction_locale"] = a.interaction
        if a.explanations:
            cfg["explanations"] = a.explanations
            cfg["schema"] = R.EXPLANATIONS_SCHEMA
        if ws:
            cfg["workshop"] = os.path.relpath(ws, root)
        cfg["rules"] = {}
        try:
            R.effective(root, pcfg=cfg)
        except R.ConfigError as e:
            die(f"cancelled, nothing written: {e}")
    elif scope or a.documents or a.interaction or a.explanations:
        print("! the project is already connected: --scope/--documents/--interaction/--explanations not applied — "
              "hadk.py scope / hadk.py locale / hadk.py explanations")
    doc_locale = (R.effective(root, pcfg=cfg) if cfg else load_eff(root))["document_locale"]
    wplan = None
    if ws:
        wpath = os.path.join(ws, ".hadk", "workshop.json")
        w = json.load(open(wpath, encoding="utf-8"))
        rel = os.path.relpath(root, ws)
        if rel not in w.setdefault("projects", []):
            w["projects"] = sorted(w["projects"] + [rel])
            wplan = (wpath, w)
    # ── writes: helpers, instructions, workspace; process.json (the marker) — last
    for name, text in (("feedback.md", journal_template(doc_locale)), ("crosswalk.md", template_text("crosswalk.md", doc_locale))):
        p = os.path.join(hadk, name)
        if not os.path.exists(p):
            write_text(p, fill(text, doc_locale, os.path.basename(root), os.path.basename(root)))
            print(f"✓ {p}")
    for path, text in plan:
        if read_or_empty(path) != text:
            write_text(path, text)
            print(f"✓ activation block → {path}")
    if wplan:
        write_json(*wplan)
        print(f"✓ {os.path.relpath(root, ws)} → workspace project list")
    if existing:
        print(f"✓ already connected: {cfg_path}")
    else:
        write_json(cfg_path, cfg)
        print(f"✓ {cfg_path} (adopted {cfg['adopted']}, layer 1, documents {doc_locale}"
              + (f", workspace {cfg['workshop']})" if ws else ")"))
    eff = load_eff(root)
    print(f"  explanations {eff['explanations']} ({eff['explanations_source']})")
    for t in legacy_traces(root):
        print(f"! 1.x trace: {t}")
    return 0


def cmd_init_workshop(a):
    root = os.path.realpath(a.path or os.getcwd())
    if R.locate(root):
        die(f"{root}: inside project {R.locate(root)} — a workspace cannot be inside a project")
    if os.path.islink(os.path.join(root, ".hadk")):
        die(f"{root}/.hadk — a HADK 1.x link: remove it first (docs/architecture.md, section arch-migration)")
    p = os.path.join(root, ".hadk", "workshop.json")
    if os.path.isfile(p):
        print(f"✓ already there: {p}")
    else:
        write_json(p, {"schema": R.WORKSHOP_SCHEMA, "rules": {}, "projects": []})
        print(f"✓ {p}")
    fb = os.path.join(root, ".hadk", "feedback.md")
    if not os.path.exists(fb):
        loc = json.load(open(p, encoding="utf-8")).get("document_locale", "en")
        write_text(fb, fill(journal_template(loc), loc, workspace=os.path.basename(root)))
        print(f"✓ {fb}")
    return 0


def legacy_traces(root):
    out = []
    if os.path.islink(os.path.join(root, ".hadk")):
        out.append(".hadk is a link (1.x); replace it with a folder")
    for p in (".claude/skills/hw-gate", ".claude/skills/hw-retro", ".claude/agents/hw-reviewer.md"):
        if os.path.islink(os.path.join(root, p)):
            out.append(f"{p} — a 1.x link; delete it (skills now come from the plugin)")
    s = os.path.join(root, ".claude", "settings.json")
    if os.path.isfile(s) and ".hadk/tools/hooks/adr-guard.py" in open(s, encoding="utf-8").read():
        out.append(".claude/settings.json — the 1.x ADR hook; remove it FIRST (after .hadk is replaced it blocks every edit)")
    for p in ("docs/process-crosswalk.md", "docs/process-feedback.md"):
        if os.path.isfile(os.path.join(root, p)):
            out.append(f"{p} — a 1.x path; move it to .hadk/")
    return out


def changelog_since(adopted):
    text = open(os.path.join(R.KIT, "CHANGELOG.md"), encoding="utf-8").read()
    out, keep = [], False
    for line in text.splitlines():
        m = re.match(r"^## (\d+\.\d+(?:\.\d+)?)\b", line)
        if m:
            keep = R.vtuple(m.group(1)) > R.vtuple(adopted)
        elif line.startswith("## "):
            keep = False
        if keep:
            out.append(line)
    return out


def cmd_doctor(a):
    import docmodel as DM
    start = os.path.realpath(a.path or os.getcwd())
    root = R.locate(start)
    ws = R.find_workshop(start)
    projects = [root] if root else []
    if not root and ws:
        w = json.load(open(os.path.join(ws, ".hadk", "workshop.json"), encoding="utf-8"))
        projects = [os.path.join(ws, p) for p in w.get("projects", [])]
    print(f"# HADK doctor · core {R.core_version()}")
    for t in legacy_traces(ws or start):
        print(f"! {os.path.basename(ws or start)}: 1.x trace: {t}")
    if not projects:
        print("no HADK projects found (connect: /hw:init)")
    for p in projects:
        print(f"\n## {os.path.relpath(p, ws) if ws else os.path.basename(p)}")
        if not R.locate(p):
            print("  !! in the workspace list, but no .hadk/process.json")
            continue
        for t in legacy_traces(p):
            print(f"  ! 1.x trace: {t}")
        try:
            eff = R.effective(p)
        except R.ConfigError as e:
            print(f"  !! settings are broken: {e}")
            continue
        for line in R.summary(eff):
            print("  " + line)
        stale = stale_instructions(p)
        if stale:
            print(f"  ! activation block outdated: {', '.join(stale)} — hadk.py init {p} refreshes only the block "
                  f"(settings untouched)")
        if eff["scope"] is None:
            print("  ! scope not set — every rule applies, firmware ones included (hadk.py scope <list>)")
        hints = [r for r, e in eff["rules"].items() if e["mode"] == "hint"]
        if hints:
            print("  new rules (hints until adopted is raised): " + ", ".join(hints))
        v = DM.vocab(eff["document_locale"])
        from collections import Counter
        total = Counter()
        for _, c in docs_anchor_report(p, v):
            total.update(c)
        if total:
            hows = ("anchored", "canonical", "locale-alias", "legacy-fallback")
            print(f"  documents ({eff['document_locale']}): " + " · ".join(
                f"{h} {sum(n for k, n in total.items() if k.endswith(':' + h))}" for h in hows)
                + ("" if not any(k.endswith("legacy-fallback") for k in total) else
                   " — legacy recognition works; anchors: hadk.py anchors --write"))
        news = [line for line in changelog_since(eff["adopted"]) if line.startswith("## ")]
        if news:
            print(f"  new since {eff['adopted']} (details — CHANGELOG.md of the core): "
                  + "; ".join(line[3:] for line in news))
    return 0


def cmd_status(a):
    import subprocess
    hook = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hooks", "session-start.py")
    out = subprocess.run([sys.executable, "-I", hook], input=json.dumps({"cwd": os.path.realpath(a.path or os.getcwd())}),
                         capture_output=True, text=True).stdout
    if out.strip():
        print(json.loads(out)["hookSpecificOutput"]["additionalContext"])
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("locate", "json", "init-workshop", "doctor", "status"):
        sub.add_parser(name).add_argument("path", nargs="?")
    s = sub.add_parser("init")
    s.add_argument("path", nargs="?")
    s.add_argument("--scope")
    s.add_argument("--documents")
    s.add_argument("--interaction")
    s.add_argument("--explanations", choices=list(R.EXPLANATIONS))
    s = sub.add_parser("explanations")
    s.add_argument("style", choices=list(R.EXPLANATIONS) + ["inherit"])
    s.add_argument("--path")
    s.add_argument("--workshop", action="store_true", help="the workspace default (projects without their own setting)")
    s = sub.add_parser("scope")
    s.add_argument("scope")
    s.add_argument("--reason", required=True)
    s.add_argument("--path")
    s = sub.add_parser("show")
    s.add_argument("path", nargs="?")
    s.add_argument("--md", action="store_true")
    s.add_argument("--all", action="store_true")
    s = sub.add_parser("set")
    s.add_argument("rule")
    s.add_argument("mode", choices=R.MODES)
    s.add_argument("--reason", required=True)
    s.add_argument("--param", action="append")
    s.add_argument("--ref")
    s.add_argument("--path")
    s.add_argument("--workshop", action="store_true")
    s = sub.add_parser("layer")
    s.add_argument("layer", choices=["1", "2"])
    s.add_argument("--reason", required=True)
    s.add_argument("--path")
    s = sub.add_parser("adopt")
    s.add_argument("--reason", required=True)
    s.add_argument("--path")
    s = sub.add_parser("unset")
    s.add_argument("rule")
    s.add_argument("--path")
    s.add_argument("--workshop", action="store_true")
    s = sub.add_parser("locale")
    s.add_argument("--documents")
    s.add_argument("--interaction")
    s.add_argument("--reason", required=True)
    s.add_argument("--path")
    s.add_argument("--workshop", action="store_true", help="the workspace default (projects without their own setting)")
    s = sub.add_parser("anchors")
    s.add_argument("path", nargs="?")
    s.add_argument("--write", action="store_true")
    s = sub.add_parser("gates")
    s.add_argument("path", nargs="?")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("template")
    s.add_argument("name")
    s.add_argument("--path")
    a = ap.parse_args()
    return {"locate": cmd_locate, "show": cmd_show, "json": cmd_json, "set": cmd_set, "unset": cmd_unset,
            "layer": cmd_layer, "scope": cmd_scope, "adopt": cmd_adopt, "init": cmd_init,
            "init-workshop": cmd_init_workshop, "locale": cmd_locale, "explanations": cmd_explanations, "anchors": cmd_anchors,
            "template": cmd_template, "gates": cmd_gates, "doctor": cmd_doctor, "status": cmd_status}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
