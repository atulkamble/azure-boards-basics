import unittest
from delete import cleanup, TAG


class CleanupTest(unittest.TestCase):
    def test_scope_confirmation_and_repeat(self):
        items = {}
        for i, kind, title, tag in [
            (1, "Issue", "Student Login", TAG),
            (2, "Task", "Create login form", TAG),
            (3, "Issue", "Student Dashboard", TAG + "Other"),
            (4, "Task", "Other", TAG)
        ]:
            items[i] = {"rev": 1, "fields": {"System.WorkItemType": kind,
                        "System.Title": title, "System.Tags": tag, "System.TeamProject": "Demo"}}
        queries = {"a": {"id": "a", "name": "Student Lab - My Work", "wiql": TAG},
                   "b": {"id": "b", "name": "Student Lab - High Priority", "wiql": "other"}}
        deleted = []

        def api(path, body=None, method=None):
            if path.endswith("/wiql"):
                return {"workItems": [{"id": i} for i in items]}
            if "My%20Queries" in path:
                return {"children": list(queries.values())}
            key = path.split("?")[0].split("/")[-1]
            group = queries
            if "workitems/" in path:
                group, key = items, int(key)
                if method:
                    self.assertTrue(path.endswith("?destroy=false"))
            if method == "DELETE":
                deleted.append(key)
                return group.pop(key)
            return group[key]

        cleanup(api, "Demo")
        cleanup(api, "Demo", True, lambda _: "no")
        self.assertFalse(deleted)
        cleanup(api, "Demo", True, lambda _: "DELETE")
        cleanup(api, "Demo", True, lambda _: self.fail("Expected empty preview"))
        self.assertEqual(deleted, [2, 1, "a"])
