"""Export audit for the film modules (audit run 2026-12-09).

Generalises the film_pipeline-only ``test_all_public_functions_are_exported``
(2026-12-07) to every film module whose ``__all__`` is meant to be
exhaustive. Two rules, both load-bearing for ``from <module> import *``:

1. Every public function a module defines must be in its ``__all__``.
2. Every name in ``__all__`` must resolve to a real attribute, and the
   star-import itself must run without error.

Caught by this audit 2026-12-09: ``from film_pipeline import *`` raised
``AttributeError: module 'film_pipeline' has no attribute 'LAUNCH_PACKS'``
(the packs table only existed as private ``_LAUNCH_PACKS``), and 48 live
public functions across film_check (13), film_character (24),
film_typography (7), film_camera (2) and beat_sync (2) were missing from
``__all__``, so a star-import silently dropped them. All fixed in the
same audit; this file pins the fix.

Excluded by design:
- whiteboard_doodle has no ``__all__`` at all, so star-import already
  exposes every public name; there is nothing to pin.
- pen_director curates its ``__all__`` to entry points only (direct,
  critique, ...); its 50 check_* validators are dispatch-table internals
  reached through _PROMPT_CHECKS, not public API.

Run: python3 test_film_exports.py
"""
import importlib
import inspect
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Modules whose __all__ is meant to be exhaustive.
MODULES = (
    "film_pipeline",
    "film_check",
    "film_audio",
    "film_character",
    "film_camera",
    "film_lighting",
    "film_composite",
    "film_export",
    "film_typography",
    "beat_sync",
)


def _public_functions(module):
    """Own-module public functions: what the module actually offers."""
    return {name for name, obj in vars(module).items()
            if inspect.isfunction(obj) and not name.startswith("_")
            and obj.__module__ == module.__name__}


def test_all_film_modules_export_their_public_functions():
    """Every public function in each film module is in its __all__."""
    problems = {}
    for name in MODULES:
        module = importlib.import_module(name)
        missing = sorted(_public_functions(module) - set(module.__all__))
        if missing:
            problems[name] = missing
    assert not problems, problems


def test_all_exported_names_resolve_and_star_import_works():
    """Every __all__ entry is a real attribute; star-import runs clean."""
    problems = {}
    for name in MODULES:
        module = importlib.import_module(name)
        stale = sorted(n for n in module.__all__ if not hasattr(module, n))
        namespace = {}
        error = None
        try:
            exec("from %s import *" % name, namespace)
        except Exception as exc:  # noqa: BLE001 - the failure is the finding
            error = "%s: %s" % (type(exc).__name__, exc)
        unexposed = sorted(n for n in _public_functions(module)
                           if n not in namespace)
        if stale or error or unexposed:
            problems[name] = {"stale": stale, "error": error,
                              "unexposed": unexposed}
    assert not problems, problems


if __name__ == "__main__":
    import traceback
    names = [n for n in sorted(dir()) if n.startswith("test_")]
    failed = 0
    for name in names:
        try:
            globals()[name]()
            print(f"PASS {name}")
        except Exception:
            failed += 1
            print(f"FAIL {name}")
            traceback.print_exc()
    print(f"{len(names) - failed}/{len(names)} passed")
    raise SystemExit(1 if failed else 0)
