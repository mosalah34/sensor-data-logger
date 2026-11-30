# sensor-data-logger

Dependency-free Python building blocks for logging sensor data with bounded memory and disk use.

| Piece | What it does |
|---|---|
| `RingBuffer(capacity)` | Fixed-size buffer that overwrites the oldest item. Memory never grows. |
| `RotatingCsvLogger(base, header, max_rows, keep)` | Appends rows to `base.csv`, rotates to `base.1.csv`, `base.2.csv` and so on, and deletes anything older than `keep` files. Resumes the row count after a restart. |
| `downsample_minmax(values, buckets)` | Shrinks a long series for plotting while keeping each bucket's min and max, so spikes survive. |

## Example

```python
from sensor_log import RingBuffer, RotatingCsvLogger, downsample_minmax

recent = RingBuffer(600)                       # last 600 readings in memory
log = RotatingCsvLogger("temperature", ["t", "celsius"], max_rows=10_000, keep=5)

for t, value in readings:                      # your own source of readings
    recent.append(value)
    log.log([t, value])

points = downsample_minmax(recent.items(), buckets=100)   # at most 200 points to plot
```

## Tests

```bash
pip install pytest
pytest
```

Tests cover wrap-around, rotation order and retention, restart resume, bad input, and that a single spike survives downsampling. They use temporary files and made-up numbers only.

## Limits

- Plain Python for a PC, Raspberry Pi or gateway. On an ESP32 you would port the ring buffer to MicroPython or C.
- The CSV logger reopens the file for each row: simple and crash-friendly, not the fastest.
- Single writer only. Not safe for several processes writing the same log.
- Not tested on real hardware.
