from __future__ import annotations

import itertools
import os
import re

import hist
import matplotlib.pyplot as plt
import numpy as np
import pytest
import uproot

os.environ["RUNNING_PYTEST"] = "true"

import mplhep as mh

# Import benchmark decorator from helpers
try:
    from .helpers import with_benchmark
except ImportError:
    # Fallback for direct execution
    from helpers import with_benchmark

"""
To test run:
pytest --mpl

When adding new tests, run:
pytest --mpl-generate-path=tests/baseline
"""

plt.switch_backend("Agg")


@with_benchmark
@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_simple():
    fig, ax = plt.subplots(figsize=(10, 10))
    h = [1, 3, 2]
    bins = [0, 1, 2, 3]
    mh.histplot(h, bins, yerr=True, label="X")
    ax.legend()
    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_simple_xerr():
    fig, ax = plt.subplots(figsize=(10, 10))
    h = np.array([1, 3, 2])
    bins = [0, 1, 2, 4]
    mh.histplot(h, bins, yerr=True, histtype="errorbar")
    mh.histplot(h * 2, bins, yerr=True, histtype="errorbar", xerr=0.1)
    mh.histplot(h * 3, bins, yerr=True, histtype="errorbar", xerr=True)
    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_simple2d():
    fig, ax = plt.subplots()
    h = [[1, 3, 2], [1, 3, 2]]
    mh.hist2dplot(h)
    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_log():
    fig, axs = plt.subplots(2, 2, figsize=(10, 10))
    for ax in axs[0]:
        mh.histplot([1, 2, 3, 2], range(5), ax=ax)
    ax.semilogy()
    for ax in axs[1]:
        mh.histplot([1, 2, 3, 2], range(5), ax=ax, edges=False)
    ax.semilogy()
    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_onebin_hist():
    fig, axs = plt.subplots()
    h = hist.Hist(hist.axis.Regular(1, 0, 1))
    h.fill([-1, 0.5])
    mh.histplot(h, ax=axs)
    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_histplot():
    np.random.seed(0)
    h, bins = np.histogram(np.random.normal(10, 3, 400), bins=10)

    fig, axs = plt.subplots(2, 2, sharex=True, sharey=True, figsize=(10, 10))
    axs = axs.flatten()

    axs[0].set_title("Default", fontsize=18)
    mh.histplot(h, bins, ax=axs[0])

    axs[1].set_title("Plot No Edges", fontsize=18)
    mh.histplot(h, bins, edges=False, ax=axs[1])

    axs[2].set_title("Plot Errorbars", fontsize=18)
    mh.histplot(h, bins, yerr=np.sqrt(h), ax=axs[2])

    axs[3].set_title("Filled Histogram", fontsize=18)
    mh.histplot(h, bins, histtype="fill", ax=axs[3])

    fig.subplots_adjust(hspace=0.1, wspace=0.1)
    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_histplot_density():
    np.random.seed(0)
    h, bins = np.histogram(np.random.normal(10, 3, 400), bins=10)

    fig, axs = plt.subplots(2, 2, sharex=True, sharey=True, figsize=(10, 10))
    axs = axs.flatten()

    axs[0].set_title("Default", fontsize=18)
    mh.histplot(h, bins, ax=axs[0], density=True)

    axs[1].set_title("Plot No Edges", fontsize=18)
    mh.histplot(h, bins, edges=False, ax=axs[1], density=True)

    axs[2].set_title("Plot Errorbars", fontsize=18)
    mh.histplot(h, bins, yerr=np.sqrt(h), ax=axs[2], density=True)

    axs[3].set_title("Filled Histogram", fontsize=18)
    mh.histplot(h, bins, histtype="fill", ax=axs[3], density=True)

    fig.subplots_adjust(hspace=0.1, wspace=0.1)
    return fig


@pytest.mark.mpl_image_compare(style="default")
def test_histplot_flow():
    np.random.seed(0)
    h = hist.new.Reg(20, 5, 15, name="x").Weight()
    h.fill(np.random.normal(10, 3, 400))
    fig, axs = plt.subplots(2, 2, sharey=True, figsize=(10, 10))
    axs = axs.flatten()

    mh.histplot(h, ax=axs[0], flow="hint")
    mh.histplot(h, ax=axs[1], flow="show")
    mh.histplot(h, ax=axs[2], flow="sum")
    mh.histplot(h, ax=axs[3], flow=None)

    axs[0].set_title("Default(hint)", fontsize=18)
    axs[1].set_title("Show", fontsize=18)
    axs[2].set_title("Sum", fontsize=18)
    axs[3].set_title("None", fontsize=18)
    return fig


@pytest.mark.parametrize("variances", [True, False], ids=["variances", "no_variances"])
@pytest.mark.mpl_image_compare(style="default")
def test_histplot_hist_flow(variances):
    np.random.seed(0)
    entries = np.random.normal(10, 3, 400)
    hist_constr = [
        hist.new.Reg(20, 5, 15, name="x", flow=True),
        hist.new.Reg(20, 5, 15, name="x", underflow=True, overflow=False),
        hist.new.Reg(20, 5, 15, name="x", underflow=False, overflow=True),
        hist.new.Reg(20, 5, 15, name="x", flow=False),
    ]
    if variances:
        hists = [h.Weight() for h in hist_constr]
    else:
        hists = [h.Double() for h in hist_constr]
    for h in hists:
        h.fill(entries, weight=np.ones_like(entries))

    fig, axs = plt.subplots(2, 2, sharey=True, figsize=(10, 10))
    axs = axs.flatten()

    for i, h in enumerate(hists):
        mh.histplot(h, ax=axs[i], flow="show", yerr=variances)

    axs[0].set_title("Two-side overflow", fontsize=18)
    axs[1].set_title("Left-side overflow", fontsize=18)
    axs[2].set_title("Right-side overflow", fontsize=18)
    axs[3].set_title("No overflow", fontsize=18)
    fig.subplots_adjust(hspace=0.2, wspace=0.2)
    return fig


