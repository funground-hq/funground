# Locked environments (S-488)

One virtual environment per library on the maintainer's machine, each made from a hash-locked file kept here, so a
library's own tests run locally before a merge ask. funground-circuits and funground-physics keep their own `locks/`.
CI does not use these files; it installs with `-c tests/constraints.txt`.

| Environment | Folder | Lock | Its tests |
|---|---|---|---|
| core | `.venv` | `core.lock.txt` | `tests/` (the full suite is CI's) |
| solid | `solid/.venv` | `solid.lock.txt` | `solid/tests tests/test_solid_examples.py tests/test_solid_ladder.py` |
| integrated | `.venv-all` | `all.lock.txt` | `locks/check_all.py`, `tests/test_solid_ladder.py`, circuits' `tests/test_case.py tests/test_ladder.py` |

All are for Python 3.14 on Windows x86_64 (D-234).

## Make an environment

From the repository's folder, with Python 3.14's own `python.exe` (not another venv's), for example solid:

```
python -m venv solid\.venv
solid\.venv\Scripts\python.exe -m pip install --require-hashes --only-binary :all: --no-deps -r locks\solid.lock.txt
solid\.venv\Scripts\python.exe -m pip install --no-deps -e . -e solid
solid\.venv\Scripts\python.exe -m pip check
```

The lock holds every third-party package with its hashes: pip refuses a file whose hash differs, installs only
wheels (nothing is built or run at install), and adds nothing the lock does not name. The libraries themselves come
from their checkouts, editable, with `--no-deps`.

The integrated one also needs `--find-links %APPDATA%\funground\tools\wheels` on the first install (funground-circuits-repath
is not on PyPI; its wheel comes from funground-circuits' wheels workflow run on `main`, D-235), and its second install
names every checkout: `-e . -e solid -e ..\funground-circuits -e ..\funground-physics`.

## Remake a lock

Edit the `.in` file, then from `locks\`:

```
uv pip compile solid.in --generate-hashes --no-build --python-version 3.14 --python-platform x86_64-pc-windows-msvc --no-emit-package funground --no-emit-package funground-solid -o solid.lock.txt
```

`--no-build` resolves from wheels only and installs nothing, so the new lock can be read before anything is installed
(the pre-install check: origin, age, yanked, what it runs). `all.in` also needs `--find-links %APPDATA%\funground\tools\wheels`.
Add `--system-certs` if uv cannot verify PyPI's certificate on this connection.

The core lock is what a fresh core environment gets. The existing `.venv` was not remade from it (it is the machine's
main Python) and differs in three test helpers: iniconfig 2.3.0, packaging 26.3, pluggy 1.6.0 there; 2.3.1, 26.4,
1.7.0 here.
