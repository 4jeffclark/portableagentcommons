# PAC Manager library

Shared Python helpers for `validate` and `reindex`.

```bash
cd assets/pac-lib
PYTHONPATH=. python3 -m pac_lib.cli validate PATH
PYTHONPATH=. python3 -m unittest discover -s tests
```

Tests live in `tests/`. The synthetic units and deliberately broken variants are stored in `tests/fixtures.json`; tests write them to a temporary folder.
