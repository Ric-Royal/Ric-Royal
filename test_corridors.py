import unittest

from corridors import NETWORK, ORDERS, Link, Load, Order, dispatch


class DispatchTests(unittest.TestCase):
    def test_orders_share_the_rail_limit_and_split(self):
        loads, waiting = dispatch(NETWORK, ORDERS)
        self.assertEqual(loads, [
            Load("Beans", ("ridge-road", "trunk-rail"), 5, 5),
            Load("Maize", ("valley-road", "trunk-rail"), 2, 4),
            Load("Maize", ("valley-road", "coast-road"), 4, 9),
        ])
        self.assertEqual(waiting, {"Beans": 0, "Maize": 0})

    def test_closure_reroutes_and_leaves_demand_visible(self):
        loads, waiting = dispatch(NETWORK, ORDERS, ["trunk-rail"])
        self.assertTrue(all("trunk-rail" not in load.route for load in loads))
        self.assertEqual(sum(load.crates for load in loads), 8)
        self.assertEqual(waiting, {"Beans": 0, "Maize": 3})
        self.assertEqual(sum(x.crates * x.unit_cost for x in loads), 77)

    def test_priority_and_capacity_reset(self):
        _, waiting = dispatch(NETWORK, reversed(ORDERS), ["trunk-rail"])
        self.assertEqual(waiting, {"Maize": 0, "Beans": 3})
        self.assertEqual(sum(dispatch(NETWORK, ORDERS)[1].values()), 0)

    def test_blocked_depot_keeps_all_crates_waiting(self):
        loads, waiting = dispatch(NETWORK, ORDERS, ["coast-road", "trunk-rail"])
        self.assertEqual(loads, [])
        self.assertEqual(waiting, {"Beans": 5, "Maize": 6})

    def test_full_path_cost_ties_and_cycles(self):
        links = {"direct": Link("A", "B", 1, 5), "start": Link("A", "C", 1, 2),
                 "loop": Link("C", "A", 1, 0), "z": Link("C", "B", 1, 1),
                 "a": Link("C", "B", 1, 1)}
        loads, _ = dispatch(links, [Order("X", "A", "B", 1)])
        self.assertEqual(loads, [Load("X", ("start", "a"), 1, 3)])

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            dispatch(NETWORK, ORDERS, ["missing"])
        with self.assertRaises(ValueError):
            dispatch({"x": Link("A", "B", 1, -1)}, [])
        with self.assertRaises(ValueError):
            dispatch(NETWORK, [Order("X", "A", "B", 1.5)])


if __name__ == "__main__":
    unittest.main()
