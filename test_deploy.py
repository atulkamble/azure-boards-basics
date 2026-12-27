import unittest
from deploy import deploy


class LabTest(unittest.TestCase):
    def test_preview_apply_repeat(self):
        nodes, team, items, queries = [], [], [], []

        def api(path, body=None):
            if path.endswith("workitemtypes"):
                return {"value": [{"name": n} for n in ("Epic", "Issue", "Task")]}
            if path.endswith("wiql"):
                return {"workItems": items}
            if "workitems?ids=" in path:
                return {"value": items}
            if "workitems/$" in path:
                fields = {op["path"].split("/")[-1]: op["value"] for op in body}
                fields["System.WorkItemType"] = path.split("$")[-1]
                items.append({"id": len(items)+1, "fields": fields, "url": str(len(items)+1)})
                return items[-1]
            if "teamsettings" in path:
                if body:
                    team.append(body)
                return {"value": team}
            group = queries if "queries/" in path else nodes
            if body:
                group.append(dict(body, identifier=str(len(group)+1)))
                return group[-1]
            return {"children": group}

        def run(write):
            deploy(api, "project", "project Team", None, write)
            return tuple(map(len, (nodes, team, items, queries)))

        self.assertEqual(run(False), (0, 0, 0, 0))
        self.assertEqual(run(True), (3, 3, 9, 5))
        self.assertEqual(run(True), (3, 3, 9, 5))
        self.assertEqual([w["fields"]["-"]["url"] for w in items[1:]],
                         ["1", "2", "2", "1", "5", "5", "1", "8"])
