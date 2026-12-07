#!/usr/bin/env python3
"""Generate the templates of every language from one source (docs/architecture.md, "Language").

Source — templates/src/*.md: the English text, where
  <!-- t:<id> -->      precedes a translatable block (up to the next blank line; a fenced block — to its closing fence);
  {{table:<id>}}      a table header from schema/documents.json: anchor + labels of the language + column anchors;
  {{list:<id>}}       a key list from the schema (vision: interfaces by number) with list and key anchors.
Every line with words outside a marked block is an error: nothing reaches a template untranslatable by accident.

Translations — locales/<lang>/strings.json: {"strings": {id: {"text": …, "source_hash": sha of the English block}}}.
A translation must keep the structural placeholders of its English block. Outputs: templates/<name> (en) and
locales/<lang>/templates/<name>; they are committed and checked.

  gen-templates.py --check            exit 1 on missing / stale / orphan translations, broken placeholders,
                                      unmarked text or outputs that differ from the committed files
  gen-templates.py --write            regenerate the outputs (after --check passes for the strings)
  gen-templates.py --accept <lang> <id>…   mark translations as reviewed against the current English text
  gen-templates.py --pending <lang>   print English blocks that need a (new) translation, as JSON
"""

import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
SRC = os.path.join(KIT, "templates", "src")
MARK = re.compile(r"^<!-- t:([a-z0-9][a-z0-9.\-]*) -->$")
PLACE = re.compile(r"\{\{(table|list):([a-z0-9.\-]+)\}\}")
FENCE = re.compile(r"^\s*(```|~~~)")


def load(*parts):
    with open(os.path.join(KIT, *parts), encoding="utf-8") as fh:
        return json.load(fh)


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def langs():
    d = os.path.join(KIT, "locales")
    return sorted(x for x in os.listdir(d) if os.path.isfile(os.path.join(d, x, "strings.json")))


def parse(path):
    """[("text", line) | ("block", id, text)] of one source file; errors for unmarked words."""
    lines = open(path, encoding="utf-8").read().split("\n")
    out, errors, i = [], [], 0
    while i < len(lines):
        line = lines[i]
        m = MARK.match(line)
        if m:
            j, block, in_fence = i + 1, [], False
            while j < len(lines):
                if FENCE.match(lines[j]):
                    in_fence = not in_fence
                if not lines[j].strip() and not in_fence:
                    break
                block.append(lines[j])
                j += 1
            out.append(("block", m.group(1), "\n".join(block)))
            i = j
            continue
        stripped = PLACE.sub("", re.sub(r"<!--.*?-->", "", line))
        if re.search(r"[^\W\d_]{2,}", stripped):
            errors.append(f"{os.path.basename(path)}:{i + 1}: words outside a <!-- t:id --> block: {line.strip()[:60]}")
        out.append(("text", line))
        i += 1
    return out, errors


def labels(lang):
    """Column, list-key and list-heading labels of a language (en — the schema)."""
    s = load("schema", "documents.json")
    cols = {tid: {cid: c["label"] for cid, c in t["columns"].items()} for tid, t in s["tables"].items()}
    keys = {lid: dict(l["keys"]) for lid, l in s["lists"].items()}
    if lang != "en":
        a = load("locales", lang, "pack.json")["aliases"]
        for tid, cs in a.get("columns", {}).items():
            for cid, names in cs.items():
                cols[tid][cid] = names[0]
        for lid, ks in a.get("keys", {}).items():
            for k, names in ks.items():
                keys[lid][k] = names[0]
    return cols, keys


def expand(text, lang):
    cols, keys = labels(lang)

    def rep(m):
        kind, ident = m.groups()
        if kind == "table":
            c = cols[ident]
            head = "| " + " | ".join(f"{lab} <!-- hadk:col={cid} -->" for cid, lab in c.items()) + " |"
            return f"<!-- hadk:table={ident} -->\n{head}\n|" + "---|" * len(c)
        return f"<!-- hadk:list={ident} -->\n" + "\n".join(
            f"- {lab}: N <!-- hadk:key={k} -->" for k, lab in keys[ident].items())
    return PLACE.sub(rep, text)


