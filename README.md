# Time-series downsampling study

How easily can a brief event disappear from a line chart? Compare uniform, MinMax and LTTB sampling on known spikes and inspect the
effect of the point budget on the reconstructed line. Read the [study report](REPORT.md)
for measured fidelity, runtime, memory and limitations.

Run from the repository root with Python 3.9 or newer. The experiment uses the
standard library.

```sh
python spike_demo.py
python spike_demo.py --spike-index 50
python -m pip install -r requirements-viewer.txt
python -m unittest discover -s tests -v
```

The signal has 101 equally spaced observations, all zero except for a single
peak of 10. With a budget of 11 points, the sampler selects indices 0, 10,
20, through 100. At index 51 the peak disappears and the sampled maximum is
zero. At index 50 the peak survives at its original height. The two runs change
only the position of the event.

`uniform_indices` returns original row indices so each retained value stays
paired with its original timestamp. For budgets of at least two it includes both
endpoints and rounds intermediate positions down. A budget of one keeps the
first observation. A budget of zero returns an empty selection. Budgets above
the input length keep every observation.

Event retention here means the peak observation itself was selected. This
baseline spaces samples by row position. Irregular timestamps can produce
unequal time intervals between selected points.

## Compare bucket minima and maxima

```sh
python spike_demo.py --budget 10 --method uniform
python spike_demo.py --budget 10 --method minmax
```

Both methods select ten rows. Uniform sampling misses the spike at index 51.
MinMax keeps it at height 10. MinMax splits the interior rows into four
contiguous buckets of roughly equal size. Each contributes its lowest and
highest observation in their original time order. Ties go to the earliest
minimum and latest maximum so a flat bucket keeps both ends.

The budget is a ceiling. When reducing a series, MinMax reserves two endpoints
and spends the remaining slots in pairs. An odd budget can leave one slot
unused. Below four slots it uses uniform sampling. Supply finite numeric
values in observation order. Buckets are based on row counts.

Optional reference check (tested on Python 3.12):

```sh
python -m pip install numpy==2.3.5 tsdownsample==0.1.4.1
python check_minmax_reference.py
```

The check compares selected indices on 120 seeded signals with distinct values
and equal-width interior buckets. Both implementations receive the same bucket
boundaries. The reference processes just the interior because this study keeps
the endpoints separately. Unit tests cover the study's tie policy.

## Select points by triangle area

```sh
python spike_demo.py --method lttb --budget 10
```

Largest Triangle Three Buckets (LTTB) keeps both endpoints and divides the
interior observations into groups by row count. Earlier groups receive the
extra rows when the division is uneven. For each group it keeps the point
forming the largest triangle with the previously chosen point and the average
position of the next group. The final endpoint supplies the last lookahead.
Ties select the earliest row. Budgets below three use the uniform endpoint rule.

At ten points LTTB retains the spike at index 51. Triangle areas use the
actual timestamps. Supply finite values and strictly increasing times.
Split separate recording segments before sampling if a gap should break the line.

To repeat the optional reference comparison in a fresh Python 3.12 environment:

```sh
python -m pip install numpy==1.26.4 lttb==0.3.2
python check_lttb_reference.py
```

The script checks the exact selected observations on 40 seeded, irregularly
timed signals at four budgets each.

## Reconstruction across a recording gap

Run `python gap_study.py --per-segment 10` for a CSV comparison. Each of two
segments has 101 observations with repeating time steps of 1, 3 and 2. The first
ends at time 199 and the second starts at 500. Both have a ramp between two flat
regions. One has a single upward spike, the other a single downward spike.

The sampler gets the same point budget for each segment. An event counts as
retained when its original row is selected. To measure line shape, the study
connects adjacent selected points within each segment and reads the line's
height at each original timestamp. Root mean square error (RMSE) is the square
root of the mean squared difference from the recorded heights. All 202
observations have equal weight. The gap contributes no observations or errors.

| Method | Selected rows | Events retained | RMSE |
| --- | ---: | ---: | ---: |
| Uniform | 20 | 0 of 2 | 1.093 |
| MinMax | 20 | 2 of 2 | 3.069 |
| LTTB | 20 | 2 of 2 | 2.018 |

At this budget, a line through a retained spike can stretch the excursion across
several neighboring observations. Uniform sampling misses both spikes but has
the smallest average squared error on this recording. These results depend on
event positions, budget and the use of straight lines between selected points.


## Explore the recording

```sh
python -m pip install -r requirements-viewer.txt
python comparison.py comparison.html
```

Open `comparison.html` in a browser. It includes the data and Plotly, so it
works offline. Choose a point budget per segment from the dropdown. Click a
legend entry to hide or show a line. Drag across a spike to zoom, then
double-click the plot to restore the full recording. The shaded interval marks
the recording gap. Zoom changes the view while keeping the selected samples
fixed. The chart offers five preset budgets for the two example segments.

The test workflow also generates the same HTML file. From a successful Actions
run, download the recording-comparison artifact, unzip it and open the file.
