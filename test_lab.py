import unittest
from unittest.mock import Mock, patch
from lab import FEATURES, PLANS, TAG, QUERIES, demo, plan, verify


class ClassroomTest(unittest.TestCase):
    def test_demo(self):
        items = {("Issue", f[0]): {"id": i, "fields": {"System.State": "To Do"}}
                 for i, f in enumerate(FEATURES)}
        with patch("lab.cli") as cli:
            demo(items, "student@example.com", False, "org")
            cli.assert_not_called()
            demo(items, "student@example.com", True, "org")
            self.assertEqual([c.args[-1] for c in cli.call_args_list], ["Doing", "Done", "To Do"])
            items["Issue", FEATURES[2][0]]["fields"]["System.AssignedTo"] = {"uniqueName": "other"}
            with self.assertRaises(ValueError):
                demo(items, "student@example.com", True, "org")
            self.assertEqual(cli.call_count, 3)

    def test_plan(self):
        api = Mock(return_value={"value": []})
        plan(api, "team", "plan", False)
        api.assert_called_once_with(PLANS)
        plan(api, "team", "plan", True)
        saved = dict(api.call_args.args[1], id="123")
        api.side_effect = lambda path, **kw: {"value": [saved]} if path == PLANS else saved
        self.assertTrue(plan(api, "team", "verify", False))
        with patch("builtins.input", return_value="123"):
            plan(api, "team", "remove-plan", True)
            api.assert_called_with(PLANS + "/123", method="DELETE")
            saved["description"] = "unrelated"
            with self.assertRaises(ValueError):
                plan(api, "team", "remove-plan", True)

    def test_verify(self):
        items = {("Epic", "Student Management System"): {"id": 1}}
        nodes = {}
        dates = [("2026-12-28", "2027-01-10"), ("2027-01-11", "2027-01-24"),
                 ("2027-01-25", "2027-02-07")]
        for i, (title, _, tasks) in enumerate(FEATURES, 1):
            nodes[str(i)] = {"identifier": str(i), "attributes": dict(zip(
                ["startDate", "finishDate"], dates[i-1]))}
            for j, name in enumerate([title] + tasks):
                items["Task" if j else "Issue", name] = {"id": i*3+j, "fields": {
                    "System.Parent": i*3 if j else 1, "System.State": "To Do",
                    "System.IterationPath": f"project\\Student Lab Sprint {i}"}}

        def api(path):
            if "classificationnodes" in path:
                return nodes[path[-1]]
            if "teamsettings" in path:
                return {"value": [{"id": k} for k in nodes]}
            if "My%20Queries" in path:
                return {"children": [{"name": name, "id": "q"} for name in QUERIES]}
            return {"wiql": TAG}

        with patch("lab.inventory", return_value=items):
            self.assertEqual(verify(api, "project", "team"), [])
            nodes["1"]["attributes"] = {}
            items.pop(("Issue", "Student Login"))
            self.assertTrue(verify(api, "project", "team"))
