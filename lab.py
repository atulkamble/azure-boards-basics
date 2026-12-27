"""Verify or demonstrate an existing Azure Boards student lab."""
import argparse
import datetime as dt
import json
import subprocess
from deploy import FEATURES, TAG, api_client, segment
from delete import TITLES, QUERIES

PLAN = "Student Application Release Plan"
PLANS = "_apis/work/plans"
WIT = "_apis/wit/"
STATES = ("Doing", "Done", "To Do")


def cli(*args):
    return json.loads(subprocess.check_output(["az", *args, "--detect", "false",
                                               "-o", "json"], text=True))


def inventory(api, project):
    query = ("SELECT [System.Id] FROM WorkItems WHERE [System.TeamProject] = @project "
             f"AND [System.Tags] CONTAINS '{TAG}'")
    rows = api(WIT + "wiql", {"query": query})["workItems"]
    items = {}
    for row in rows:
        item = api(WIT + "workitems/" + str(int(row["id"])))
        f = item["fields"]
        key = f["System.WorkItemType"], f["System.Title"]
        if (key not in TITLES or TAG not in map(str.strip, f.get("System.Tags", "").split(";"))
                or f["System.TeamProject"].casefold() != project.casefold()):
            continue
        if key in items:
            raise ValueError(f"Duplicate {key}")
        items[key] = item
    return items


def verify(api, project, team):
    errors = []
    items = inventory(api, project)
    for key in sorted(TITLES - items.keys()):
        errors.append(f"Missing {key}")
    selected = {i["id"] for i in api(segment(team) + "/_apis/work/teamsettings/iterations")["value"]}
    first = None
    for i, (title, _, tasks) in enumerate(FEATURES):
        name = f"Student Lab Sprint {i+1}"
        node = api(WIT + "classificationnodes/iterations/" + segment(name))
        dates = node.get("attributes") or {}
        start, end = [str(dates.get(k, ""))[:10] for k in ("startDate", "finishDate")]
        print(name, start, end)
        if node.get("identifier") not in selected:
            errors.append("Not selected for team: " + name)
        try:
            day = dt.date.fromisoformat(start)
            first = first or day - dt.timedelta(days=i*14)
            if day != first + dt.timedelta(days=i*14) or dt.date.fromisoformat(end) != day + dt.timedelta(days=13):
                raise ValueError
        except ValueError:
            errors.append("Check dates for " + name)
        issue = ("Issue", title)
        for key in [issue] + [("Task", t) for t in tasks]:
            if key not in items:
                continue
            item = items[key]
            f = item["fields"]
            owner = f.get("System.AssignedTo") or {}
            print(item["id"], key[1], f["System.State"], owner.get("displayName", "Unassigned"))
            parent = ("Epic", "Student Management System") if key == issue else issue
            if parent not in items or f.get("System.Parent") != items[parent]["id"]:
                errors.append("Check parent of " + key[1])
            if f["System.IterationPath"].casefold() != (project + "\\" + name).casefold():
                errors.append("Check sprint of " + key[1])
    folder = api(WIT + "queries/My%20Queries?$depth=1")
    found = set()
    for q in folder.get("children") or []:
        if q["name"] in QUERIES and not q.get("isFolder"):
            detail = api(WIT + "queries/" + segment(q["id"]) + "?$expand=wiql")
            if TAG in detail.get("wiql", ""):
                found.add(q["name"])
    errors.extend("Missing or untagged query " + n for n in sorted(QUERIES - found))
    print(f"{len(items)}/9 work items, {len(found)}/5 personal queries")
    return errors


def demo(items, owner, apply, org):
    changes = []
    for (title, _, _), state in zip(FEATURES, STATES):
        item = items.get(("Issue", title))
        if not item:
            raise ValueError("Missing Issue: " + title)
        fields = item["fields"]
        assigned = fields.get("System.AssignedTo") or {}
        if assigned and assigned.get("uniqueName", "").casefold() != owner.casefold():
            raise ValueError(f"Already assigned to another identity: {title}")
        current = fields["System.State"]
        if current not in ("To Do", state):
            raise ValueError(f"Preserving existing progress on {title}: {current}")
        print(item["id"], title, current, "->", state, owner)
        if not assigned or current != state:
            changes.append((item, state))
    if apply:
        for item, state in changes:
            cli("boards", "work-item", "update", "--org", org, "--id", str(item["id"]),
                "--assigned-to", owner, "--state", state)


def plan(api, team_id, action, apply):
    marker = TAG + " / " + team_id
    matches = [p for p in api(PLANS)["value"] if p["name"].casefold() == PLAN.casefold()]
    if len(matches) > 1:
        raise ValueError("Multiple plans with this name")
    if matches:
        path = PLANS + "/" + segment(matches[0]["id"])
        saved = api(path)
        mappings = saved.get("properties", {}).get("teamBacklogMappings", [])
        if (saved.get("description") != marker or saved["name"] != PLAN or len(mappings) != 1
                or mappings[0].get("teamId", "").lower() != team_id.lower()
                or mappings[0].get("categoryReferenceName") != "Microsoft.RequirementCategory"):
            raise ValueError("Plan name already used or configuration changed. Review in Delivery Plans.")
        print("Remove" if action == "remove-plan" else "Found", PLAN, saved["id"])
        if action == "remove-plan" and apply and input("Type the plan ID to delete: ") == saved["id"]:
            if api(path) != saved:
                raise ValueError("Plan changed during confirmation")
            api(path, method="DELETE")
        return True
    if action != "plan":
        print("No matching lab delivery plan")
        return False
    print("Create", PLAN, team_id)
    if apply:
        api(PLANS, {"name": PLAN, "description": marker, "type": "deliveryTimelineView",
                    "properties": {"teamBacklogMappings": [{"teamId": team_id,
                        "categoryReferenceName": "Microsoft.RequirementCategory"}],
                        "criteria": [{"fieldName": "System.Tags", "logicalOperator": "AND",
                                      "operator": "CONTAINS", "value": TAG}]}})
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["verify", "demo", "plan", "remove-plan"])
    parser.add_argument("--org", default="cloudnautic")
    parser.add_argument("--project", default="project")
    parser.add_argument("--team")
    parser.add_argument("--assign")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--check-plan", action="store_true")
    args = parser.parse_args()
    team = args.team or args.project + " Team"
    if args.action == "verify" and args.apply:
        parser.error("Verification is read-only")
    if args.action == "demo" and not args.assign:
        parser.error("Specify --assign with a project member's email")
    org = "https://dev.azure.com/" + segment(args.org)
    api = api_client(args.org, args.project)
    print(args.action, "apply" if args.apply else "read-only", org, args.project, team)
    errors = []
    if args.action == "demo":
        demo(inventory(api, args.project), args.assign, args.apply, org)
    elif args.action == "verify":
        errors = verify(api, args.project, team)
    if args.action in ("plan", "remove-plan") or (args.action == "verify" and args.check_plan):
        info = cli("devops", "team", "show", "--org", org, "--project", args.project, "--team", team)
        if not plan(api, info["id"], args.action, args.apply) and args.action == "verify":
            errors.append("Missing delivery plan")
    if errors:
        raise SystemExit("\n".join(errors))
    if args.action == "verify":
        print("Lab checks passed")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError, OSError, subprocess.CalledProcessError, EOFError) as error:
        raise SystemExit(f"Stopped: {error}")
