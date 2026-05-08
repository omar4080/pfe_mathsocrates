from __future__ import annotations

import os
from pathlib import Path


def load_dotenv(path: str | os.PathLike[str] = ".env", *, override: bool = False) -> bool:
    """
    Mini chargeur .env (sans dépendance).
    - supporte: KEY=VALUE, lignes vides, commentaires '#'
    - n'écrase pas les variables existantes sauf override=True
    """
    p = Path(path)
    if not p.exists():
        return False

    for raw in p.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if not k:
            continue
        if not override and k in os.environ:
            continue
        os.environ[k] = v

    return True

