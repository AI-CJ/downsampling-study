# What disappears when a line chart gets fewer points?

A chart can have low average error and still hide an event. This study measures
that tradeoff for three Python samplers and the cost of selecting their points.

## Fidelity

The fixed recording contains two segments of 101 irregularly spaced observations.
Both have flat regions and a gradual rise. One contains a one-row upward spike
and the other a one-row dip. Each method gets the same budget in each segment.
An event survives if its exact row is selected. To measure line shape, we join
retained points with straight lines and calculate root mean square error (RMSE)
at the original timestamps. Each observation counts equally. Sampling and
interpolation restart after the recording gap.

| Points per segment | Method | Events kept (of 2) | RMSE |
| ---: | --- | ---: | ---: |
| 10 | Uniform | 0 | 1.093 |
| 10 | MinMax | 2 | 3.069 |
| 10 | LTTB | 2 | 2.018 |
| 20 | Uniform | 1 | 1.503 |
| 20 | MinMax | 2 | 1.849 |
| 20 | LTTB | 2 | 1.260 |

Uniform picks rows at approximately equal index intervals. At ten points per
segment it skips both event rows. MinMax picks local extremes and LTTB picks
points by triangle area. Both preserve the spikes, but connecting a spike to a
distant neighbor spreads its apparent width. At twenty points per segment LTTB
has the smallest error of the three. The change in ranking illustrates why a
budget and a definition of loss belong with any comparison.

## Runtime and memory

The benchmark repeats the first segment's value pattern on an increasing time
axis, then truncates it to the requested row count. All methods returned 200
indices. On Linux x86_64 with Python 3.12.14, each method had one warm-up call
followed by nine timed calls using the monotonic performance counter. Input
construction and plotting are outside the measurements. A separate invocation
measures peak traced Python allocations, including the returned indices.

| Method | 10,000 rows (median ms) | Peak bytes | 100,000 rows (median ms) | Peak bytes |
| --- | ---: | ---: | ---: | ---: |
| Uniform | 0.010 | 7,908 | 0.010 | 8,068 |
| MinMax | 0.446 | 7,964 | 3.956 | 8,156 |
| LTTB | 2.857 | 8,484 | 28.911 | 8,676 |

Uniform computes each index from the input length and budget. MinMax scans the
buckets. LTTB also checks timestamp order and calculates triangle areas. Those
differences help explain why increasing input length at a fixed budget affected
the latter two methods more. These timings include each implementation's normal
input checks. Memory figures exclude the prebuilt input and interpreter
footprint. One runtime, a repeating signal and a fixed output budget limit
performance conclusions. These synthetic events also give no estimate of how
often real-world events would be missed.

## Reproduce

Run these commands from the repository root. Timings vary with hardware and
system load. Individual timing samples and allocation peaks from the reported
run are in [the benchmark results](results/benchmark.json).

```sh
python gap_study.py --per-segment 10
python gap_study.py --per-segment 20
python benchmark.py
```

For a chart intended to flag brief events, check event retention directly.
For a chart intended to show a trend, also inspect the reconstructed line
around each retained spike. The [offline viewer](README.md#explore-the-recording)
shows both lines at the same scale.
