import unittest

from comparison import BUDGETS, comparison_figure
from gap_study import evaluate, example_recording


class ComparisonTests(unittest.TestCase):
    def test_menu_updates_sampled_lines_and_preserves_the_gap(self):
        fig = comparison_figure()
        segments = example_recording()
        menu = fig.layout.updatemenus[0]
        self.assertEqual(menu.buttons[menu.active].label, "10")
        self.assertEqual(fig.data[0].x.count(None), 1)
        self.assertEqual(len(fig.data[0].x), 203)
        for budget, button in zip(BUDGETS, menu.buttons):
            data, targets = button.args
            self.assertEqual(list(targets), [1, 2, 3])
            for i, name in enumerate(("uniform", "minmax", "lttb")):
                x, y = data["x"][i], data["y"][i]
                measured = evaluate(segments, name, budget)
                self.assertEqual(len(x) - 1, measured["selected"])
                self.assertEqual(x.count(None), 1)
                gap = x.index(None)
                self.assertEqual(x[gap - 1:gap + 2], [199, None, 500])
                self.assertIsNone(y[gap])
                if budget == 10:
                    self.assertEqual(list(fig.data[i + 1].x), x)
                    self.assertEqual(list(fig.data[i + 1].y), y)
