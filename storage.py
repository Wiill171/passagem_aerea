import json
import os
import tempfile
from pathlib import Path
from typing import List, Dict
from datetime import datetime

DATA_FILE = Path(__file__).parent / "data.json"

DEFAULT = {"filters": {}, "targets": []}


def _ensure_data_file():
    if not DATA_FILE.exists():
        save_data(DEFAULT)
        try:
            # tentar aplicar permissões restritas
            os.chmod(DATA_FILE, 0o600)
        except Exception:
            pass


def load_data() -> Dict:
    _ensure_data_file()
    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        save_data(DEFAULT)
        return DEFAULT


def save_data(data: Dict):
    # grava de forma atômica em arquivo temporário e move
    dirpath = DATA_FILE.parent
    dirpath.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(dirpath))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, DATA_FILE)
        try:
            os.chmod(DATA_FILE, 0o600)
        except Exception:
            pass
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except Exception:
                pass


def _validate_location(code: str) -> bool:
    return isinstance(code, str) and 2 <= len(code) <= 4 and code.isalnum()


def _validate_date(d: str) -> bool:
    try:
        datetime.strptime(d, "%Y-%m-%d")
        return True
    except Exception:
        return False


def add_target(origin: str, dest: str, date: str, target_price: int) -> Dict:
    if not _validate_location(origin):
        raise ValueError("Origin inválido")
    if not _validate_location(dest):
        raise ValueError("Dest inválido")
    if not _validate_date(date):
        raise ValueError("Date inválida — use YYYY-MM-DD")
    price = int(target_price)
    if price <= 0:
        raise ValueError("target_price deve ser maior que 0")

    data = load_data()
    target = {
        "id": len(data.get("targets", [])) + 1,
        "origin": origin.upper(),
        "dest": dest.upper(),
        "date": date,
        "target_price": price,
    }
    data.setdefault("targets", []).append(target)
    save_data(data)
    return target


def list_targets() -> List[Dict]:
    return load_data().get("targets", [])


def set_filters(min_price=None, max_price=None):
    if min_price is not None:
        min_price = int(min_price)
        if min_price < 0:
            raise ValueError("min_price deve ser >= 0")
    if max_price is not None:
        max_price = int(max_price)
        if max_price <= 0:
            raise ValueError("max_price deve ser > 0")
    data = load_data()
    data["filters"] = {"min_price": min_price, "max_price": max_price}
    save_data(data)
    return data["filters"]


def get_filters():
    return load_data().get("filters", {})
