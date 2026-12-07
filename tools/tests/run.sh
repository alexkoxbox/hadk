#!/bin/bash
# Hermetic regression of the kit (no live projects). Run: tools/tests/run.sh
# Fixtures: fixture (2.0, Russian, no anchors — legacy), fixture-vision (broken vision count), fixture-21 / fixture-21-pass
# (2.1, Russian, no anchors), fixture-en / fixture-ru (3.0, the same project anchored in English and Russian — results must
# match), fixture-mixed (legacy Russian + canonical English + anchors, broken anchors).
set -u -o pipefail
export PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.." || exit 2
fail=0
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
ok()  { echo "✅ $1"; }
bad() { echo "❌ $1"; fail=1; }
expect() { if eval "$2"; then ok "$1"; else bad "$1"; fi; }
mode() { python3 -I hadk.py json "$1" | python3 -I -c "import json,sys;e=json.load(sys.stdin)['rules']['$2'];print(e['mode']+'/'+e['source'])"; }
# grep for pipes: reads its whole input. `cmd | grep -q` exits on the first match, and under pipefail a producer still
# writing dies of a broken pipe — a matching test then fails at random.
has() { local s; s=$(cat); grep -q "$@" <<< "$s"; }
field() { python3 -I hadk.py json "$1" | python3 -I -c "import json,sys;print(json.load(sys.stdin)['$2'])"; }

# ── check-docs on the legacy 2.0 fixture (Russian, no anchors): exactly the planted errors
cp -R tests/fixture "$tmp/fx"
python3 -I check-docs.py "$tmp/fx" --gate A > "$tmp/docs.txt"; rc=$?
sed -e "s#$tmp/fx#tests/fixture#g" -e "s#core [0-9][0-9.]*#core X.Y.Z#" "$tmp/docs.txt" > "$tmp/docs.norm"
if diff -u tests/expected-check-docs.txt "$tmp/docs.norm"; then ok "check-docs: exactly the planted errors (legacy RU)"; else bad "check-docs: output changed"; fi
expect "check-docs: strict exit code on FAIL/MISSING" "[ $rc -eq 1 ]"
python3 -I check-docs.py "$tmp/fx" --gate A --advisory > /dev/null
expect "check-docs: --advisory → 0" "[ $? -eq 0 ]"
python3 -I check-docs.py tests/fixture-vision > "$tmp/v.txt"
expect "check-docs: broken number in vision → FAIL" "grep -q 'FAIL    icd.vision/vision/in: number not recognized' $tmp/v.txt"
python3 -I check-docs.py "$tmp/fx" --freeze-adr > /dev/null
expect "freeze-adr: new entries carry the hash algorithm" "grep -q 'sha256-body-v1' $tmp/fx/docs/audit/adr-hashes.json"
printf 'changed body line\n' >> "$tmp/fx/docs/adr/0001-fixture.md"
python3 -I check-docs.py "$tmp/fx" > "$tmp/adr.txt"
expect "check-docs: editing the body of an accepted ADR → FAIL" "grep -q 'adr.frozen/.*body of an accepted ADR changed' $tmp/adr.txt"
python3 -I check-docs.py "$tmp/fx" --gate A --json > "$tmp/j.json"
expect "check-docs --json: results with message IDs and params" "python3 -I -c 'import json,sys;d=json.load(open(sys.argv[1]));r=[x for x in d[\"results\"] if x[\"rule\"]==\"icd.vision\" and x[\"status\"]==\"FAIL\"][0];assert r[\"message_id\"]==\"icd.count-mismatch\" and r[\"params\"]=={\"vision\":2,\"icd\":1}' $tmp/j.json"

# ── audit: a synthetic snapshot with traps
python3 -I tests/make_epro2.py "$tmp/fix.epro2"
python3 -I easyeda/audit.py facts "$tmp/fix.epro2" --out "$tmp/a" > "$tmp/a.txt"; rc=$?
expect "audit: strict exit code" "[ $rc -eq 1 ]"
expect "audit: legacy design and tombstone excluded" "! grep -qE 'LEG1|R9' $tmp/a.txt $tmp/a/*.csv"
expect "audit: PAD_NET conflict → FAIL" "grep -q 'FAIL    audit.polarity/D2.1' $tmp/a.txt"
expect "audit: a pin without a net needs nc_confirmed" "grep -q 'audit.polarity/D2.2:.*nc_confirmed' $tmp/a.txt"
expect "audit: board part without schematic → FAIL" "grep -q 'FAIL    audit.consistency/X5' $tmp/a.txt"
expect "audit: part without footprint geometry → FAIL + polarity MISSING" "grep -q 'audit.consistency/snapshot: D3: no FOOTPRINT document' $tmp/a.txt && grep -q 'audit.polarity/D3.?' $tmp/a.txt"
expect "audit: TP on the bottom layer → FAIL" "grep -q 'FAIL    audit.testpoints/TP1' $tmp/a.txt"
expect "audit: duplicate footprint title — separate rows by uuid" "[ \$(grep -c '^fp[AB],FP-2PIN' $tmp/a/footprints.csv) -eq 2 ]"
# 'ok' without evidence gives no PASS; a full chain does; manual data survive regeneration
python3 -I - "$tmp/a/polarity.csv" <<'PY'
import csv,sys
p=sys.argv[1]; rows=list(csv.DictReader(open(p,encoding='utf-8')))
for r in rows:
    if r['refdes']=='D1' and r['footprint_pad']=='1':
        r.update(mpn='1N4148', physical_terminal='anode', expected_function='anode to GND (clamp)',
                 datasheet_source='1N4148 ds p.1', checked_by='test', date='2026-10-15', result='match')
    if r['refdes']=='D1' and r['footprint_pad']=='2':
        r.update(result='ok')
    if r['refdes']=='D2' and r['footprint_pad']=='2':
        r.update(mpn='x', physical_terminal='k', expected_function='cathode', datasheet_source='ds', nc_confirmed='no', checked_by='t', date='2026-10-15', result='match')
