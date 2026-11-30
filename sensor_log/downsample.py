from __future__ import annotations


def downsample_minmax(values, buckets):
    """Reduce a long series to at most 2*buckets points, keeping each bucket's min and max.

    Plain averaging hides spikes; keeping min and max preserves them in a chart.
    Order inside a bucket follows the original order of the min and max samples.
    """
    if buckets < 1:
        raise ValueError("buckets must be >= 1")
    n = len(values)
    if n <= 2 * buckets:
        return list(values)
    out = []
    for b in range(buckets):
        lo, hi = b * n // buckets, (b + 1) * n // buckets
        seg = list(enumerate(values[lo:hi], start=lo))
        mn = min(seg, key=lambda p: p[1])
        mx = max(seg, key=lambda p: p[1])
        pts = {mn[0]: mn[1], mx[0]: mx[1]}
        out.extend(pts[i] for i in sorted(pts))
    return out
