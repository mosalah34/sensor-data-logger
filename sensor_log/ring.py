from __future__ import annotations


class RingBuffer:
    """Fixed-capacity buffer that overwrites the oldest item when full.

    Memory use never grows, which is the property you want on a device.
    """

    def __init__(self, capacity: int):
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self._buf = [None] * capacity
        self._start = 0
        self._len = 0

    @property
    def capacity(self):
        return len(self._buf)

    def __len__(self):
        return self._len

    def append(self, item):
        cap = len(self._buf)
        if self._len < cap:
            self._buf[(self._start + self._len) % cap] = item
            self._len += 1
        else:
            self._buf[self._start] = item
            self._start = (self._start + 1) % cap

    def items(self):
        """Oldest first."""
        cap = len(self._buf)
        return [self._buf[(self._start + i) % cap] for i in range(self._len)]

    def latest(self, n=1):
        return self.items()[-n:] if n > 0 else []

    def clear(self):
        self._start = self._len = 0