@pytest.mark.mpl_image_compare(style="default")
def test_histplot_uproot_flow():
    np.random.seed(0)
    entries = np.random.normal(10, 3, 400)
    h = hist.new.Reg(20, 5, 15, name="x", flow=True).Weight()
    h2 = hist.new.Reg(20, 5, 15, name="x", flow=True).Weight()
    h3 = hist.new.Reg(20, 5, 15, name="x", flow=True).Weight()
    h4 = hist.new.Reg(20, 5, 15, name="x", flow=True).Weight()

    h.fill(entries)
    h2.fill(entries[entries < 15])
    h3.fill(entries[entries > 5])
    h4.fill(entries[(entries > 5) & (entries < 15)])

    with uproot.recreate("flow_th1.root") as f:
        f["h"] = h
        f["h2"] = h2
        f["h3"] = h3
        f["h4"] = h4

    with uproot.open("flow_th1.root") as f:
        h = f["h"]
        h2 = f["h2"]
        h3 = f["h3"]
        h4 = f["h4"]

    fig, axs = plt.subplots(2, 2, sharey=True, figsize=(10, 10))
    axs = axs.flatten()

    mh.histplot(h, ax=axs[0], flow="show")
    mh.histplot(h2, ax=axs[1], flow="show")
    mh.histplot(h3, ax=axs[2], flow="show")
    mh.histplot(h4, ax=axs[3], flow="show")

    axs[0].set_title("Two-side overflow", fontsize=18)
    axs[1].set_title("Left-side overflow", fontsize=18)
    axs[2].set_title("Right-side overflow", fontsize=18)
    axs[3].set_title("No overflow", fontsize=18)
    fig.subplots_adjust(hspace=0.2, wspace=0.2)
    return fig


@pytest.mark.mpl_image_compare(style="default")
def test_histplot_type_flow():
    np.random.seed(0)
    entries = np.random.normal(10, 3, 400)

    histh = hist.new.Reg(20, 5, 15, name="x", flow=False).Weight()
    nph, bins = np.histogram(entries, bins=20, range=(5, 15))
    histh.fill(entries)

    fig, axs = plt.subplots(1, 2, sharex=True, sharey=True, figsize=(10, 5))
    axs = axs.flatten()

    mh.histplot(histh, ax=axs[0], flow="hint", yerr=False)
    mh.histplot(nph, bins, ax=axs[1], flow="hint")

    axs[0].set_title("hist, noflow bin", fontsize=18)
    axs[1].set_title("numpy hist", fontsize=18)
    return fig


def _flow_hist(data, weight=1.0):
    h = hist.new.Reg(3, 0, 3, name="x").Weight()
    h.fill(data, weight=weight)
    return h


@pytest.mark.mpl_image_compare(style="default")
def test_histplot_flow_multiple():
    """The flow bins of any of the histograms are shown, also if negative."""
    both = _flow_hist([-1, 0.5, 1.5, 1.5, 2.5, 5, 5])
    none = _flow_hist([0.5, 1.5, 2.5])
    negative = _flow_hist([-1, 0.5, 1.5, 1.5, 2.5, 5], [-1, 2, 2, 2, 2, -0.5])

    fig, axs = plt.subplots(2, 2, figsize=(10, 10))
    axs = axs.flatten()

    mh.histplot([both, none], ax=axs[0], flow="show", stack=True, histtype="fill")
    mh.histplot([both, none], ax=axs[1], flow="hint", stack=True, histtype="fill")
    mh.histplot([negative, none], ax=axs[2], flow="show")
    mh.histplot([negative, none], ax=axs[3], flow="sum")

    axs[0].set_title("Show, stacked", fontsize=18)
    axs[1].set_title("Hint, stacked", fontsize=18)
    axs[2].set_title("Show, negative", fontsize=18)
    axs[3].set_title("Sum, negative", fontsize=18)
    return fig


@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize(
    "kwargs",
    [
        {},
        {"stack": True},
        {"stack": True, "density": True},
        {"blind": 1},
        {"yerr": 1.0},
        {"xoffsets": True},
    ],
)
def test_histplot_flow_show_shared(kwargs, reverse):
    # Regression: each histogram only got the flow bins it needed, and only the last
    # one was used for the tick labels.
    hists = [_flow_hist([-1, 0.5]), _flow_hist([1.5, 5]), _flow_hist([2.5])]
    if reverse:
        hists.reverse()

    fig, ax = plt.subplots()
    artists = mh.histplot(hists, ax=ax, flow="show", **kwargs)
    for artist in artists:
        np.testing.assert_allclose(artist.stairs.get_data().edges, [-1, 0, 1, 2, 3, 4])
    labels = [label.get_text() for label in ax.get_xticklabels()]
    assert (labels[0], labels[-1]) == ("<0", ">3")
    plt.close(fig)