w=csv.DictWriter(open(p,'w',encoding='utf-8',newline=''),fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
PY
python3 -I easyeda/audit.py facts "$tmp/fix.epro2" --out "$tmp/a" > "$tmp/a2.txt"
expect "audit: full evidence chain → PASS" "grep -q 'audit.polarity .*PASS 1' $tmp/a2.txt"
expect "audit: a bare 'ok' → not PASS" "grep -q 'audit.polarity/D1.2' $tmp/a2.txt"
expect "audit: negative evidence (nc_confirmed=no) → FAIL" "grep -q 'FAIL    audit.polarity/D2.2: nc_confirmed' $tmp/a2.txt"
expect "audit: manual data kept" "grep -q 'anode to GND' $tmp/a/polarity.csv"
expect "audit --json: valid machine output" "(python3 -I easyeda/audit.py facts \"$tmp/fix.epro2\" --out \"$tmp/a\" --json; true) | python3 -I -c 'import json,sys;d=json.load(sys.stdin);assert all(\"message_id\" in r for r in d[\"results\"])'"

# ── manifest
python3 -I manifest.py create --target pcb --snapshot "$tmp/fix.epro2" --out "$tmp/m.json" > /dev/null
expect "manifest: missing required roles → refused" "[ $? -ne 0 ]"
echo g > "$tmp/g.zip"; echo b > "$tmp/b.csv"
python3 -I manifest.py create --target pcb --snapshot "$tmp/fix.epro2" --role gerber="$tmp/g.zip" --role bom="$tmp/b.csv" --out "$tmp/m.json" > /dev/null
python3 -I manifest.py verify "$tmp/m.json" > /dev/null
expect "manifest: no drill → not PASS" "[ $? -ne 0 ]"
echo d > "$tmp/d.zip"
python3 -I manifest.py create --target pcb --snapshot "$tmp/fix.epro2" --role gerber="$tmp/g.zip" --role drill="$tmp/d.zip" --role bom="$tmp/b.csv" --out "$tmp/m.json" > /dev/null
(cd / && python3 -I "$OLDPWD/manifest.py" verify "$tmp/m.json" --target pcb > /dev/null); rc=$?
expect "manifest: verify from another folder → PASS" "[ $rc -eq 0 ]"
python3 -I manifest.py verify "$tmp/m.json" --target panel > /dev/null
expect "manifest: another target → FAIL" "[ $? -ne 0 ]"
echo '{"schema":1,"target":"pcb","files":{}}' > "$tmp/empty.json"
python3 -I manifest.py verify "$tmp/empty.json" > /dev/null
expect "manifest: empty → not PASS" "[ $? -ne 0 ]"
echo changed > "$tmp/b.csv"
python3 -I manifest.py verify "$tmp/m.json" > /dev/null
expect "manifest: changed output → FAIL" "[ $? -ne 0 ]"
echo '{"schema":1,"target":"fw","files":[],"meta":{}}' > "$tmp/bad.json"
expect "manifest: broken structure → FAIL, not an exception" "(python3 -I manifest.py verify \"$tmp/bad.json\" 2>&1; true) | has '^FAIL'"

# ── ADR hook: English and legacy Russian statuses, one-edit transitions
proj="$tmp/proj"; adr="$proj/docs/adr/0001-x.md"; mkdir -p "$(dirname "$adr")" "$proj/.hadk"
echo '{"schema":2,"adopted":"3.0","rules":{}}' > "$proj/.hadk/process.json"
printf '# ADR\n\n**Status:** accepted\n**Date:** 2026-10-15\n\nBody.\n' > "$adr"
hook() { echo "$1" | python3 -I hooks/adr-guard.py 2>/dev/null; echo $?; }
edit() { python3 -I -c 'import json,sys;print(json.dumps({"tool_name":"Edit","tool_input":{"file_path":sys.argv[1],"old_string":sys.argv[2],"new_string":sys.argv[3]}}))' "$@"; }
expect "hook: accepted → superseded with 'Superseded by' allowed" "[ \$(hook \"\$(edit \"$adr\" '**Status:** accepted' \$'**Status:** superseded\n**Superseded by:** ADR-0002')\") -eq 0 ]"
expect "hook: superseded without a successor blocked" "[ \$(hook \"\$(edit \"$adr\" '**Status:** accepted' '**Status:** superseded')\") -eq 2 ]"
expect "hook: withdrawn allowed, withdrawn with a successor blocked" "[ \$(hook \"\$(edit \"$adr\" '**Status:** accepted' '**Status:** withdrawn')\") -eq 0 ] && [ \$(hook \"\$(edit \"$adr\" '**Status:** accepted' \$'**Status:** withdrawn\n**Superseded by:** ADR-0002')\") -eq 2 ]"
expect "hook: junk in the status line blocked" "[ \$(hook \"\$(edit \"$adr\" '**Status:** accepted' '**Status:** accepted, but the body differs')\") -eq 2 ]"
expect "hook: body edit blocked" "[ \$(hook \"\$(edit \"$adr\" 'Body.' 'Other.')\") -eq 2 ]"
expect "hook: Write of the whole file blocked" "[ \$(hook '{\"tool_name\":\"Write\",\"tool_input\":{\"file_path\":\"$adr\",\"content\":\"x\"}}') -eq 2 ]"
rel=$(echo "{\"tool_name\":\"Write\",\"cwd\":\"$proj\",\"tool_input\":{\"file_path\":\"docs/adr/0001-x.md\",\"content\":\"x\"}}" | python3 -I hooks/adr-guard.py 2>/dev/null; echo $?)
expect "hook: a relative path does not bypass" "[ $rel -eq 2 ]"
lp="$tmp/legacy"; mkdir -p "$lp/.hadk" "$lp/docs/adr" && cp tests/fixture/.hadk/process.json "$lp/.hadk/" && cp tests/fixture/docs/adr/0001-fixture.md "$lp/docs/adr/"
legacy_edit=$(python3 -I - "$lp/docs/adr/0001-fixture.md" <<'PY'
import json,sys
p=sys.argv[1]; status=[l for l in open(p,encoding="utf-8").read().splitlines() if l.startswith("**")][0]
word=json.load(open("../locales/ru/legacy.json",encoding="utf-8"))["aliases"]["values"]["adr-status"]["superseded"][0].rstrip("*").capitalize()
label=status.split(":**")[0]
print(json.dumps({"tool_name":"Edit","tool_input":{"file_path":p,"old_string":status,"new_string":f"{label}:** {word} ADR-0002"}}))
PY
)
expect "hook: legacy RU status → inline 'superseded ADR-NNNN' allowed" "[ \$(hook '$legacy_edit') -eq 0 ]"
mkdir -p "$tmp/noproj/docs/adr" && cp "$adr" "$tmp/noproj/docs/adr/0001-x.md"
expect "hook: outside a HADK project — no blocking" "[ \$(hook '{\"tool_name\":\"Write\",\"tool_input\":{\"file_path\":\"$tmp/noproj/docs/adr/0001-x.md\",\"content\":\"x\"}}') -eq 0 ]"
python3 -I hadk.py set adr.frozen off --reason "checking the mode" --path "$proj" > /dev/null
expect "hook: adr.frozen off → no guard" "[ \$(hook '{\"tool_name\":\"Write\",\"tool_input\":{\"file_path\":\"$adr\",\"content\":\"x\"}}') -eq 0 ]"
expect "hook: junk input → 0 (fail-open)" "[ \$(echo 'not json' | python3 -I hooks/adr-guard.py 2>/dev/null; echo \$?) -eq 0 ]"

# ── resolver and hadk.py: a workspace + two projects
ws="$tmp/ws"; mkdir -p "$ws/P1/docs" "$ws/P2"; echo "# root" > "$ws/CLAUDE.md"
python3 -I hadk.py init-workshop "$ws" > /dev/null && python3 -I hadk.py init "$ws/P1" > /dev/null && python3 -I hadk.py init "$ws/P2" > /dev/null
expect "init: a workspace as a project — refused" "! python3 -I hadk.py init \"$ws\" 2>/dev/null"
expect "init: a project inside a project — refused" "mkdir -p \"$ws/P1/sub\" && ! python3 -I hadk.py init \"$ws/P1/sub\" 2>/dev/null"
expect "init: the block goes to AGENTS.md; the project's CLAUDE.md imports it (CLAUDE.md above)" "grep -q 'hadk:start' \"$ws/P1/AGENTS.md\" && grep -qx '@AGENTS.md' \"$ws/P1/CLAUDE.md\""
python3 -I hadk.py init "$ws/P1" > /dev/null
expect "init: the block names owner-only product decisions and recording process remarks without the command" "grep -q 'never decides them itself' \"$ws/P1/AGENTS.md\" && grep -q 'in the same turn' \"$ws/P1/AGENTS.md\" && grep -q 'tool defect' \"$ws/P1/AGENTS.md\" && grep -q 'Each owner' \"$ws/P1/AGENTS.md\" && grep -q 'holds only what was decided' \"$ws/P1/AGENTS.md\""
expect "doctor/status: a current block — no outdated warning" "! python3 -I hadk.py doctor \"$ws/P1\" | has 'activation block outdated' && ! python3 -I hadk.py status \"$ws/P1\" | has 'block outdated'"
python3 -I -c 'import sys;p=sys.argv[1];t=open(p).read();open(p,"w").write(t.replace("never decides them itself","decides"))' "$ws/P1/AGENTS.md"
expect "doctor/status: an outdated block is reported, init refreshes it" "python3 -I hadk.py doctor \"$ws/P1\" | has 'activation block outdated: AGENTS.md' && python3 -I hadk.py status \"$ws/P1\" | has 'activation block outdated: /hw:update' && python3 -I hadk.py init \"$ws/P1\" > /dev/null && grep -q 'never decides them itself' \"$ws/P1/AGENTS.md\""
expect "init: a second run — one block" "[ \$(grep -c 'hadk:start' \"$ws/P1/AGENTS.md\") -eq 1 ]"
mkdir -p "$ws/P3" && printf '<!-- hadk:start -->\nno end\n' > "$ws/P3/AGENTS.md"
expect "init: unpaired markers — refused, nothing created" "! python3 -I hadk.py init \"$ws/P3\" 2>/dev/null && [ ! -e \"$ws/P3/.hadk\" ]"
mkdir -p "$ws/P4" && printf '# own rules\n' > "$ws/P4/CLAUDE.md" && python3 -I hadk.py init "$ws/P4" > /dev/null
expect "init: CLAUDE.md without the import — the block is duplicated there, no import forced" "grep -q 'hadk:start' \"$ws/P4/CLAUDE.md\" && ! grep -q '@AGENTS.md' \"$ws/P4/CLAUDE.md\""
expect "init: a folder with projects inside — refused (it is a workspace)" "mkdir -p \"$tmp/ws2/A/.hadk\" && echo '{\"schema\":1,\"adopted\":\"2.0\",\"rules\":{}}' > \"$tmp/ws2/A/.hadk/process.json\" && ! python3 -I hadk.py init \"$tmp/ws2\" 2>/dev/null"
expect "init: projects in the workspace list" "grep -q '\"P1\"' \"$ws/.hadk/workshop.json\" && grep -q '\"P2\"' \"$ws/.hadk/workshop.json\""
expect "locate: a project file → the project root" "[ \"\$(python3 -I hadk.py locate \"$ws/P1/docs/new.md\")\" = \"\$(cd \"$ws/P1\" && pwd -P)\" ]"
expect "locate: a workspace root is not a project" "! python3 -I hadk.py locate \"$ws\" > /dev/null"
python3 -I hadk.py set icd off --reason "workspace: group" --workshop --path "$ws" > /dev/null
python3 -I hadk.py set icd.svc on --reason "workspace: rule" --workshop --path "$ws" > /dev/null
python3 -I hadk.py set icd on --reason "project: group" --path "$ws/P1" > /dev/null
expect "order: within a layer the rule beats the group (workspace icd off + icd.svc on)" "[ \$(mode \"$ws/P2\" icd.svc) = on/workspace ] && [ \$(mode \"$ws/P2\" icd.port) = off/workspace ]"
expect "order: the layer beats detail (project icd on > workspace icd.svc)" "[ \$(mode \"$ws/P1\" icd.svc) = on/project ]"
expect "set: a mode not in the registry — refused, rolled back" "! python3 -I hadk.py set baseline.target off --reason 'not allowed' --path \"$ws/P1\" 2>/dev/null && ! grep -q baseline.target \"$ws/P1/.hadk/process.json\""
expect "set: no reason — refused" "! python3 -I hadk.py set icd.svc off --reason '' --path \"$ws/P1\" 2>/dev/null"
python3 -I hadk.py set audit.polarity off --reason "loudness check" --path "$ws/P1" > /dev/null
expect "critical tailoring — loudly in show and status" "python3 -I hadk.py show \"$ws/P1\" | has 'CRITICAL TAILORING audit.polarity' && python3 -I hadk.py status \"$ws/P1\" | has 'CRITICAL TAILORING: audit.polarity'"
expect "status: silent in a workspace root" "[ -z \"\$(python3 -I hadk.py status \"$ws\")\" ]"
expect "layer 1: production rules — na" "[ \$(mode \"$ws/P2\" series.compliance | cut -d/ -f1) = na ]"
python3 -I hadk.py layer 2 --reason "production" --path "$ws/P2" > /dev/null
expect "layer 2: production rules — on" "[ \$(mode \"$ws/P2\" series.compliance) = on/core ]"
cp "$ws/P2/.hadk/process.json" "$tmp/p2.bak"
python3 -I -c 'import json,sys;p=sys.argv[1];d=json.load(open(p));d["adopted"]="1.0";d.pop("document_locale",None);json.dump(d,open(p,"w"))' "$ws/P2/.hadk/process.json"
expect "adopted older than the rule → hint" "[ \$(mode \"$ws/P2\" req.method | cut -d/ -f1) = hint ]"
python3 -I -c 'import json,sys;p=sys.argv[1];d=json.load(open(p));d["adopted"]="99.0";json.dump(d,open(p,"w"))' "$ws/P2/.hadk/process.json"
expect "adopted newer than the core → settings error" "python3 -I hadk.py status \"$ws/P2\" | has 'broken'"
python3 -I -c 'import json,sys;p=sys.argv[1];d=json.load(open(p));d["adopted"]="2.0";d["rules"]={"no.such":{"mode":"off","reason":"xxx"}};json.dump(d,open(p,"w"))' "$ws/P2/.hadk/process.json"
expect "unknown rule → error, check-docs reports broken settings" "(python3 -I check-docs.py \"$ws/P2\"; true) | has 'project settings are broken'"
python3 -I check-docs.py "$ws/P2" --advisory > /dev/null; rc=$?
expect "broken settings → code 2 even with --advisory" "[ $rc -eq 2 ]"
python3 -I -c 'import json,sys;p=sys.argv[1];d=json.load(open(p));d["adopted"]="1.0";d["rules"]={"req":{"mode":"on","reason":"group switched on"}};json.dump(d,open(p,"w"))' "$ws/P2/.hadk/process.json"
expect "a group setting does not accept future rules (req on + adopted 1.0 → hint)" "[ \$(mode \"$ws/P2\" req.method | cut -d/ -f1) = hint ]"
expect "a new critical rule as a hint — loudly" "python3 -I hadk.py show \"$ws/P2\" | has 'NEW CRITICAL RULE audit.polarity'"
cp "$tmp/p2.bak" "$ws/P2/.hadk/process.json"
expect "a group mode not supported by every rule of the group — refused" "! python3 -I hadk.py set baseline off --reason 'not as a whole' --path \"$ws/P2\" 2>/dev/null && ! grep -q '\"baseline\"' \"$ws/P2/.hadk/process.json\""
mkdir -p "$tmp/ws3/.hadk" && echo '{"schema":1,"rules":{},"projects":[]}' > "$tmp/ws3/.hadk/workshop.json" && cp -R "$ws/P2" "$tmp/ws3/P2"
python3 -I -c 'import json,os,sys;p=sys.argv[1];d=json.load(open(p));d["workshop"]=os.path.relpath(sys.argv[2],os.path.dirname(os.path.dirname(p)));json.dump(d,open(p,"w"))' "$tmp/ws3/P2/.hadk/process.json" "$ws"
python3 -I hadk.py set req.method relax --reason "workspace by reference" --workshop --path "$tmp/ws3/P2" > /dev/null
expect "--workshop from a project changes the workspace it references, not the nearest one" "grep -q req.method \"$ws/.hadk/workshop.json\" && ! grep -q req.method \"$tmp/ws3/.hadk/workshop.json\""
python3 -I hadk.py unset req.method --workshop --path "$ws/P2" > /dev/null
expect "contract: a result with an unknown rule — code 2" "python3 -I -c 'import sys;sys.path.insert(0,\".\");import report;sys.exit(report.report(\"t\",[(\"no.rule\",\"x\",\"FAIL\",\"\",{})],None,True))' > /dev/null; [ \$? -eq 2 ]"
expect "contract: an unknown message ID — code 2" "python3 -I -c 'import sys;sys.path.insert(0,\".\");import report;sys.exit(report.report(\"t\",[(\"icd.port\",\"x\",\"FAIL\",\"no.such-message\",{})],None,True))' > /dev/null; [ \$? -eq 2 ]"
expect "contract: params not matching the placeholders — code 2" "python3 -I -c 'import sys;sys.path.insert(0,\".\");import report;sys.exit(report.report(\"t\",[(\"icd.port\",\"x\",\"FAIL\",\"cells.empty\",{\"cols\":[\"a\"]})],None,True))' > /dev/null; [ \$? -eq 2 ]"
expect "contract: an old 4-tuple — code 2" "python3 -I -c 'import sys;sys.path.insert(0,\".\");import report;sys.exit(report.report(\"t\",[(\"icd.port\",\"x\",\"FAIL\",\"\")],None,True))' > /dev/null; [ \$? -eq 2 ]"
python3 -I hadk.py set icd.port relax --reason "early prototype" --path "$tmp/fx" > /dev/null
python3 -I check-docs.py "$tmp/fx" --gate A > "$tmp/relax.txt"
expect "relax: a FAIL of the rule → WARN, not in 'Open'" "grep -q 'WARN    icd.port/PORT/PORT-03' $tmp/relax.txt && ! grep -q 'FAIL    icd.port/' $tmp/relax.txt"
python3 -I hadk.py set icd.port off --reason "no ports at all" --path "$tmp/fx" > /dev/null
expect "off: the rule is not checked" "(python3 -I check-docs.py \"$tmp/fx\" --gate A; true) | has 'icd.port  *OFF'"
expect "doctor: 1.x traces found" "mkdir -p \"$tmp/old/.claude\" && ln -s /nonexistent \"$tmp/old/.hadk\" && echo '{\"hooks\":{\"PreToolUse\":[{\"hooks\":[{\"command\":\"python3 -I .hadk/tools/hooks/adr-guard.py\"}]}]}}' > \"$tmp/old/.claude/settings.json\" && python3 -I hadk.py doctor \"$tmp/old\" | has 'the 1.x ADR hook'"

# ── 2.1: scope, applicability, deprecation, off-by-default rules, gate targets, new checks
f21="$tmp/f21"; cp -R tests/fixture-21 "$f21"
expect "scope: a rule that does not apply → na with a reason" "python3 -I hadk.py scope pcb --reason 'analog' --path \"$f21\" > /dev/null && [ \$(mode \"$f21\" fw.pinmap) = na/scope ] && python3 -I hadk.py show \"$f21\" | has 'fw.pinmap.*N/A: scope has no mcu/fpga'"
expect "scope: empty and unknown — refused, file unchanged" "! python3 -I hadk.py scope '' --reason 'x' --path \"$f21\" 2>/dev/null && ! python3 -I hadk.py scope pcb,quantum --reason 'x' --path \"$f21\" 2>/dev/null && grep -q '\"pcb\"' \"$f21/.hadk/process.json\""
expect "scope: mcu only → board rules na; all — everything applies" "python3 -I hadk.py scope mcu --reason 'dev board' --path \"$f21\" > /dev/null && [ \$(mode \"$f21\" audit.polarity | cut -d/ -f1) = na ] && python3 -I hadk.py scope all --reason 'all' --path \"$f21\" > /dev/null && [ \$(mode \"$f21\" audit.polarity) = on/core ]"
python3 -I hadk.py scope pcb,mcu --reason "fixture" --path "$f21" > /dev/null
expect "deprecated: adopted 2.1 → baseline.target na, baseline.target-2 on" "[ \$(mode \"$f21\" baseline.target | cut -d/ -f1) = na ] && [ \$(mode \"$f21\" baseline.target-2) = on/core ]"
expect "deprecated: adopted 2.0 → baseline.target on, baseline.target-2 hint" "[ \$(mode \"$tmp/fx\" baseline.target) = on/core ] && [ \$(mode \"$tmp/fx\" baseline.target-2 | cut -d/ -f1) = hint ]"
expect "default off: gate.value off, check-docs does not check it" "[ \$(mode \"$f21\" gate.value) = off/core ] && ! (python3 -I check-docs.py \"$f21\" --gate A --target schematic; true) | has gate.value"
python3 -I hadk.py set gate.value on --reason "checking value before hardware" --path "$f21" > /dev/null
expect "gate.value on → A/schematic without an evaluation log is MISSING" "(python3 -I check-docs.py \"$f21\" --gate A --target schematic; true) | has 'MISSING gate.value/evaluation-log'"
python3 -I check-docs.py "$f21" --gate A --target platform > "$tmp/a21.txt"
expect "A/platform: a budget without 'measured how' → FAIL" "grep -q 'FAIL    gate.a-platform/budget/RAM' $tmp/a21.txt"
expect "A/platform: an open blocking HYP → FAIL" "grep -q 'FAIL    gate.a-platform/hyp/HYP-01' $tmp/a21.txt"
expect "kill criteria: HYP for B without one → FAIL; HYP for A — not checked" "grep -q 'FAIL    practice.kill-criteria/HYP-02' $tmp/a21.txt && ! grep -q 'HYP-03' $tmp/a21.txt"
expect "decisions: duplicate D-ID, ADR outside the index, amendment to a missing decision → FAIL" "grep -q 'decisions.unique-id/D-001' $tmp/a21.txt && grep -q 'decisions.index/ADR-0001' $tmp/a21.txt && grep -q 'decisions.index/A-02→D-099' $tmp/a21.txt && ! grep -q 'A-01' $tmp/a21.txt"
expect "targets: A/pcb → FAIL baseline.target-2; A without a target → MISSING" "(python3 -I check-docs.py \"$f21\" --gate A --target pcb; true) | has 'FAIL    baseline.target-2/A' && (python3 -I check-docs.py \"$f21\" --gate A; true) | has 'MISSING baseline.target-2/A'"
expect "targets: gate C has no targets → FAIL baseline.target-2" "(python3 -I check-docs.py \"$f21\" --gate C --target pcb; true) | has 'FAIL    baseline.target-2/C'"
python3 -I check-docs.py "$f21" --gate B --target pcb --snapshot "$tmp/fix.epro2" > "$tmp/b21.txt"
expect "pinmap: net differs from the board → FAIL, matches → PASS" "grep -q 'FAIL    fw.pinmap/D1.2: pinmap says WRONG, the board has SIG' $tmp/b21.txt && grep -q 'fw.pinmap .*PASS 1' $tmp/b21.txt"
expect "pinmap: B/pcb without a snapshot → MISSING" "(python3 -I check-docs.py \"$f21\" --gate B --target pcb; true) | has 'MISSING fw.pinmap/snapshot'"
expect "release-trace: as-built without FW baseline at gate C → MISSING" "(python3 -I check-docs.py \"$f21\" --gate C; true) | has 'MISSING fw.release-trace/SN-001.md'"
expect "manifest fw: no meta → refused; with meta and no snapshot → PASS" "! python3 -I manifest.py create --target fw --role fw-binary=\"$tmp/g.zip\" --out \"$tmp/fw.json\" > /dev/null && python3 -I manifest.py create --target fw --role fw-binary=\"$tmp/g.zip\" --meta source_rev=abc123 --meta toolchain=gcc-13 --meta hw_rev=rA --out \"$tmp/fw.json\" > /dev/null && python3 -I manifest.py verify \"$tmp/fw.json\" --target fw > /dev/null"
expect "init --scope: schema 2 and scope written" "mkdir -p \"$tmp/new21\" && python3 -I hadk.py init \"$tmp/new21\" --scope pcb,enclosure > /dev/null && grep -q '\"schema\": 2' \"$tmp/new21/.hadk/process.json\" && grep -q enclosure \"$tmp/new21/.hadk/process.json\""
expect "init --scope with a repeat — refused, nothing created" "mkdir -p \"$tmp/dup\" && ! python3 -I hadk.py init \"$tmp/dup\" --scope pcb,pcb 2>/dev/null && [ ! -e \"$tmp/dup/.hadk\" ]"

# ── 2.1: positive scenarios (fixture-21-pass) and review regressions
g21="$tmp/g21"; cp -R tests/fixture-21-pass "$g21"
python3 -I check-docs.py "$g21" --gate A --target platform > "$tmp/ga.txt"
expect "A/platform: fixed budgets, closed HYP, decision index → PASS" "! grep -qE 'FAIL|MISSING' <(grep -E 'gate.a-platform|kill-criteria|decisions' $tmp/ga.txt) && grep -q 'gate.a-platform .*PASS 3' $tmp/ga.txt"
python3 -I check-docs.py "$g21" --gate B --target pcb --snapshot "$tmp/fix.epro2" > "$tmp/gb.txt"
expect "B/pcb: pinmap matches the board → PASS only" "grep -q 'fw.pinmap .*PASS 2' $tmp/gb.txt && ! grep -q 'FAIL    fw.pinmap\|MISSING fw.pinmap' $tmp/gb.txt"
expect "release-trace: an 'N/A: reason' row in as-built → N/A, not MISSING" "(python3 -I check-docs.py \"$g21\" --gate C; true) | has 'fw.release-trace .*N/A 1'"
python3 -I check-docs.py "$g21" --gate B --target fw --manifest "$tmp/fw.json" > "$tmp/gf.txt"
expect "B/fw: fw manifest with meta → baseline.manifest PASS" "grep -q 'baseline.manifest .*PASS' $tmp/gf.txt && ! grep -q 'baseline.manifest/' $tmp/gf.txt"
python3 -I hadk.py set baseline.target on --reason "keep the old one" --path "$g21" > /dev/null
expect "deprecated: an explicit setting does not cancel na; a diagnostic is shown" "[ \$(mode \"$g21\" baseline.target | cut -d/ -f1) = na ] && python3 -I hadk.py show \"$g21\" | has 'baseline.target: set in settings but deprecated'"
python3 -I hadk.py unset baseline.target --path "$g21" > /dev/null
python3 -I hadk.py set gate.value on --reason "value" --path "$g21" > /dev/null
expect "gate.value: a record without the build version does not count" "(python3 -I check-docs.py \"$g21\" --gate A --target schematic; true) | has 'MISSING gate.value/evaluation-log'"
sed -i.bak 's/| EV-001 | 2026-10-15 | |/| EV-001 | 2026-10-15 | proto v3, preset 1 |/' "$g21/docs/evaluation-log.md"
expect "gate.value: a full record → PASS" "(python3 -I check-docs.py \"$g21\" --gate A --target schematic; true) | has 'gate.value .*PASS 1'"
expect "gate.value: checked already at A/platform" "(python3 -I check-docs.py \"$g21\" --gate A --target platform; true) | has 'gate.value .*PASS 1'"
printf 'refdes,pad,net,signal,function,direction,safe_state,note\nD1,1,GND,GND,ground,power,N/A: not driven by firmware,\n' > "$g21/docs/pinmap.csv"
expect "pinmap: a board pad without a pinmap row → MISSING" "(python3 -I check-docs.py \"$g21\" --gate B --target pcb --snapshot \"$tmp/fix.epro2\"; true) | has 'MISSING fw.pinmap/D1.2'"
printf 'refdes,pad,net,signal,function,direction,safe_state,note\nD1,1,GND,GND,ground,power,,\nD1,2,SIG,LED,led,out,,\n' > "$g21/docs/pinmap.csv"
expect "pinmap: an output without safe_state → FAIL" "(python3 -I check-docs.py \"$g21\" --gate B --target pcb --snapshot \"$tmp/fix.epro2\"; true) | has 'FAIL    fw.pinmap/D1.2: an output without safe_state'"
mkdir -p "$g21/docs/audit" && printf 'refdes,pad,net\nD1,1,GND\nD1,2,SIG\n' > "$g21/docs/audit/pin-nets.csv"
printf 'refdes,pad,net,signal,function,direction,safe_state,note\nD1,1,GND,GND,ground,power,N/A: not driven by firmware,\nD1,2,SIG,LED,led,out,low,\n' > "$g21/docs/pinmap.csv"
expect "pinmap: without an EDA adapter — checked against a hand-made audit/pin-nets.csv" "(python3 -I check-docs.py \"$g21\" --gate B --target pcb; true) | has 'fw.pinmap .*PASS 2'"
reg() { printf '# Register\n\n| ID | Type | Claim / possible failure | Consequence | How to check or mitigation | For gate | Kill criterion | Status |\n|---|---|---|---|---|---|---|---|\n| HYP-01 | HYP | quiet enough | corrections | A/B | B | %s | proposed |\n' "$1" > "$g21/docs/register.md"; python3 -I check-docs.py "$g21" > "$tmp/reg.txt"; }
reg 'N/A: a miss leads to corrections only'
expect "kill criteria: 'N/A: reason' is a normal answer — PASS, no finding" "grep -q 'practice.kill-criteria .*PASS 1' $tmp/reg.txt && ! grep -q 'kill-criteria/HYP-01\|docs.na-reason/register' $tmp/reg.txt"
reg 'N/A'
expect "kill criteria: a bare N/A → FAIL" "grep -q 'FAIL    practice.kill-criteria/HYP-01' $tmp/reg.txt"
printf '# Register\n\n| ID | Type | Claim |\n|---|---|---|\n| HYP-01 | HYP | x |\n' > "$g21/docs/register.md"
expect "kill criteria: a register without the gate column — FAIL, not silence" "(python3 -I check-docs.py \"$g21\"; true) | has 'FAIL    practice.kill-criteria/register'"
mkdir -p "$g21/docs/my" && mv "$g21/docs/decisions.md" "$g21/docs/my/idx.md" && printf '| `decisions.md` | `my/idx.md` | Ph4 | |\n' >> "$g21/.hadk/crosswalk.md"
cf="$tmp/cf"; cp -R tests/fixture-en "$cf" && printf 'x\n' > "$cf/docs/capture.md" && sed 's#^| Phase 5 sprints, `audit/` | |#| Phase 5 sprints, `audit/` | `capture.md` |#' ../templates/crosswalk.md > "$cf/.hadk/crosswalk.md"
python3 -I check-docs.py "$cf" --freeze-adr > "$tmp/cf.txt" 2>&1; rc=$?
expect "crosswalk: audit/ mapped to a file — FAIL with a message, no crash, hashes go to the default folder" "[ $rc -eq 1 ] && grep -q 'maps this folder to a file docs/capture.md' \"$tmp/cf.txt\" && ! grep -q Traceback \"$tmp/cf.txt\" && [ -f \"$cf/docs/audit/adr-hashes.json\" ]"
co="$tmp/co/p"; mkdir -p "$tmp/co/out" && cp -R tests/fixture-en "$co" && cp "$co/docs/requirements.md" "$tmp/co/out/req.md" && ln -s ../../out "$co/docs/link"
sed -i.bak 's/<!-- hadk:[^>]*-->//g' "$tmp/co/out/req.md"; cp "$tmp/co/out/req.md" "$tmp/co/req.orig"
for m in '../../out' 'docs/../../out' 'link'; do
  { sed -n '1,/^|---/p' ../templates/crosswalk.md; printf '| `audit/` | `%s/` | | |\n| `requirements.md` | `%s/req.md` | | |\n' "$m" "$m"; } > "$co/.hadk/crosswalk.md"
  rc=0; python3 -I check-docs.py "$co" --freeze-adr > "$tmp/co.txt" 2>&1 || rc=$?
  python3 -I hadk.py anchors "$co" --write > "$tmp/co-a.txt" 2>&1 || echo anchors-failed >> "$tmp/co.txt"
  expect "crosswalk: a path leaving docs/ ($m) — FAIL, nothing written outside" "[ $rc -eq 1 ] && [ \$(grep -c 'leaves docs/' \"$tmp/co.txt\") -eq 2 ] && ! grep -q anchors-failed \"$tmp/co.txt\" && [ ! -e \"$tmp/co/out/adr-hashes.json\" ] && cmp -s \"$tmp/co/out/req.md\" \"$tmp/co/req.orig\""
done
expect "crosswalk: a custom path to the decision index is read" "! (python3 -I check-docs.py \"$g21\" --gate A --target platform; true) | has 'decisions.index/decisions.md'"

# ── 3.0: languages, anchors, packs, templates
python3 -I check-docs.py tests/fixture-en --gate A --target schematic --json > "$tmp/en.json"
python3 -I check-docs.py tests/fixture-ru --gate A --target schematic --json > "$tmp/ru.json"
expect "language independence: the same project in EN and RU gives the same results" "python3 -I - $tmp/en.json $tmp/ru.json <<'PY'
import json,sys
a,b=[json.load(open(f))['results'] for f in sys.argv[1:3]]
skip=lambda r: r['rule']=='adr.frozen' or r['message_id']=='row.na'   # ADR baseline and user prose differ by design
k=lambda r:(r['rule'],r['subject'],r['status'],r['message_id'],json.dumps(r['params'],sort_keys=True))
assert sorted(k(r) for r in a if not skip(r))==sorted(k(r) for r in b if not skip(r))
assert any(r['rule']=='icd.vision' and r['status']=='FAIL' for r in a)
PY"
expect "a Russian ADR with a 2.x hash (plain string) is read as is → PASS" "python3 -I -c 'import json,sys;r=[x for x in json.load(open(sys.argv[1]))[\"results\"] if x[\"rule\"]==\"adr.frozen\"];assert r and all(x[\"status\"]==\"PASS\" for x in r)' $tmp/ru.json"
expect "an English ADR without a baseline → MISSING" "python3 -I -c 'import json,sys;r=[x for x in json.load(open(sys.argv[1]))[\"results\"] if x[\"rule\"]==\"adr.frozen\"];assert r and r[0][\"status\"]==\"MISSING\"' $tmp/en.json"
mx="$tmp/mx"; cp -R tests/fixture-mixed "$mx"
python3 -I check-docs.py "$mx" > "$tmp/mx.txt"
expect "mixed: an unknown anchor → FAIL docs.anchors" "grep -q 'FAIL    docs.anchors/docs/test-plan.md:8: unknown anchor' $tmp/mx.txt"
expect "mixed: a misplaced anchor → FAIL docs.anchors" "grep -q 'docs.anchors/docs/test-plan.md:13: anchor <!-- hadk:table=test.fw --> is not on the line right before' $tmp/mx.txt"
expect "mixed: legacy RU tables are read in an English project (fallback)" "grep -q 'FAIL    icd.port/PORT/PORT-03: empty or placeholder: Connector MPN' $tmp/mx.txt"
expect "doctor: counters show legacy fallback" "python3 -I hadk.py doctor \"$mx\" | has 'legacy-fallback [1-9]'"
expect "locale: changing the document language before anchoring — refused" "! python3 -I hadk.py locale --documents ru --reason 'switch' --path \"$mx\" 2>/dev/null && grep -q '\"en\"' \"$mx/.hadk/process.json\""
expect "anchors: preview does not write" "python3 -I hadk.py anchors \"$mx\" | has 'preview only' && ! grep -q 'hadk:table=icd.port' \"$mx/docs/interfaces.md\""
python3 -I hadk.py anchors "$mx" --write > /dev/null
expect "anchors --write: everything recognized is anchored; doctor shows no fallback" "grep -q 'hadk:table=icd.port' \"$mx/docs/interfaces.md\" && python3 -I hadk.py doctor \"$mx\" | has 'canonical 0 · locale-alias 0 · legacy-fallback 0'"
python3 -I check-docs.py "$mx" > "$tmp/mx2.txt"
expect "anchors --write: the same findings after anchoring (only anchor errors stay)" "grep -q 'FAIL    icd.port/PORT/PORT-03' $tmp/mx2.txt && grep -q 'docs.anchors/docs/test-plan.md' $tmp/mx2.txt"
python3 -I - "$mx/docs/test-plan.md" <<'PYF'
import re,sys; p=sys.argv[1]; s=open(p,encoding="utf-8").read()
s=s.replace("<!-- hadk:table=no.such-table -->\n","").replace("<!-- hadk:table=test.fw -->\n\nText between the anchor and the table.\n","Text before the table.\n")
open(p,"w",encoding="utf-8").write(s)
PYF
expect "locale: after anchoring and fixing anchor errors the document language can change" "python3 -I hadk.py locale --documents ru --interaction ru --reason 'team switched' --path \"$mx\" > /dev/null && [ \$(field \"$mx\" document_locale) = ru ]"
an="$tmp/an"; mkdir -p "$an/.hadk" "$an/docs" && cp tests/fixture-en/.hadk/process.json "$an/.hadk/" && cp tests/fixture-en/.hadk/crosswalk.md "$an/.hadk/"
printf '# V\n\n## 4. Interfaces by number\n\n<!-- hadk:list=vision.counts -->\n- Inputs: 1 <!-- hadk:key=in -->\n- Outputs: 1 <!-- hadk:key=nope -->\n- Power: 1 <!-- hadk:key=in -->\n\n<!-- hadk:table =icd.port -->\n<!-- hadk:table=req.main -->\n| REQ-ID <!-- hadk:col=req.id --> | X <!-- hadk:col=port.net --> |\n|---|---|\n' > "$an/docs/vision.md"
python3 -I check-docs.py "$an" > "$tmp/an.txt"
expect "anchors: unknown key, duplicate key, malformed form, foreign document, column of another table → FAIL" "grep -q 'vision.md:7: unknown anchor' $tmp/an.txt && grep -q 'vision.md:8: anchor <!-- hadk:key=in --> repeats' $tmp/an.txt && grep -q 'vision.md:10: malformed anchor' $tmp/an.txt && grep -q 'vision.md:11: anchor <!-- hadk:table=req.main --> belongs to the requirements document' $tmp/an.txt && grep -q 'names a column of another table' $tmp/an.txt"
expect "packs: every bundled pack is valid (schema, core range, IDs, no collisions)" "python3 -I -c 'import sys;sys.path.insert(0,\".\");import docmodel as D;import os;p=[x for l in os.listdir(\"../locales\") if os.path.isfile(\"../locales/\"+l+\"/pack.json\") for x in D.pack_problems(l)]+D.pack_problems(\"ru\",\"legacy.json\");assert not p,p'"
kp="$tmp/kitpack"; mkdir -p "$kp" && cp -R ../tools ../templates ../locales ../schema ../rules ../VERSION "$kp/"
python3 -I - "$kp/locales/ru/pack.json" <<'PYF'
import json,sys; p=sys.argv[1]; d=json.load(open(p,encoding="utf-8"))
d["aliases"]["columns"]["icd.port"]["port.net"]=[d["aliases"]["columns"]["icd.port"]["port.function"][0]]
d["aliases"]["columns"]["icd.port"]["port.nope"]=["x"]; d["core"]=">=9.0"
json.dump(d,open(p,"w",encoding="utf-8"),ensure_ascii=False)
PYF
expect "packs: collision, unknown column and incompatible core range are reported; check-docs exits 2" "python3 -I -c 'import sys;sys.path.insert(0,sys.argv[1]);import docmodel as D;p=\" \".join(D.pack_problems(\"ru\"));assert \"names both\" in p and \"unknown column\" in p and \"core range\" in p' \"$kp/tools\" && (python3 -I \"$kp/tools/check-docs.py\" tests/fixture-ru > /dev/null; [ \$? -eq 2 ])"
rg="$tmp/rg"; cp -R tests/fixture-ru "$rg" && sed -i.bak 's/"document_locale": "ru"/"document_locale": "ru-RU"/' "$rg/.hadk/process.json"
expect "regional tag: ru-RU is accepted and reads documents with the ru pack" "python3 -I hadk.py doctor \"$rg\" | has 'anchored' && [ \$(field \"$rg\" document_locale) = ru-RU ] && (python3 -I check-docs.py \"$rg\" --gate A --target schematic --json; true) | python3 -I -c 'import json,sys;d=json.load(sys.stdin);assert any(r[\"rule\"]==\"icd.vision\" and r[\"status\"]==\"FAIL\" for r in d[\"results\"])'"
python3 -I hadk.py locale --workshop --documents ru --interaction ru --reason "workshop speaks Russian" --path "$ws" > /dev/null
expect "locale --workshop: projects without their own setting inherit the workspace default" "[ \$(field \"$ws/P1\" interaction_locale) = ru ] && grep -q '\"document_locale\": \"ru\"' \"$ws/.hadk/workshop.json\""
expect "explanations: not set — detailed by default, shown in the session status" "[ \$(field \"$ws/P1\" explanations) = detailed ] && python3 -I hadk.py status \"$ws/P1\" | has 'explanations detailed — each decision: what it is, why'"
python3 -I hadk.py explanations brief --workshop --path "$ws" > /dev/null
expect "explanations --workshop: projects inherit the workspace default; schema 3 written" "[ \$(field \"$ws/P1\" explanations) = brief ] && grep -q '\"schema\": 3' \"$ws/.hadk/workshop.json\""
python3 -I hadk.py explanations detailed --path "$ws/P1" > /dev/null
expect "explanations: the project setting beats the workspace" "[ \$(field \"$ws/P1\" explanations) = detailed ] && python3 -I hadk.py json \"$ws/P1\" | has '\"explanations_source\": \"project\"'"
python3 -I hadk.py explanations inherit --path "$ws/P1" > /dev/null
expect "explanations inherit: the project drops its setting and takes the workspace default again" "[ \$(field \"$ws/P1\" explanations) = brief ] && ! grep -q explanations \"$ws/P1/.hadk/process.json\""
expect "init: prints the effective explanations and their source" "python3 -I hadk.py init \"$ws/P2\" | has 'explanations brief (workspace)'"
expect "explanations: an unknown style — refused by the CLI" "! python3 -I hadk.py explanations novice --path \"$ws/P1\" 2>/dev/null"
ex="$tmp/ex"; cp -R tests/fixture-en "$ex" && python3 -I -c 'import json,sys;p=sys.argv[1];d=json.load(open(p));d["explanations"]="brief";json.dump(d,open(p,"w"))' "$ex/.hadk/process.json"
expect "explanations under schema 2 — broken settings (the CLI always writes schema 3 with it)" "! python3 -I hadk.py json \"$ex\" > /dev/null 2>&1"
python3 -I -c 'import json,sys;p=sys.argv[1];d=json.load(open(p));d["schema"]=3;d["explanations"]="novice";json.dump(d,open(p,"w"))' "$ex/.hadk/process.json"
expect "explanations: a value outside the list in the file — broken settings" "! python3 -I hadk.py json \"$ex\" > /dev/null 2>&1"
expect "locale: a document language without a pack — refused" "! python3 -I hadk.py locale --documents xx --reason 'no pack' --path \"$mx\" 2>/dev/null"
expect "locales: adopted 2.0 without the field → documents ru; 3.0 without the field → en" "[ \$(field \"$tmp/fx\" document_locale) = ru ] && [ \$(field \"$tmp/new21\" document_locale) = en ]"
python3 -I hadk.py adopt --reason "moving to 3.0" --path "$tmp/fx" > /dev/null
expect "adopt to 3.0 keeps ru documents explicitly" "grep -q '\"document_locale\": \"ru\"' \"$tmp/fx/.hadk/process.json\" && [ \$(field \"$tmp/fx\" document_locale) = ru ]"
mkdir -p "$tmp/newru"
python3 -I hadk.py init "$tmp/newru" --scope pcb --documents ru --interaction ru > /dev/null
expect "init --documents ru: crosswalk and journal come in Russian, with anchors" "grep -q 'hadk:table=cross.map' \"$tmp/newru/.hadk/crosswalk.md\" && python3 -I hadk.py template vision.md --path \"$tmp/newru\" | has 'hadk:list=vision.counts' && ! cmp -s \"$tmp/newru/.hadk/crosswalk.md\" ../templates/crosswalk.md"
expect "init: an unknown document language — refused, nothing created" "mkdir -p \"$tmp/xx\" && ! python3 -I hadk.py init \"$tmp/xx\" --documents xx 2>/dev/null && [ ! -e \"$tmp/xx/.hadk\" ]"
expect "status: tells the agent the interaction language" "python3 -I hadk.py status \"$tmp/newru\" | has 'talk to the owner in ru'"
expect "templates: generated outputs are current, translations complete and not stale" "python3 -I gen-templates.py --check > /dev/null"
kc="$tmp/kitcopy"; mkdir -p "$kc" && cp -R ../tools ../templates ../locales ../schema ../rules ../VERSION "$kc/"
python3 -I - "$kc/templates/src/adr.md" <<'PY'
import sys; p=sys.argv[1]; s=open(p,encoding="utf-8").read(); open(p,"w",encoding="utf-8").write(s.replace("## Criteria","## Decision criteria"))
PY
expect "templates: a changed English block makes its translation stale" "(python3 -I \"$kc/tools/gen-templates.py\" --check; true) | has 'stale translation adr.h-criteria'"
printf '\nUnmarked prose line.\n' >> "$kc/templates/src/adr.md"
expect "templates: words outside a marked block → error" "(python3 -I \"$kc/tools/gen-templates.py\" --check; true) | has 'words outside a <!-- t:id --> block'"
expect "generated templates are fully anchored in every language" "python3 -I - <<'PY'
import os,sys
sys.path.insert(0,'.'); import docmodel as D
kinds={'vision.md':'vision','interfaces.md':'interfaces','requirements.md':'requirements','register.md':'register','architecture.md':'architecture','decisions.md':'decisions','evaluation-log.md':'evaluation','test-plan.md':'test-plan','as-built.md':'as-built','crosswalk.md':'crosswalk','candidates.md':'candidates','features.md':'features'}
for lang,base in [('en','../templates')]+[(l,'../locales/'+l+'/templates') for l in sorted(os.listdir('../locales')) if os.path.isdir('../locales/'+l+'/templates')]:
    v=D.vocab(lang)
    for f,k in kinds.items():
        c=D.stats(open(os.path.join(base,f),encoding='utf-8').read(),v,k)
        assert c and all(x.endswith('anchored') for x in c), (lang,f,c)
PY"

# ── kit integrity: documents, map, plugin, versions, language hygiene
kit="$(cd .. && pwd)"
expect "docs: no empty .md" "[ -z \"\$(find \"$kit\" -path \"$kit/.git\" -prune -o -name '*.md' -empty -print)\" ]"
sections=$(grep -c '^## [0-9][0-9]*\. ' "$kit/docs/process-map.md")
expect "docs: the map has §1–§12, each exactly once" "[ $sections -eq 12 ] && for n in \$(seq 1 12); do [ \$(grep -c \"^## \$n\\. \" \"$kit/docs/process-map.md\") -eq 1 ] || exit 1; done"
expect "docs: section IDs cited by skills exist" "for id in \$(grep -ohE 'map-[a-z]+|arch-[a-z]+' \"$kit\"/skills/*/SKILL.md \"$kit\"/agents/*.md | sort -u); do grep -q \"id=\\\"\$id\\\"\" \"$kit/docs/process-map.md\" \"$kit/docs/architecture.md\" || { echo missing \$id; exit 1; }; done"
expect "plugin: manifest, marketplace, hooks — valid JSON; VERSION = plugin = registry = README badge = CHANGELOG section" "python3 -I -c '
import json,sys; k=sys.argv[1]
p=json.load(open(k+\"/.claude-plugin/plugin.json\")); m=json.load(open(k+\"/.claude-plugin/marketplace.json\")); json.load(open(k+\"/hooks/hooks.json\"))
r=json.load(open(k+\"/rules/registry.json\")); v=open(k+\"/VERSION\").read().strip()
assert p[\"name\"]==\"hw\" and m[\"plugins\"][0][\"name\"]==\"hw\" and p[\"version\"]==v==r[\"version\"]==m[\"plugins\"][0][\"version\"], (p[\"version\"],v,r[\"version\"])
assert \"badge/version-\"+v+\"-\" in open(k+\"/README.md\").read(), \"README version badge != VERSION\"
import re; assert re.search(r\"^## \"+re.escape(v)+r\" — \\d{4}-\\d{2}-\\d{2}\",open(k+\"/CHANGELOG.md\").read(),re.M), \"no dated CHANGELOG section for VERSION\"
' \"$kit\""
expect "plugin: every skill and agent has name/description" "for f in \"$kit\"/skills/*/SKILL.md \"$kit\"/agents/*.md; do head -5 \"\$f\" | has '^name:' && head -5 \"\$f\" | has '^description:' || exit 1; done"
expect "docs: rule IDs in the JSON example of architecture.md exist in the registry" "python3 -I tests/check_doc_ids.py \"$kit\""
expect "registry: unique ASCII IDs, groups exist, compat refers to existing IDs, new fields consistent" "python3 -I -c '
import json,re,sys; k=sys.argv[1]; r=json.load(open(k+\"/rules/registry.json\"))[\"rules\"]; ids=[x[\"id\"] for x in r]
assert len(ids)==len(set(ids)) and all(re.fullmatch(r\"[a-z0-9.\\-]+\",i) for i in ids); g={x[\"id\"] for x in r if x[\"kind\"]==\"group\"}
assert all(x[\"id\"].split(\".\")[0] in g for x in r if x[\"kind\"]!=\"group\")
c=json.load(open(k+\"/rules/compat.json\"))[\"ids\"]
assert all(set(e)>={\"status\",\"since\",\"reason\"} and e[\"status\"] in (\"renamed\",\"removed\") for e in c.values())
assert all(e[\"replacement\"] in ids for e in c.values() if e[\"status\"]==\"renamed\")
sys.path.insert(0,k+\"/tools\"); import rules as R
for x in r:
    if x[\"kind\"]==\"group\": continue
    assert x[\"default\"] in x[\"modes\"], x[\"id\"]
    a=x.get(\"applies_to\")
    assert a is None or (set(a)=={\"any\"} and a[\"any\"] and set(a[\"any\"])<=set(R.SCOPES)), x[\"id\"]
    assert (\"deprecated_since\" in x)==(\"replaced_by\" in x) and x.get(\"replaced_by\",ids[0]) in ids, x[\"id\"]
' \"$kit\""
expect "schema: table, column, list and key IDs are ASCII and unique" "python3 -I -c '
import json,re,sys; s=json.load(open(sys.argv[1]+\"/schema/documents.json\")); ok=lambda i: re.fullmatch(r\"[a-z0-9.\\-]+\",i)
cols=[c for t in s[\"tables\"].values() for c in t[\"columns\"]]
assert all(ok(i) for i in list(s[\"tables\"])+cols+list(s[\"lists\"])) and len(cols)==len(set(cols)), \"ids\"
' \"$kit\""
expect "validators: every rule ID and message ID used exists" "python3 -I -c '
import json,re,sys; k=sys.argv[1]; ids={x[\"id\"] for x in json.load(open(k+\"/rules/registry.json\"))[\"rules\"]}
msgs=set(json.load(open(k+\"/locales/en/messages.json\"))[\"messages\"])
src=open(k+\"/tools/check-docs.py\").read(); used=set(re.findall(r\"res\\(\\\"([a-z0-9.-]+)\\\"\",src))
used|={\"audit.\"+a for a in re.findall(r\"\\(\\\"(consistency|footprints|polarity|testpoints|connectors|pairs)\\\",\",open(k+\"/tools/easyeda/audit.py\").read())}
used|={\"icd.port\",\"icd.ctrl\",\"icd.ind\",\"icd.svc\",\"icd.if\"}
assert not used-ids, used-ids
code=src+open(k+\"/tools/easyeda/audit.py\").read()+open(k+\"/tools/manifest.py\").read()
m=set(re.findall(r\"\\\"(?:FAIL|MISSING|PASS|N/A)\\\",\\s*\\\"([a-z0-9.-]+)\\\"\",code))|set(re.findall(r\"\\(\\\"([a-z]+\\.[a-z0-9-]+)\\\",\\s*\\{\",code))
assert len(m)>60 and not m-msgs, sorted(m-msgs)
' \"$kit\""
lg="$tmp/lg"; cp -R tests/fixture-ru-adr "$lg"
python3 -I check-docs.py "$lg" --freeze-adr > /dev/null
expect "ADR in Russian after switching documents to en: status and superseded-by still recognized" "(python3 -I check-docs.py \"$lg\" --json; true) | python3 -I -c 'import json,sys;r=[x for x in json.load(sys.stdin)[\"results\"] if x[\"rule\"]==\"adr.frozen\"];assert r and all(x[\"status\"]==\"PASS\" for x in r),r'"
expect "fill: the English placeholder works in any language" "python3 -I -c 'import sys;sys.path.insert(0,\".\");import hadk;assert hadk.fill(\"x <project> y\",\"ru\",\"P\")==\"x P y\"'"
expect "gates: menu options follow scope and layer (analog: no lock/fw/platform-only targets; mcu: lock, fw)" "python3 -I hadk.py gates tests/fixture-en --json | python3 -I -c 'import json,sys;i=[o[\"id\"] for o in json.load(sys.stdin)];assert \"B/pcb\" in i and \"B/lock\" not in i and \"B/fw\" not in i and \"A/platform\" not in i and \"E/release\" not in i,i' && python3 -I hadk.py gates tests/fixture-21 --json | python3 -I -c 'import json,sys;i=[o[\"id\"] for o in json.load(sys.stdin)];assert {\"A/platform\",\"B/lock\",\"B/fw\"}<=set(i),i'"
expect "gates: menu table — exact sets by scope and layer, C/D without a target, hint is advisory, aligned with check-docs" "python3 -I - <<'PY'
import importlib.util,json,os,subprocess,sys,tempfile,shutil
sys.path.insert(0,'.'); import hadk, rules as R
spec=importlib.util.spec_from_file_location('cd','check-docs.py'); cd=importlib.util.module_from_spec(spec); spec.loader.exec_module(cd)
for g,t,*_ in hadk.GATE_MENU: assert (t is None and cd.GATE_TARGETS[g]==()) or t in cd.GATE_TARGETS[g], (g,t)
def ids(scope,layer=1,adopted='3.0',rules=None):
    d=tempfile.mkdtemp(); os.makedirs(d+'/.hadk')
    cfg={'schema':2,'adopted':adopted,'layer':layer,'rules':rules or {}}
    if scope: cfg['scope']=scope
    json.dump(cfg,open(d+'/.hadk/process.json','w')); o=hadk.gate_options(R.effective(d)); shutil.rmtree(d); return o
I=lambda o:[x['id'] for x in o]
assert I(ids(['pcb','enclosure']))==['A/schematic','B/pcb','B/panel','B/case','C','D']
assert I(ids(['algorithm']))==['A/platform','B/fw','D']  # no own board: no A/schematic, no C
assert I(ids(['mechanical']))==['B/case','D']
assert 'E/release' in I(ids(['pcb'],layer=2))
assert [x['mode'] for x in ids(['pcb'],rules={'gate.b':{'mode':'relax','reason':'one review'}}) if x['id']=='B/pcb']==['relax']
assert 'D' not in I(ids(['pcb'],rules={'gate.d':{'mode':'off','reason':'no prototype gate'}}))
o=[x for x in ids(['mcu'],adopted='2.0') if x['id']=='A/platform'][0]; assert o['advisory'] and o['mode']=='hint'
c=[x for x in ids(['pcb']) if x['id']=='C'][0]; assert c['check_docs_args']==['--gate','C']
assert o['check_docs_args']==['--gate','A','--target','platform','--advisory']
r=subprocess.run([sys.executable,'-I','check-docs.py','tests/fixture-en']+[x for x in ids(['pcb']) if x['id']=='A/schematic'][0]['check_docs_args'],capture_output=True,text=True)
assert r.returncode in (0,1) and 'gate A/schematic' in r.stdout, r.stdout[:300]
PY"
expect "language hygiene: Cyrillic only in locales/ru and legacy fixtures" "python3 -I - \"$kit\" <<'PY'
import os,re,sys
k=sys.argv[1]; allow=('locales/ru/','tools/tests/fixture/','tools/tests/fixture-vision/','tools/tests/fixture-21/','tools/tests/fixture-21-pass/','tools/tests/fixture-ru/','tools/tests/fixture-mixed/','tools/tests/fixture-ru-adr/')
bad=[]
for root,dirs,files in os.walk(k):
    dirs[:]=[d for d in dirs if d not in ('.git','__pycache__')]
    for f in files:
        p=os.path.relpath(os.path.join(root,f),k)
        if p.startswith(allow) or f=='.DS_Store': continue
        s=p if f.endswith('.png') else p+open(os.path.join(root,f),encoding='utf-8',errors='ignore').read()  # images: the name only
        if re.search('['+chr(0x400)+'-'+chr(0x52F)+']|'+chr(92)*2+'u0(4[0-9a-fA-F]|5[0-2])[0-9a-fA-F]',s): bad.append(p)
assert not bad, bad
PY"
exit $fail
