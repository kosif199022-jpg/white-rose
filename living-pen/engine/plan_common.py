"""Shared plan-validator helpers for the Living Pen skill-cluster modules.

Audit run 2026-12-08 (dev-10min, audit #6 of 6): the ``*_v2*.py`` cluster
modules (accounting_v21, agents_v22, ...) each carried byte-identical
private copies of these four validators -- 30 identical ``_no_extra``,
34 identical ``_int``, 23 identical ``_bool`` and 29 identical
``_choice`` (verified by AST source-segment hash). They now live here
once, and the cluster modules import them instead of redefining them.

Files whose local copy differed from the canonical body keep their own
definition and do NOT import that name from here. ``_num``, ``_pack``,
``_str``, ``_list``, ``_dict`` and ``_text`` were NOT merged: their
bodies vary per module (15, 7, 16, 12, 12 and 11 distinct bodies), so
each module keeps its own.

The helpers are pure functions with no module state; importing this
module has no side effects and creates no import cycle (stdlib only,
in fact no imports at all).
"""


def _no_extra(extra):
    if extra:
        raise ValueError('unknown parameter(s): ' + ', '.join(sorted(map(str, extra))))


def _int(value, low, high, name):
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ValueError(f'{name} must be an integer from {low} to {high}')
    return value


def _bool(value, name):
    if not isinstance(value, bool):
        raise ValueError(f'{name} must be true or false')
    return value


def _choice(value, options, name):
    if not isinstance(value, str) or value not in options:
        raise ValueError(f'{name} must be one of {sorted(options)}')
    return value