@pytest.mark.parametrize(
    ("bins", "start", "stop", "expected"),
    [
        (3, 0, 3, ["<0", "0", "1", "2", "3", ">3"]),
        (4, -2, 2, ["<-2", "\N{MINUS SIGN}2", "\N{MINUS SIGN}1", "0", "1", "2", ">2"]),
        # Flow bins too narrow for the labels of their inner edges: ticks only
        (50, 100, 200, ["<100", "", "120", "140", "160", "180", "", ">200"]),
    ],
)
@pytest.mark.parametrize("repeat", [1, 2])
def test_histplot_flow_show_edge_ticks(bins, start, stop, expected, repeat):
    h = hist.new.Reg(bins, start, stop).Double()
    h.fill([start - 1, (start + stop) / 2, stop + 1])

    fig, ax = plt.subplots()
    for _ in range(repeat):
        mh.histplot(h, ax=ax, flow="show", yerr=False)
    assert [label.get_text() for label in ax.get_xticklabels()] == expected
    ticks = ax.get_xticks()
    assert (ticks[1], ticks[-2]) == (start, stop)
    plt.close(fig)


@pytest.mark.parametrize("reverse", [False, True])
def test_histplot_flow_hint_order(reverse):
    # Regression: only the flow bins of the last histogram were hinted.
    hists = [_flow_hist([-1, 1.5, 5]), _flow_hist([1.5])]
    if reverse:
        hists.reverse()

    fig, ax = plt.subplots()
    mh.histplot(hists, ax=ax, flow="hint", yerr=False)
    assert len(ax.collections) == 2
    plt.close(fig)


def test_histplot_flow_hint_once():
    # Regression: each call drew the markers again, on top of the previous ones.
    both, wider = _flow_hist([-1, 1.5, 5]), hist.new.Reg(3, 0, 4).Double()
    wider.fill([-1, 5])

    fig, ax = plt.subplots()
    for _ in range(2):
        mh.histplot(both, ax=ax, flow="hint", yerr=False, histtype="errorbar")
    mh.histplot(wider, ax=ax, flow="hint", yerr=False)
    positions = [marker.get_offsets()[0, 0] for marker in ax.collections]
    # The histograms only share their underflow edge
    assert positions == [0, 3, 4]
    plt.close(fig)


def test_get_plottables_negative_flow():
    # Regression: negative flow bins were dropped.
    h = _flow_hist([-1, 0.5, 1.5, 2.5, 5], [-2, 3, 3, 3, -1])

    (shown,), (flow_bins, underflow, overflow) = mh.get_plottables(h, flow="show")
    np.testing.assert_allclose(shown.values(), [-2, 3, 3, 3, -1])
    np.testing.assert_allclose(shown.variances(), [4, 9, 9, 9, 1])
    np.testing.assert_allclose(flow_bins, [-1, 0, 1, 2, 3, 4])
    assert (underflow, overflow) == (-2, -1)

    (summed,), _ = mh.get_plottables(h, flow="sum")
    np.testing.assert_allclose(summed.values(), [1, 3, 2])
    np.testing.assert_allclose(summed.variances(), [13, 9, 10])


def test_comparison_flow_sum_negative():
    # Regression: negative flow bins were dropped.
    h1 = _flow_hist([-1, 0.5, 1.5, 2.5], [-2, 4, 4, 4])
    h2 = _flow_hist([0.5, 1.5, 2.5], 2.0)

    fig, ax = plt.subplots()
    mh.comp.comparison(h1, h2, ax=ax, flow="sum")
    np.testing.assert_allclose(ax.containers[0].lines[0].get_ydata(), [1, 2, 2])
    plt.close(fig)


@pytest.mark.parametrize("comparison", ["ratio", "difference", "relative_difference"])
@pytest.mark.parametrize("reverse", [False, True])
def test_comparison_flow_show_poisson(comparison, reverse):
    # Regression: crashed if the comparison of the flow bins was zero or negative.
    h1 = _flow_hist([0.5, 1.5, 2.5, 5])
    h2 = _flow_hist([-1, 0.5, 1.5, 2.5, 5])
    if reverse:
        h1, h2 = h2, h1

    fig, ax = plt.subplots()
    mh.comp.comparison(
        h1, h2, ax=ax, comparison=comparison, h1_w2method="poisson", flow="show"
    )
    plt.close(fig)


def test_data_model_flow_show():
    # Regression: crashed if the components did not have the same flow bins.
    both, none = _flow_hist([-1, 0.5, 1.5, 2.5, 5]), _flow_hist([0.5, 1.5, 2.5])

    fig, _, _ = mh.comp.data_model(none, stacked_components=[both, none], flow="show")
    plt.close(fig)


@pytest.mark.mpl_image_compare(style="default")
def test_hist2dplot_hist_all_flow_show():
    flow_opts = [list(p) for p in itertools.product([True, False], repeat=4)]

    np.random.seed(0)
    _fill = np.random.normal(2.5, 2, 10000).reshape(-1, 2).T
    fig, axs = plt.subplots(4, 4)
    axs = axs.flatten()
    for i, opt in enumerate(flow_opts):
        h = (
            hist.new.Reg(5, 0, 5, overflow=opt[0], underflow=opt[1])
            .Reg(5, 0, 5, overflow=opt[2], underflow=opt[3])
            .Weight()
            .fill(*_fill)
        )
        mh.hist2dplot(h, ax=axs[i], flow="show", cbar=False)
        axs[i].set_xticks([])
        axs[i].set_yticks([])
        axs[i].set_xlabel("")
        axs[i].set_ylabel("")
    return fig