def render(items, lang, strings):
    out = []
    for it in items:
        if it[0] == "text":
            out.append(it[1])
        else:
            _, ident, en = it
            out.append(en if lang == "en" else strings[ident]["text"])
    return expand("\n".join(out), lang)


def collect():
    files, blocks, errors = {}, {}, []
    for name in sorted(os.listdir(SRC)):
        if not name.endswith(".md"):
            continue
        items, errs = parse(os.path.join(SRC, name))
        errors += errs
        files[name] = items
        for it in items:
            if it[0] == "block":
                if it[1] in blocks:
                    errors.append(f"{name}: message id {it[1]} repeats")
                blocks[it[1]] = it[2]
    return files, blocks, errors


def check_strings(lang, blocks):
    st = load("locales", lang, "strings.json")["strings"]
    errors = []
    for ident, en in blocks.items():
        e = st.get(ident)
        if not e:
            errors.append(f"{lang}: missing translation {ident}")
        elif e.get("source_hash") != sha(en):
            errors.append(f"{lang}: stale translation {ident} — the English text changed; review, then --accept")
        elif sorted(PLACE.findall(e["text"])) != sorted(PLACE.findall(en)):
            errors.append(f"{lang}: {ident}: structural placeholders differ from the English block")
    errors += [f"{lang}: orphan translation {i} (no such block)" for i in st if i not in blocks]
    return st, errors


def outputs(files, lang, strings):
    base = os.path.join(KIT, "templates") if lang == "en" else os.path.join(KIT, "locales", lang, "templates")
    return {os.path.join(base, name): render(items, lang, strings) for name, items in files.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    g.add_argument("--accept", nargs="+", metavar="LANG ID")
    g.add_argument("--pending", metavar="LANG")
    a = ap.parse_args()
    files, blocks, errors = collect()
    if a.pending:
        p = os.path.join(KIT, "locales", a.pending, "strings.json")
        st = load("locales", a.pending, "strings.json")["strings"] if os.path.isfile(p) else {}
        print(json.dumps({i: en for i, en in blocks.items() if i not in st or st[i].get("source_hash") != sha(en)},
                         ensure_ascii=False, indent=1))
        return 0
    if a.accept:
        lang, ids = a.accept[0], a.accept[1:]
        p = os.path.join(KIT, "locales", lang, "strings.json")
        data = load("locales", lang, "strings.json")
        for i in ids:
            if i not in data["strings"] or i not in blocks:
                print(f"unknown id {i}", file=sys.stderr)
                return 1
            data["strings"][i]["source_hash"] = sha(blocks[i])
        sys.path.insert(0, HERE)
        import rules
        rules.save_json(p, data)
        print(f"accepted {len(ids)}")
        return 0
    per_lang = {}
    for lang in langs():
        st, errs = check_strings(lang, blocks)
        errors += errs
        per_lang[lang] = st
    if errors:
        print("\n".join(errors))
        return 1
    want = outputs(files, "en", {})
    for lang, st in per_lang.items():
        want.update(outputs(files, lang, st))
    if a.write:
        sys.path.insert(0, HERE)
        import hadk
        for p, text in want.items():
            if not os.path.isfile(p) or open(p, encoding="utf-8").read() != text:
                hadk.write_text(p, text)
                print(f"✓ {os.path.relpath(p, KIT)}")
        return 0
    stale = [os.path.relpath(p, KIT) for p, text in want.items()
             if not os.path.isfile(p) or open(p, encoding="utf-8").read() != text]
    if stale:
        print("generated templates differ from the committed ones — run gen-templates.py --write:\n  " + "\n  ".join(stale))
        return 1
    print(f"templates: {len(files)} sources, {len(blocks)} messages, languages en + {', '.join(per_lang) or '—'} — OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
