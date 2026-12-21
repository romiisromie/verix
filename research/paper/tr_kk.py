"""Казахская версия стендов: VX_LANG=kk подставляет переводы из i18n_kk.json.
VX_DUMP=1 дописывает все встреченные строки в strings_dump.json (чтобы перевести их)."""
import json, os
from pathlib import Path

HERE = Path(__file__).parent
LANG = os.environ.get("VX_LANG", "ru")
_DICT = HERE / "i18n_kk.json"
KK = json.loads(_DICT.read_text(encoding="utf-8")) if LANG == "kk" and _DICT.exists() else {}
_SEEN = []
_VALUES = {" ".join(v.split()) for v in KK.values()}
MISSING = []


def tr(s):
    if not isinstance(s, str):
        return s
    if os.environ.get("VX_DUMP") and s.strip() and s not in _SEEN:
        _SEEN.append(s)
    if LANG != "kk":
        return s
    if s in KK:
        return KK[s]
    flat = " ".join(s.split())
    if s.strip() and flat not in _VALUES and any("а" <= ch.lower() <= "я" for ch in s):
        MISSING.append(s)
    return s


def finish():
    if os.environ.get("VX_DUMP"):
        p = HERE / "out" / "strings_dump.json"
        old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
        p.write_text(json.dumps(old + [s for s in _SEEN if s not in old], ensure_ascii=False, indent=1), encoding="utf-8")
    if MISSING:
        print("НЕТ ПЕРЕВОДА:", len(MISSING))
        for m in MISSING[:20]:
            print("  ", m[:90].replace("\n", " "))