@pytest.mark.mpl_image_compare(style="default")
def test_hist2dplot_hist_all_flow_hint():
    flow_opts = [list(p) for p in itertools.product([True, False], repeat=4)]

    np.random.seed(0)
    _fill = np.random.normal(2.5, 2, 10000).reshape(-1, 2).T
    fig, axs = plt.subplots(4, 4)
    axs = axs.flatten()
    for i, opt in enumerate(flow_opts):
        h = (
            hist.new.Reg(5, 0, 5, overflow=opt[0], underflow=opt[1])
            .Reg(5, 0, 5, overflow=opt[2], underflow=opt[3])
            .Weight()
            .fill(*_fill)
        )
        mh.hist2dplot(h, ax=axs[i], flow="hint", cbar=False)
        axs[i].set_xticks([])
        axs[i].set_yticks([])
        axs[i].set_xlabel("")
        axs[i].set_ylabel("")
    return fig


@pytest.mark.mpl_image_compare(style="default")
def test_hist2dplot_hist_mask():
    np.random.seed(0)
    _fill_x = np.random.uniform(-5, 5, 300)
    _fill_y = np.random.normal(-5, 5, 300)
    _fill_value = np.random.normal(1000, 5, 300)
    h = hist.new.Reg(10, -5, 5, name="x").Reg(10, -5, 5, name="y").Mean()
    h.fill(_fill_x, _fill_y, sample=_fill_value)
    fig, ax = plt.subplots()
    h.plot(ax=ax, mask=h.counts() > 1, cmax=1010)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("")
    ax.set_ylabel("")
    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_histplot_multiple():
    np.random.seed(0)
    h, bins = np.histogram(np.random.normal(10, 3, 400), bins=10)

    fig, axs = plt.subplots(2, 2, sharex=True, sharey=True, figsize=(10, 10))
    axs = axs.flatten()

    axs[0].set_title("Default Overlay", fontsize=18)
    mh.histplot([h, 1.5 * h], bins, ax=axs[0])

    axs[1].set_title("Default Overlay w/ Errorbars", fontsize=18)
    mh.histplot([h, 1.5 * h], bins, yerr=[np.sqrt(h), np.sqrt(1.5 * h)], ax=axs[1])

    axs[2].set_title("Automatic Errorbars", fontsize=18)
    mh.histplot([h, 1.5 * h], bins, yerr=True, ax=axs[2])

    axs[3].set_title("With Labels", fontsize=18)
    mh.histplot([h, 1.5 * h], bins, yerr=True, ax=axs[3], label=["First", "Second"])
    axs[3].legend(fontsize=16, prop={"family": "Tex Gyre Heros"})

    fig.subplots_adjust(hspace=0.1, wspace=0.1)
    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_histplot_stack():
    np.random.seed(0)
    h, bins = np.histogram(np.random.normal(10, 3, 400), bins=10)

    fig, axs = plt.subplots(2, 2, sharex=True, sharey=True, figsize=(10, 10))
    axs = axs.flatten()

    axs[0].set_title("Default", fontsize=18)
    mh.histplot([h, 1.5 * h], bins, stack=True, ax=axs[0])

    axs[1].set_title("Plot No Edges", fontsize=18)
    mh.histplot([h, 1.5 * h], bins, edges=False, stack=True, ax=axs[1])

    axs[2].set_title("Plot Errorbars", fontsize=18)
    mh.histplot(
        [h, 1.5 * h], bins, yerr=[np.sqrt(h), np.sqrt(h)], stack=True, ax=axs[2]
    )

    axs[3].set_title("Filled Histogram", fontsize=18)
    mh.histplot([1.5 * h, h], bins, histtype="fill", stack=True, ax=axs[3])

    fig.subplots_adjust(hspace=0.1, wspace=0.1)
    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_hist2dplot():
    np.random.seed(0)
    xedges = np.arange(0, 11.5, 1.5)
    yedges = [0, 2, 3, 4, 6, 7]
    x = np.random.normal(5, 1.5, 100)
    y = np.random.normal(4, 1, 100)
    H, xedges, yedges = np.histogram2d(x, y, bins=(xedges, yedges))

    fig, ax = plt.subplots()
    mh.hist2dplot(H, xedges, yedges, labels=True)
    return fig


@pytest.mark.mpl_image_compare(style="default")
def test_hist2dplot_flow():
    np.random.seed(0)
    h = hist.Hist(
        hist.axis.Regular(20, 5, 15, name="x"),
        hist.axis.Regular(20, -5, 5, name="y"),
        hist.storage.Weight(),
    )
    h.fill(np.random.normal(10, 3, 400), np.random.normal(0, 4, 400))
    fig, axs = plt.subplots(2, 2, figsize=(10, 10))
    axs = axs.flatten()

    mh.hist2dplot(h, ax=axs[0], flow="hint", cmin=0, cmax=10, cbarextend=True)
    mh.hist2dplot(h, ax=axs[1], flow="show", cmin=0, cmax=10, cbarextend=True)
    mh.hist2dplot(h, ax=axs[2], flow="sum", cmin=0, cmax=10, cbarextend=True)
    mh.hist2dplot(h, ax=axs[3], flow=None, cmin=0, cmax=10, cbarextend=True)

    axs[0].set_title("Default(hint)", fontsize=18)
    axs[1].set_title("Show", fontsize=18)
    axs[2].set_title("Sum", fontsize=18)
    axs[3].set_title("None", fontsize=18)
    fig.subplots_adjust(hspace=0.1, wspace=0.1)

    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_hist2dplot_inputs_nobin():
    np.random.seed(0)
    fig, axs = plt.subplots(2, 2, figsize=(10, 10))
    axs = axs.flatten()
    mh.hist2dplot([[1, 2, 3]], ax=axs[0], cbarextend=True)
    mh.hist2dplot(np.array([[1, 2, 3]]), ax=axs[1], cbarextend=True)
    mh.hist2dplot([[1, 2, 3], [3, 4, 1]], ax=axs[2], cbarextend=True)
    mh.hist2dplot(np.array([[1, 2, 3], [3, 4, 1]]), ax=axs[3], cbarextend=True)
    return fig


