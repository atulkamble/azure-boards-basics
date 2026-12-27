"""Preview or remove Student Boards lab items and personal queries."""
import argparse
import subprocess
from deploy import FEATURES, TAG, api_client, segment

WIT = "_apis/wit/"
ORDER = ("Task", "Issue", "Epic")
TITLES = {("Epic", "Student Management System")}
for feature, _, tasks in FEATURES:
    TITLES.add(("Issue", feature))
    TITLES.update(("Task", task) for task in tasks)
QUERIES = {"Student Lab - " + title for title in
           ("Pending Issues", "My Work", "Completed Issues", "High Priority", "Sprint 1 Tasks")}


def cleanup(api, project, apply=False, confirm=input):
    wiql = ("SELECT [System.Id] FROM WorkItems WHERE [System.TeamProject] = @project "
            f"AND [System.Tags] CONTAINS '{TAG}'")
    rows = api(WIT + "wiql", {"query": wiql})["workItems"]
    targets = {}
    for row in rows:
        path = WIT + "workitems/" + str(int(row["id"]))
        item = api(path)
        fields = item["fields"]
        key = fields["System.WorkItemType"], fields["System.Title"]
        tags = {tag.strip() for tag in fields.get("System.Tags", "").split(";")}
        if (TAG not in tags or key not in TITLES or
                fields["System.TeamProject"].casefold() != project.casefold()):
            print("Skip", row["id"], key)
            continue
        if key in targets:
            raise ValueError(f"Ambiguous duplicate {key}. Review tagged items first.")
        targets[key] = (path, item["rev"])
    folder = api(WIT + "queries/My%20Queries?$depth=1")
    queries = []
    for q in folder.get("children", []):
        if q.get("isFolder") or q["name"] not in QUERIES:
            continue
        path = WIT + "queries/" + segment(q["id"])
        detail = api(path + "?$expand=wiql")
        if TAG in detail.get("wiql", "") and detail["name"] == q["name"]:
            queries.append((path, detail))
        else:
            print("Skip unverified query", q["name"])

    keys = sorted(targets, key=lambda k: ORDER.index(k[0]))
    for key in keys:
        print("Recycle", targets[key][0].split("/")[-1], *key)
    for path, detail in queries:
        print("Delete personal query", detail["name"], detail["id"])
    print(f"{len(keys)} work items, {len(queries)} queries. Sprints retained.")
    if not apply or not (keys or queries):
        return
    if confirm("Type DELETE to proceed: ") != "DELETE":
        print("Cancelled")
        return
    for key in keys:
        path, rev = targets[key]
        if api(path)["rev"] != rev:
            raise ValueError(f"Changed since preview: {key}")
        api(path + "?destroy=false", method="DELETE")
        print("Recycled", *key)
    for path, detail in queries:
        current = api(path + "?$expand=wiql")
        if any(current.get(k) != detail.get(k) for k in ("name", "wiql", "path", "isFolder")):
            raise ValueError("Query changed since preview")
        api(path, method="DELETE")
        print("Deleted", detail["name"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--org", default="cloudnautic")
    parser.add_argument("--project", default="project")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    print("CLEANUP" if args.apply else "PREVIEW", args.org, args.project, "(project-wide)")
    try:
        cleanup(api_client(args.org, args.project), args.project, args.apply)
    except (RuntimeError, OSError, ValueError, EOFError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Stopped: {error}. Preview again before retrying.")
