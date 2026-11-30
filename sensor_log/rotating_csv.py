from __future__ import annotations

import csv
import os


class RotatingCsvLogger:
    """Appends rows to `<base>.csv`; when it passes `max_rows`, rotates to `<base>.1.csv`, `.2.csv` ...

    Keeps at most `keep` old files, so disk use is bounded.
    """

    def __init__(self, base_path, header, max_rows=1000, keep=3):
        if max_rows < 1 or keep < 0:
            raise ValueError("max_rows must be >= 1 and keep >= 0")
        self.base, self.header, self.max_rows, self.keep = base_path, list(header), max_rows, keep
        self._rows = 0
        if os.path.exists(self._path()):
            with open(self._path(), newline="") as f:
                self._rows = max(0, sum(1 for _ in f) - 1)
        else:
            self._write_header()

    def _path(self, n=None):
        return f"{self.base}.csv" if n is None else f"{self.base}.{n}.csv"

    def _write_header(self):
        with open(self._path(), "w", newline="") as f:
            csv.writer(f).writerow(self.header)

    def log(self, row):
        if len(row) != len(self.header):
            raise ValueError("row length does not match header")
        if self._rows >= self.max_rows:
            self._rotate()
        with open(self._path(), "a", newline="") as f:
            csv.writer(f).writerow(row)
        self._rows += 1

    def _rotate(self):
        if self.keep == 0:
            os.remove(self._path())
        else:
            oldest = self._path(self.keep)
            if os.path.exists(oldest):
                os.remove(oldest)
            for n in range(self.keep - 1, 0, -1):
                if os.path.exists(self._path(n)):
                    os.rename(self._path(n), self._path(n + 1))
            os.rename(self._path(), self._path(1))
        self._write_header()
        self._rows = 0