@pytest.mark.parametrize("cbarextend", [False, True])
@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_hist2dplot_cbar(cbarextend):
    np.random.seed(0)
    xedges = np.arange(0, 11.5, 1.5)
    yedges = [0, 2, 3, 4, 6, 7]
    x = np.random.normal(5, 1.5, 100)
    y = np.random.normal(4, 1, 100)
    H, xedges, yedges = np.histogram2d(x, y, bins=(xedges, yedges))

    fig, ax = plt.subplots()
    mh.hist2dplot(H, xedges, yedges, labels=True, cbar=True, cbarextend=cbarextend)
    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_hist2dplot_cbar_subplots():
    np.random.seed(0)
    xedges = np.arange(0, 11.5, 1.5)
    yedges = [0, 2, 3, 4, 6, 7]
    x = np.random.normal(5, 1.5, 100)
    y = np.random.normal(4, 1, 100)
    H, xedges, yedges = np.histogram2d(x, y, bins=(xedges, yedges))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    mh.hist2dplot(H, xedges, yedges, labels=True, cbar=True, ax=ax1, cbarextend=True)
    mh.hist2dplot(
        H * 2, xedges, yedges, labels=True, cbar=True, ax=ax2, cbarextend=True
    )
    return fig


def test_hist2dplot_cbarextend_auto_single_axes(mocker):
    """Test that cbarextend defaults to True for single axes figure."""
    mock_append_axes = mocker.patch("mplhep.plot.append_axes")
    mock_append_axes.return_value = plt.gca()  # Return a valid axes

    np.random.seed(0)
    H = np.array([[1, 2], [3, 4]])
    xedges = [0, 1, 2]
    yedges = [0, 1, 2]

    fig, ax = plt.subplots()
    mh.hist2dplot(H, xedges, yedges, cbar=True, ax=ax)

    # Verify append_axes was called with extend=True for single axes
    mock_append_axes.assert_called_once()
    call_kwargs = mock_append_axes.call_args
    assert call_kwargs.kwargs.get("extend") is True, (
        "cbarextend should default to True for single axes"
    )
    plt.close(fig)


def test_hist2dplot_cbarextend_auto_multiple_axes(mocker):
    """Test that cbarextend defaults to False for multiple axes figure."""
    mock_append_axes = mocker.patch("mplhep.plot.append_axes")
    mock_append_axes.return_value = plt.gca()  # Return a valid axes

    np.random.seed(0)
    H = np.array([[1, 2], [3, 4]])
    xedges = [0, 1, 2]
    yedges = [0, 1, 2]

    fig, (ax1, ax2) = plt.subplots(1, 2)
    mh.hist2dplot(H, xedges, yedges, cbar=True, ax=ax1)

    # Verify append_axes was called with extend=False for multiple axes
    mock_append_axes.assert_called_once()
    call_kwargs = mock_append_axes.call_args
    assert call_kwargs.kwargs.get("extend") is False, (
        "cbarextend should default to False for multiple axes"
    )
    plt.close(fig)


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_hist2dplot_custom_labels():
    np.random.seed(0)
    xedges = np.arange(0, 11.5, 1.5)
    yedges = [0, 2, 3, 4, 6, 7]
    x = np.random.normal(5, 1.5, 100)
    y = np.random.normal(4, 1, 100)
    H, xedges, yedges = np.histogram2d(x, y, bins=(xedges, yedges))

    fig, ax = plt.subplots()

    @np.vectorize
    def _fmt(x):
        return f"${x:.2f}$"

    mh.hist2dplot(H, xedges, yedges, labels=_fmt(H))
    return fig


def test_hist2dplot_labels_option():
    """
    Test the functionality of hist2dplot's label options.
    """
    np.random.seed(0)

    x = np.random.normal(5, 1.5, 100)
    y = np.random.normal(4, 1, 100)
    xedges = np.arange(0, 11.5, 1.5)
    yedges = [0, 2, 3, 4, 6, 7]
    H, xedges, yedges = np.histogram2d(x, y, bins=(xedges, yedges))

    assert mh.hist2dplot(H, xedges, yedges, labels=True)

    assert mh.hist2dplot(H, xedges, yedges, labels=False)

    label_array = np.full(H.shape, "hi", dtype="U2")
    assert mh.hist2dplot(H, xedges, yedges, labels=label_array)

    label_array = np.full(H.shape[0], "hi", dtype="U2")
    # Label array shape invalid
    with pytest.raises(
        ValueError,
        match=re.escape("Labels input has incorrect shape (expect: (5, 7), got: (7,))"),
    ):
        mh.hist2dplot(H, xedges, yedges, labels=label_array)

    # Invalid label type
    with pytest.raises(
        ValueError,
        match=re.escape(
            "Labels not understood, either specify a bool or a Hist-like array"
        ),
    ):
        mh.hist2dplot(H, xedges, yedges, labels=5)


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_histplot_kwargs():
    np.random.seed(0)
    h, bins = np.histogram(np.random.normal(10, 3, 1000), bins=10)

    fig, axs = plt.subplots(2, 2, sharex=True, sharey=True, figsize=(10, 10))
    axs = axs.flatten()

    mh.histplot(
        [h * 2, h * 1, h * 0.5],
        bins,
        label=["1", "2", "3"],
        stack=True,
        histtype="step",
        linestyle="--",
        color=["green", "black", (1, 0, 0, 0.4)],
        ax=axs[0],
    )
    axs[0].legend()

    mh.histplot(
        [h, h, h],
        bins,
        label=["1", "2", "3"],
        stack=True,
        histtype="step",
        linestyle=["--", ":", "-."],
        color=(1, 0, 0, 0.8),
        ax=axs[1],
    )
    axs[1].legend()

    mh.histplot(
        [h, h, h],
        bins,
        label=["1", "2", "3"],
        histtype="step",
        binwnorm=[0.5, 3, 6],
        linestyle=["--", ":", "-."],
        color=(1, 0, 0, 0.8),
        ax=axs[2],
    )
    axs[2].legend()

    mh.histplot(
        [h, h, h],
        bins,
        label=["1", "2", "3"],
        histtype="fill",
        binwnorm=[0.5, 3, 6],
        color=["green", "darkorange", "red"],
        alpha=[0.4, 0.7, 0.2],
        ax=axs[3],
    )
    axs[3].legend()

    fig.subplots_adjust(hspace=0.1, wspace=0.1)
    return fig


