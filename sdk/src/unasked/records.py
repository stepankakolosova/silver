"""Rule 3.1: the recorded basis, retrievable by the user."""
from __future__ import annotations

import json
import os
import threading
from dataclasses import asdict
from typing import Dict, List, Optional

from .model import InterventionRecord, StoreUnavailable


class RecordStore:
    """Holds decision records for the user to inspect.

    Retention is an SDK convention (default 30 days, set in Settings). Records
    older than that are dropped. The user can delete any or all of them. The
    store exposes nothing that announces itself: reading it is something the
    user does on their own initiative (2.5, 2.8).
    """

    def __init__(self, path: Optional[str] = None) -> None:
        self._lock = threading.Lock()
        self._path = path
        self._records: Dict[str, InterventionRecord] = {}
        self.available = True
        if path and os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    for line in f:
                        if line.strip():
                            r = InterventionRecord(**json.loads(line))
                            self._records[r.intervention_id] = r
            except Exception as exc:
                self.available = False
                raise StoreUnavailable(str(exc))

    def _flush(self) -> None:
        if not self._path:
            return
        tmp = self._path + ".tmp"
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                for r in self._records.values():
                    f.write(json.dumps(asdict(r), ensure_ascii=False) + "\n")
            os.replace(tmp, self._path)
        except Exception as exc:
            raise StoreUnavailable(str(exc))

    def check_available(self) -> None:
        if not self.available:
            raise StoreUnavailable("record store unavailable")

    def write(self, record: InterventionRecord) -> None:
        with self._lock:
            self.check_available()
            self._records[record.intervention_id] = record
            self._flush()

    def has(self, intervention_id: str) -> bool:
        with self._lock:
            self.check_available()
            return intervention_id in self._records

    # ---- user side ---------------------------------------------------
    def list_for_user(self, now: float, retention_s: float) -> List[InterventionRecord]:
        with self._lock:
            self.check_available()
            cutoff = now - retention_s
            stale = [k for k, r in self._records.items() if r.created_at < cutoff]
            for k in stale:
                del self._records[k]
            if stale:
                self._flush()
            return sorted(self._records.values(), key=lambda r: r.created_at)

    def delete(self, intervention_id: str) -> None:
        with self._lock:
            self.check_available()
            if self._records.pop(intervention_id, None) is not None:
                self._flush()

    def delete_all(self) -> None:
        with self._lock:
            self.check_available()
            self._records.clear()
            self._flush()
