# Time-series downsampling study

How easily can a brief event disappear from a line chart? This first experiment
compares a signal with the observations kept by uniform index sampling.

Run from the repository root with Python 3.9 or newer. The experiment uses the
standard library.

```sh
python spike_demo.py
python spike_demo.py --spike-index 50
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