@pytest.mark.mpl_image_compare(style="default")
def test_histplot_real():
    np.random.seed(0)
    h, bins = np.histogram(np.random.normal(10, 3, 1000), bins=np.geomspace(1, 20, 10))

    fig, axs = plt.subplots(2, 2, figsize=(10, 10))
    axs = axs.flatten()
    a, b, c = h, h * 2, np.random.poisson(h * 3)

    mh.histplot(
        [a, b, c], bins=bins, ax=axs[0], yerr=True, label=["MC1", "MC2", "Data"]
    )
    mh.histplot([a, b], bins=bins, ax=axs[1], stack=True, label=["MC1", "MC2"])
    mh.histplot([c], bins=bins, ax=axs[1], yerr=True, histtype="errorbar", label="Data")

    mh.histplot(
        [a, b], bins=bins, ax=axs[2], stack=True, label=["MC1", "MC2"], binwnorm=[1, 1]
    )
    mh.histplot(
        c,
        bins=bins,
        ax=axs[2],
        yerr=True,
        histtype="errorbar",
        label="Data",
        binwnorm=1,
    )
    mh.histplot(
        [a, b], bins=bins, ax=axs[3], stack=True, label=["MC1", "MC2"], density=True
    )
    mh.histplot(
        c,
        bins=bins,
        ax=axs[3],
        yerr=True,
        histtype="errorbar",
        label="Data",
        density=True,
    )
    for ax in axs:
        ax.legend()
    axs[0].set_title("Raw")
    axs[1].set_title("Data/MC")
    axs[2].set_title("Data/MC binwnorm")
    axs[3].set_title("Data/MC Density")

    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_histplot_w2():
    fig, ax = plt.subplots()
    mh.histplot([0, 3, 0], range(4), w2=np.array([0, 3, 0]))
    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_histplot_w2_methods():
    htype1 = [10, 20, 30, 40, 30, 20, 10, 1, 0, 1, 0]
    htype1_w2 = [10, 20, 30, 40, 30, 20, 50, 1, 0, 1, 0]
    np.random.seed(0)
    htype2 = hist.new.Reg(11, 0, 11).Weight().fill(np.random.normal(3, 2, 100))

    def fcn1(w, _):
        return np.maximum(0, w - np.ones_like(w) * 3), w + np.ones_like(w) * 3

    def fcn2(w, _):
        return w - np.ones_like(w) * 0.2 * np.mean(w), w + np.ones_like(
            w
        ) * 0.2 * np.mean(w)

    fig, axs = plt.subplots(2, 3, figsize=(12, 8))
    for ax, method in zip(
        axs.flatten(), [None, "poisson", "sqrt", fcn1, fcn2], strict=False
    ):
        mh.histplot(htype1, w2=htype1_w2, w2method=method, ax=ax, label="With w2")
        mh.histplot(htype1, w2method=method, ax=ax, label="No w2 passed")
        htype2.plot(w2method=method, ax=ax, label="Hist")
        ax.set_title(str(method))
        ax.legend()
    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_histplot_w2_poisson_handling():
    np.random.seed(0)
    evts = np.random.normal(2, 2, 100)
    weights = np.random.uniform(0.99, 1.01, 100)
    htype1 = hist.new.Reg(5, 0, 5).Weight().fill(evts)
    htype2 = hist.new.Reg(5, 0, 5).Weight().fill(evts, weight=weights)

    fig, ax = plt.subplots()
    htype1.plot(ax=ax, histtype="errorbar", capsize=4, label="Raw counts")
    htype2.plot(ax=ax, label="Weighted counts")
    ax.legend()
    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_histplot_types():
    hs, bins = [[2, 3, 4], [5, 4, 3]], [0, 1, 2, 3]
    fig, axs = plt.subplots(5, 2, figsize=(8, 16))
    axs = axs.flatten()

    for i, htype in enumerate(["step", "fill", "errorbar", "bar", "barstep"]):
        mh.histplot(hs[0], bins, yerr=True, histtype=htype, ax=axs[i * 2], alpha=0.7)
        mh.histplot(hs, bins, yerr=True, histtype=htype, ax=axs[i * 2 + 1], alpha=0.7)

    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_histplot_bar():
    bins = list(range(6))
    h1 = [1, 2, 3, 2, 1]
    h2 = [2, 2, 2, 2, 2]
    h3 = [2, 1, 2, 1, 2]
    h4 = [3, 1, 2, 1, 3]

    fig, axs = plt.subplots(2, 2, sharex=True, sharey=True, figsize=(10, 10))
    axs = axs.flatten()

    axs[0].set_title("Histype bar", fontsize=18)
    mh.histplot(
        [h1, h2, h3, h4],
        bins,
        histtype="bar",
        label=["h1", "h2", "h3", "h4"],
        ax=axs[0],
    )
    axs[0].legend()

    axs[1].set_title("Histtype barstep", fontsize=18)
    mh.histplot(
        [h1, h2, h3],
        bins,
        histtype="barstep",
        yerr=False,
        label=["h1", "h2", "h3"],
        ax=axs[1],
    )
    axs[1].legend()

    axs[2].set_title("Histtype barstep", fontsize=18)
    mh.histplot(
        [h1, h2], bins, histtype="barstep", yerr=True, label=["h1", "h2"], ax=axs[2]
    )
    axs[2].legend()

    axs[3].set_title("Histype bar", fontsize=18)
    mh.histplot(
        [h1, h2], bins, histtype="bar", label=["h1", "h2"], bar_bin_width=0.2, ax=axs[3]
    )
    axs[3].legend()

    fig.subplots_adjust(wspace=0.1)

    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_histplot_bar_nonunit_bins():
    # Bars/steps must be scaled to each bin's width. With wide (width 10) and
    # variable-width bins, the rendered bars should fill ~80% of each bin rather
    # than being slivers in absolute data units (see issue #731).
    wide_bins = [0, 10, 20, 30]  # 3 bins, width 10
    var_bins = [0, 1, 4, 10, 25]  # 4 variable-width bins
    h1 = [3, 5, 2]
    h2 = [4, 2, 6]
    h3 = [2, 4, 3]
    v1 = [3, 5, 2, 4]
    v2 = [4, 2, 6, 1]

    fig, axs = plt.subplots(2, 2, figsize=(10, 10))
    axs = axs.flatten()

    axs[0].set_title("bar, wide bins", fontsize=18)
    mh.histplot([h1, h2, h3], wide_bins, histtype="bar", ax=axs[0])

    axs[1].set_title("barstep, wide bins", fontsize=18)
    mh.histplot([h1, h2], wide_bins, histtype="barstep", yerr=True, ax=axs[1])

    axs[2].set_title("bar, variable bins", fontsize=18)
    mh.histplot([v1, v2], var_bins, histtype="bar", ax=axs[2])

    axs[3].set_title("barstep, variable bins", fontsize=18)
    mh.histplot([v1, v2], var_bins, histtype="barstep", yerr=True, ax=axs[3])

    fig.subplots_adjust(wspace=0.1)

    return fig


