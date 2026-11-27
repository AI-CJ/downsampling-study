"""Write an offline interactive comparison of the fixed recording."""
import argparse
from pathlib import Path

import plotly.graph_objects as go

from gap_study import example_recording
from sampling import sample_indices


BUDGETS = (4, 10, 20, 40, 101)
METHODS = ("uniform", "minmax", "lttb")


def coordinates(segments, method=None, budget=None):
    x, y = [], []
    for segment in segments:
        if x:
            x.append(None)
            y.append(None)
        indices = (range(len(segment.times)) if method is None else
                   sample_indices(method, segment.times, segment.values, budget))
        x.extend(segment.times[i] for i in indices)
        y.extend(segment.values[i] for i in indices)
    return x, y


def comparison_figure():
    segments = example_recording()
    original_x, original_y = coordinates(segments)
    fig = go.Figure(go.Scatter(
        x=original_x, y=original_y, name="Original", mode="lines",
        line=dict(color="#394858", width=4), connectgaps=False,
    ))
    for method, label, color, dash in zip(
        METHODS, ("Uniform", "MinMax", "LTTB"),
        ("#007876", "#a5431a", "#6644aa"), ("dash", "dot", "dashdot"),
    ):
        x, y = coordinates(segments, method, 10)
        fig.add_scatter(x=x, y=y, name=label, mode="lines+markers", connectgaps=False,
                        line=dict(color=color, dash=dash, width=2), marker=dict(size=5))

    buttons = []
    for budget in BUDGETS:
        series = [coordinates(segments, method, budget) for method in METHODS]
        buttons.append(dict(label=str(budget), method="restyle",
                            args=[{"x": [x for x, y in series], "y": [y for x, y in series]},
                                  [1, 2, 3]]))

    fig.update_layout(
        template="plotly_white", title="Downsampling a recording with a gap",
        font=dict(family="Arial, sans-serif", color="#23313b"),
        xaxis_title="Time", yaxis_title="Signal value", dragmode="zoom",
        margin=dict(l=66, r=24, t=150, b=80), legend=dict(orientation="h", y=-0.16),
        updatemenus=[dict(buttons=buttons, active=BUDGETS.index(10),
                          x=0, xanchor="left", y=1.04, yanchor="bottom")],
    )
    fig.add_annotation(text="Points per segment", xref="paper", yref="paper",
                       x=0, xshift=78, xanchor="left", y=1.04, yshift=9,
                       yanchor="bottom", showarrow=False)
    fig.add_vrect(x0=segments[0].times[-1], x1=segments[1].times[0],
                  fillcolor="#718090", opacity=0.08, line_width=0, layer="below")
    fig.update_xaxes(zeroline=False)
    return fig


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="destination HTML file")
    args = parser.parse_args()
    comparison_figure().write_html(args.output, include_plotlyjs=True,
                                   config={"displaylogo": False, "responsive": True})
