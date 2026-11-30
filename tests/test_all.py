import csv
import os
import pytest
from sensor_log import RingBuffer, RotatingCsvLogger, downsample_minmax


def test_ring_fills_then_overwrites_oldest():
    r = RingBuffer(3)
    for i in range(5):
        r.append(i)
    assert r.items() == [2, 3, 4] and len(r) == 3 and r.latest(2) == [3, 4]


def test_ring_partial_and_clear():
    r = RingBuffer(4)
    r.append("a")
    assert r.items() == ["a"]
    r.clear()
    assert r.items() == [] and len(r) == 0


def test_ring_bad_capacity():
    with pytest.raises(ValueError):
        RingBuffer(0)


def read(path):
    with open(path, newline="") as f:
        return list(csv.reader(f))


def test_csv_rotation_and_retention(tmp_path):
    base = str(tmp_path / "log")
    lg = RotatingCsvLogger(base, ["t", "v"], max_rows=2, keep=2)
    for i in range(9):
        lg.log([i, i * 10])
    assert read(base + ".csv") == [["t", "v"], ["8", "80"]]
    assert read(base + ".1.csv")[1:] == [["6", "60"], ["7", "70"]]
    assert read(base + ".2.csv")[1:] == [["4", "40"], ["5", "50"]]
    assert not os.path.exists(base + ".3.csv")


def test_csv_resumes_row_count(tmp_path):
    base = str(tmp_path / "log")
    a = RotatingCsvLogger(base, ["t"], max_rows=3, keep=1)
    a.log([1]); a.log([2])
    b = RotatingCsvLogger(base, ["t"], max_rows=3, keep=1)
    b.log([3]); b.log([4])
    assert read(base + ".1.csv")[1:] == [["1"], ["2"], ["3"]]
    assert read(base + ".csv")[1:] == [["4"]]


def test_csv_bad_row(tmp_path):
    lg = RotatingCsvLogger(str(tmp_path / "x"), ["a", "b"])
    with pytest.raises(ValueError):
        lg.log([1])


def test_downsample_keeps_spike():
    data = [1.0] * 1000
    data[437] = 99.0
    out = downsample_minmax(data, 10)
    assert len(out) <= 20 and 99.0 in out


def test_downsample_short_series_unchanged():
    assert downsample_minmax([1, 2, 3], 5) == [1, 2, 3]