h = np.geomspace(1, 10, 10)


@pytest.mark.parametrize("h", [h, [h, h], [h]])
@pytest.mark.parametrize("yerr", [h / 4, [h / 4, h / 4], 4])
@pytest.mark.parametrize("htype", ["step", "fill", "errorbar"])
def test_histplot_inputs_pass(h, yerr, htype):
    bins = np.linspace(1, 10, 11)

    fig, ax = plt.subplots()
    mh.histplot(h, bins, yerr=yerr, histtype=htype)
    plt.close(fig)


@pytest.mark.parametrize("label", ["data", None])
def test_histplot_sort_label_keeps_all_hists(label):
    # Regression: sort="label" with a scalar/None label used to argsort the raw
    # `label` argument, dropping all but one histogram.
    bins = np.linspace(0, 10, 11)
    h = np.arange(10).astype(float)

    fig, ax = plt.subplots()
    artists = mh.histplot([h, 2 * h, 3 * h], bins, label=label, sort="label", ax=ax)
    assert len(artists) == 3
    plt.close(fig)


def test_histplot_sort_label_orders_by_label():
    # sort="label" should order histograms by their (normalized) labels.
    bins = np.linspace(0, 10, 11)
    h = np.arange(10).astype(float)

    fig, ax = plt.subplots()
    artists = mh.histplot(
        [3 * h, h, 2 * h], bins, label=["c", "a", "b"], sort="label", ax=ax
    )
    labels = [a.stairs.get_label() for a in artists]
    assert labels == ["a", "b", "c"]
    plt.close(fig)


def test_histplot_sort_unknown_raises():
    # Regression: an unknown sort string used to raise UnboundLocalError; it
    # should raise a clear ValueError instead.
    bins = np.linspace(0, 10, 11)
    h = np.arange(10).astype(float)

    fig, ax = plt.subplots()
    with pytest.raises(ValueError, match="Sort type"):
        mh.histplot([h, 2 * h], bins, sort="foo", ax=ax)
    plt.close(fig)


def test_hist_yerr_false_with_weights_no_errorbars():
    # Regression: hist(..., weights=w, yerr=False) used to draw error bars
    # anyway because yerr=False was converted to None alongside w2.
    np.random.seed(0)
    bins = np.linspace(0, 10, 11)
    data = np.random.normal(5, 2, 1000)
    weights = np.random.uniform(0.5, 1.5, 1000)

    fig, ax = plt.subplots()
    artists = mh.hist(
        data, bins=bins, weights=weights, yerr=False, histtype="errorbar", ax=ax
    )
    # errorbar container: index 2 holds the (y)error LineCollections
    assert artists[0].errorbar[2] == ()

    # Sanity: yerr=True still produces error bars.
    fig2, ax2 = plt.subplots()
    artists_true = mh.hist(
        data, bins=bins, weights=weights, yerr=True, histtype="errorbar", ax=ax2
    )
    assert len(artists_true[0].errorbar[2]) > 0
    plt.close(fig)
    plt.close(fig2)


