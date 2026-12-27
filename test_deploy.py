import unittest
import datetime as dt
from unittest.mock import patch
from urllib.parse import unquote
from pathlib import Path
from delete import QUERIES, TITLES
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

        # Check the learner-facing tables against actual simulated request bodies.
        readme = Path(__file__).with_name("README.md").read_text(encoding="utf-8")
        self.assertEqual({q["name"] for q in queries}, QUERIES)
        for query in queries:
            self.assertIn("| " + query["name"] + " |", readme)
            self.assertIn("StudentBoardsLabV1", query["wiql"])
        self.assertIn("project\\Student Lab Sprint 1", next(
            q["wiql"] for q in queries if q["name"].endswith("Sprint 1 Tasks")))
        keys = set()
        for item in items:
            fields = item["fields"]
            kind = fields["System.WorkItemType"]
            title = fields["System.Title"]
            keys.add((kind, title))
            self.assertEqual(fields["System.Tags"], "StudentBoardsLabV1")
            path = fields["System.IterationPath"]
            priority = fields["Microsoft.VSTS.Common.Priority"]
            estimate = "—"
            if kind == "Issue":
                estimate = str(fields["Microsoft.VSTS.Scheduling.Effort"]) + " points"
            elif kind == "Task":
                estimate = str(fields["Microsoft.VSTS.Scheduling.RemainingWork"]) + " hours"
            row = f"| {kind} | {title} | `{path}` | {priority} | {estimate} |"
            self.assertIn(row, readme)
        self.assertEqual(keys, TITLES)


    def test_undated_sprints(self):
        class Sunday(dt.date):
            @classmethod
            def today(cls):
                return cls(2026, 12, 27)

        nodes = {f"Student Lab Sprint {i}": {"name": f"Student Lab Sprint {i}",
                 "identifier": str(i)} for i in range(1, 4)}
        writes = []

        def api(path, body=None, method=None):
            if path.endswith("workitemtypes"):
                return {"value": [{"name": k} for k in ("Epic", "Issue", "Task")]}
            if path.endswith("wiql"):
                return {"workItems": []}
            if "teamsettings" in path:
                self.assertIsNone(body)
                return {"value": [{"id": n["identifier"]} for n in nodes.values()]}
            if "classificationnodes/iterations/" in path:
                node = nodes[unquote(path.split("/")[-1])]
                if body:
                    self.assertEqual(method, "PATCH")
                    writes.append(node["name"])
                    node.update(body)
                return node
            if "classificationnodes" in path:
                self.assertIsNone(body)
                return {"children": list(nodes.values())}
            if "workitems/$" in path:
                return {"id": 1, "url": "example"}
            if "queries/" in path:
                return {"children": []}
            self.fail(path)

        def run(apply, start=None):
            deploy(api, "project", "project Team", start, apply)

        with patch("deploy.dt.date", Sunday):
            run(False)
            self.assertEqual(writes, [])
            run(True)
            self.assertEqual(writes, list(nodes))
            self.assertEqual(nodes["Student Lab Sprint 1"]["attributes"]["startDate"], "2026-12-28")
            self.assertEqual(nodes["Student Lab Sprint 3"]["attributes"]["finishDate"], "2027-02-07")
            run(True)
            with self.assertRaisesRegex(ValueError, "Dates conflict"):
                run(True, Sunday(2027, 1, 4))
            self.assertEqual(len(writes), 3)
            for node in nodes.values():
                node.pop("attributes")
            run(True, Sunday(2027, 1, 4))
            self.assertEqual(nodes["Student Lab Sprint 1"]["attributes"]["startDate"], "2027-01-04")
