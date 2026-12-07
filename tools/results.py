"""Validator result contract v3 (docs/architecture.md, "Validators").

A result is (rule_id, subject, status, message_id, params):
  rule_id     — an ID from rules/registry.json;
  subject     — what the result is about (`PORT/PORT-03`, `D2.1`, `docs/adr/0001-x.md`);
  status      — PASS | FAIL | MISSING | N/A;
  message_id  — a key of locales/en/messages.json ("" for a bare PASS);
  params      — JSON-typed values for the message placeholders, exactly the placeholder set.

English text is a rendering of message_id + params; agents translate the explanation for the user and keep IDs
and parameters as they are. Python 3.9+, standard library only.
"""

import json
import os
import string

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUSES = ("PASS", "FAIL", "MISSING", "N/A")
_CAT = None


class ContractError(Exception):
    """A result outside the contract (unknown rule, status, message or parameters) — a tool bug."""


def catalog():
    global _CAT
    if _CAT is None:
        with open(os.path.join(KIT, "locales", "en", "messages.json"), encoding="utf-8") as fh:
            _CAT = json.load(fh)["messages"]
    return _CAT


def placeholders(text):
    return {f for _, f, _, _ in string.Formatter().parse(text) if f}


def _plain(v):
    if isinstance(v, (str, int, float, bool)) or v is None:
        return True
    if isinstance(v, list):
        return all(_plain(x) for x in v)
    return False


def check(result):
    """Raise ContractError unless the result follows the contract (rule IDs are checked by rules.apply)."""
    if not isinstance(result, tuple) or len(result) != 5:
        raise ContractError(f"result must be a 5-tuple: {result!r}")
    rule, subject, status, msg, params = result
    if status not in STATUSES:
        raise ContractError(f"{rule}/{subject}: status outside the contract: {status}")
    if not isinstance(params, dict) or not all(isinstance(k, str) and _plain(v) for k, v in params.items()):
        raise ContractError(f"{rule}/{subject}: params must be a JSON object of plain values")
    if msg == "":
        if params:
            raise ContractError(f"{rule}/{subject}: params without a message")
        return result
    cat = catalog()
    if msg not in cat:
        raise ContractError(f"{rule}/{subject}: unknown message {msg}")
    want = placeholders(cat[msg])
    if set(params) != want:
        raise ContractError(f"{rule}/{subject}: message {msg} needs {sorted(want)}, got {sorted(params)}")
    return result


def _fmt(v):
    return ", ".join(str(x) for x in v) if isinstance(v, list) else str(v)


def render(msg, params):
    """English text of a message."""
    if not msg:
        return ""
    return catalog()[msg].format(**{k: _fmt(v) for k, v in params.items()})


class Collector:
    """results.add(rule, subject, status, message_id="", **params) — checked on the spot."""

    def __init__(self):
        self.items = []

    def add(self, rule, subject, status, msg="", **params):
        self.items.append(check((rule, str(subject), status, msg, params)))

    def __iter__(self):
        return iter(self.items)

    def __len__(self):
        return len(self.items)