def test_histplot_errorbar_ndarray_xerr():
    # Regression: ndarray xerr used to raise "truth value of an array is
    # ambiguous" while equivalent lists worked.
    bins = np.linspace(0, 10, 11)
    h = np.arange(10).astype(float)
    xerr = np.tile(np.full(10, 0.3), (2, 1))

    fig, ax = plt.subplots()
    artists = mh.histplot([h, 2 * h], bins, histtype="errorbar", xerr=xerr, ax=ax)
    assert len(artists) == 2

    # List xerr (and True/scalar) must keep working.
    fig2, ax2 = plt.subplots()
    artists_list = mh.histplot(
        [h, 2 * h],
        bins,
        histtype="errorbar",
        xerr=[np.full(10, 0.3), np.full(10, 0.3)],
        ax=ax2,
    )
    assert len(artists_list) == 2
    plt.close(fig)
    plt.close(fig2)


def test_hist_multidataset_weights():
    # Regression: multi-dataset hist() flattened the entire weights structure
    # for every dataset, so plt.hist-style per-dataset weights always failed.
    np.random.seed(0)
    bins = np.linspace(0, 10, 11)
    d1 = np.random.normal(5, 2, 1000)
    d2 = np.random.normal(6, 2, 800)
    w1 = np.random.uniform(0.5, 1.5, 1000)
    w2 = np.random.uniform(0.5, 1.5, 800)

    # Per-dataset list of weight arrays (plt.hist style).
    fig, ax = plt.subplots()
    artists = mh.hist([d1, d2], bins=bins, weights=[w1, w2], ax=ax)
    assert len(artists) == 2
    plt.close(fig)

    # A single shared weights array (matching dataset shapes) still works.
    fig2, ax2 = plt.subplots()
    artists_shared = mh.hist([d1, d1], bins=bins, weights=w1, ax=ax2)
    assert len(artists_shared) == 2
    plt.close(fig2)


@pytest.mark.parametrize(
    "sort", [None, "label", "label_r", "yield", "yield_r", [0, 2, 1]]
)
@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_histplot_sort(sort):
    np.random.seed(0)
    h = hist.new.Reg(10, 0, 10).StrCat([], growth=True).Weight()
    ixs = ["FOO", "BAR", "ZOO"]
    for i, ix in enumerate(ixs):
        h.fill(np.random.normal(2 + i * 1.5, 3, int(100 + 200 * i)), ix)

    fig, ax = plt.subplots()
    mh.histplot(
        [h[:, ix] for ix in h.axes[1]],
        label=h.axes[1],
        stack=True,
        histtype="fill",
        sort=sort,
    )
    ax.legend()
    return fig


@pytest.mark.mpl_image_compare(style="default", remove_text=True)
def test_histplot_xoffsets():
    np.random.seed(0)
    evts = np.random.normal(2, 2, 100)
    htype1 = hist.new.Var([0, 1, 2, 3, 5, 10]).Weight().fill(evts)

    fig, axs = plt.subplots(2, 2)
    axs = axs.flatten()
    mh.histplot(
        [htype1, htype1, htype1],
        ax=axs[0],
        xoffsets=True,
        xerr=False,
        histtype="errorbar",
        alpha=1,
    )
    mh.histplot(htype1, yerr=False, alpha=0.2, ax=axs[0])

    mh.histplot(
        [htype1, htype1, htype1],
        ax=axs[1],
        xoffsets=True,
        xerr=True,
        histtype="errorbar",
        alpha=1,
    )
    mh.histplot(htype1, yerr=False, alpha=0.2, ax=axs[1])

    mh.histplot(
        [htype1, htype1, htype1],
        ax=axs[2],
        xoffsets=True,
        xerr=0.5,
        histtype="errorbar",
        alpha=1,
    )
    mh.histplot(htype1, yerr=False, alpha=0.2, ax=axs[2])

    mh.histplot(
        [htype1, htype1, htype1],
        ax=axs[3],
        xoffsets=True,
        xerr=[0.2, 0.5, 1],
        histtype="errorbar",
        alpha=1,
    )
    mh.histplot(htype1, yerr=False, alpha=0.2, ax=axs[3])
    return fig


@pytest.mark.parametrize("ls", ["-", "solid", (0, (3, 5))])
def test_histplot_linestyle_tuple(ls):
    fig, ax = plt.subplots()
    h = [1, 3, 2]
    bins = [0, 1, 2, 3]
    mh.histplot(h, bins, ax=ax, linestyle=ls)
    plt.close(fig)


@pytest.mark.parametrize("ls", ["-", "solid", (0, (3, 5))])
def test_histplot_linestyle_tuple_multiple(ls):
    fig, ax = plt.subplots()
    h = [[1, 3, 2], [2, 1, 3]]
    bins = [0, 1, 2, 3]
    mh.histplot(h, bins, ax=ax, linestyle=ls)
    plt.close(fig)


def test_histplot_linestyle_tuple_list():
    fig, ax = plt.subplots()
    h = [[1, 3, 2], [2, 1, 3]]
    bins = [0, 1, 2, 3]
    ls_list = [(0, (3, 5)), (0, (1, 1))]
    mh.histplot(h, bins, ax=ax, linestyle=ls_list)
    plt.close(fig)
