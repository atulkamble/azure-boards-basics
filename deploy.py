"""Seed a Basic Azure Boards project. Preview by default."""
import argparse
import base64
import datetime as dt
import json
import os
import subprocess
import tempfile
import urllib.error
import urllib.request
from urllib.parse import quote, unquote

TAG = "StudentBoardsLabV1"
FEATURES = [
    ("Student Login", "Students can sign in. Invalid credentials show an error.",
     ["Create login form", "Validate credentials"]),
    ("Student Registration", "A student can register once per email.",
     ["Create registration form", "Save student record"]),
    ("Student Dashboard", "Signed-in students see their own details.",
     ["Display student details"]),
]


def segment(value):
    if not value or value in (".", "..") or any(c in value for c in "/\\"):
        raise ValueError("Provide a name, not a URL or path")
    return quote(value, safe="")


def api_client(org, project):
    base = "https://dev.azure.com/" + segment(org) + "/" + segment(project)
    pat = os.getenv("AZURE_DEVOPS_EXT_PAT")
    if pat:
        auth = "Basic " + base64.b64encode((":" + pat).encode()).decode()

    def invoke_api(path, body, method):
        endpoint, _, query = path.partition("?")
        _, area, rest = endpoint.split("/", 2)
        resource, _, key = rest.partition("/")
        route = ["project=" + project]
        if resource == "workitems" and key.startswith("$"):
            # The create route already contains the literal $ before {type}.
            route.append("type=" + unquote(key[1:]))
        elif resource == "classificationnodes" and "/" in key:
            group, child = key.split("/", 1)
            route.extend(["structureGroup=" + group, "path=" + unquote(child)])
        elif key:
            param = {"queries": "query", "classificationnodes": "structureGroup",
                     "plans": "id", "workitems": "id"}[resource]
            route.append(param + "=" + unquote(key))
        cmd = ["az", "devops", "invoke", "--org", "https://dev.azure.com/" + segment(org),
               "--detect", "false", "--area", area, "--resource", resource,
               "--route-parameters", *route, "--api-version", "7.1",
               "--http-method", method or ("POST" if body is not None else "GET"),
               "--output", "json"]
        if query:
            cmd.extend(["--query-parameters", *query.split("&")])
        if body is None:
            output = subprocess.check_output(cmd, text=True)
        else:
            media = "application/json-patch+json" if isinstance(body, list) else "application/json"
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".json") as data:
                json.dump(body, data)
                data.flush()
                output = subprocess.check_output(
                    cmd + ["--media-type", media, "--in-file", data.name], text=True)
        if not output.strip() and method == "DELETE":
            return None
        result = json.loads(output)
        return {"value": result} if isinstance(result, list) else result


    def request(path, body=None, method=None):
        # Use the DevOps extension's organization-aware authentication for
        # team settings. Keep explicit PAT runs independent of Azure CLI.
        if not pat and path.endswith("/_apis/work/teamsettings/iterations"):
            team = unquote(path.split("/", 1)[0])
            options = ["--org", "https://dev.azure.com/" + segment(org),
                       "--project", project, "--team", team, "--detect", "false"]
            cmd = ["az", "boards", "iteration", "team"]
            if body is None:
                output = subprocess.check_output(
                    cmd + ["list", *options, "-o", "json"], text=True)
                rows = json.loads(output)
                if not isinstance(rows, list):
                    raise ValueError("Unexpected Azure Boards iteration list")
                return {"value": rows}
            subprocess.run(cmd + ["add", "--id", body["id"], *options,
                                  "-o", "none"], check=True)
            return None

        if not pat and path.startswith("_apis/wit/workitems") and body is None:
            # Use the dedicated commands so CLI routing cannot select the create template.
            options = ["--org", "https://dev.azure.com/" + segment(org), "--detect", "false"]
            cmd = ["az", "boards", "work-item"]
            if path.startswith("_apis/wit/workitems?ids="):
                ids = path.split("=", 1)[1].split(",")
                return {"value": [request("_apis/wit/workitems/" + str(int(i))) for i in ids]}
            item_id = str(int(path.partition("?")[0].split("/")[-1]))
            if method == "DELETE":
                subprocess.run(cmd + ["delete", "--project", project, "--id", item_id, "--yes", *options],
                               check=True)
                return None
            return json.loads(subprocess.check_output(
                cmd + ["show", "--id", item_id, *options, "-o", "json"], text=True))

        if not pat:
            if not path.startswith(("_apis/wit/", "_apis/work/plans")):
                raise ValueError("Unsupported API path: " + path)
            return invoke_api(path, body, method)

        url = base + "/" + path
        url += ("&" if "?" in path else "?") + "api-version=7.1"
        headers = {"Authorization": auth, "Accept": "application/json",
                   "X-TFS-FedAuthRedirect": "Suppress",
                   "Content-Type": "application/json-patch+json"
                   if isinstance(body, list) else "application/json"}
        data = None if body is None else json.dumps(body).encode()
        req = urllib.request.Request(url, data, headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=45) as response:
                if response.status == 204:
                    return None
                return json.load(response)
        except urllib.error.HTTPError as exc:
            try:
                detail = json.load(exc).get("message", exc.reason)
            except ValueError:
                detail = exc.reason
            raise RuntimeError(f"{exc.code} {path}: {detail}") from None
    return request


def deploy(api, project, team, start, apply):
    wit = "_apis/wit/"
    root = wit + "classificationnodes/iterations"
    team_path = segment(team) + "/_apis/work/teamsettings/iterations"
    types = {t["name"] for t in api(wit + "workitemtypes")["value"]}
    if not {"Epic", "Issue", "Task"} <= types or "User Story" in types:
        raise ValueError("Use a Basic process project")
    nodes = {n["name"].lower(): n for n in api(root + "?$depth=1").get("children", [])}
    selected = {i["id"] for i in api(team_path)["value"]}
    folder = wit + "queries/My%20Queries"
    saved = {q["name"].lower() for q in api(folder + "?$depth=1").get("children", [])}
    where = f"[System.TeamProject] = @project AND [System.Tags] CONTAINS '{TAG}'"
    result = api(wit + "wiql", {"query": "SELECT [System.Id] FROM WorkItems WHERE " + where})
    existing = {}
    ids = [str(w["id"]) for w in result["workItems"]]
    for offset in range(0, len(ids), 100):
        for w in api(wit + "workitems?ids=" + ",".join(ids[offset:offset+100]))["value"]:
            f = w["fields"]
            if TAG not in [s.strip() for s in f["System.Tags"].split(";")]:
                continue
            key = (f["System.WorkItemType"], f["System.Title"])
            if key in existing:
                raise ValueError(f"Duplicate tagged items: {key}")
            existing[key] = w

    names = [f"Student Lab Sprint {i}" for i in range(1, 4)]
    def read_dates(node):
        attrs = {k.lower(): v for k, v in (node.get("attributes") or {}).items()}
        return {k: str(attrs[k.lower()])[:10] for k in ("startDate", "finishDate")
                if attrs.get(k.lower())}

    # A shallow tree may omit dates. Check every lab node before writing.
    known = {}
    for i, name in enumerate(names):
        node = nodes.get(name.lower())
        if not node:
            continue
        dates = read_dates(node)
        if len(dates) < 2:
            detail = api(root + "/" + segment(node["name"]))
            if detail.get("identifier") != node["identifier"]:
                raise ValueError(f"Unexpected iteration returned for {name}")
            dates.update(read_dates(detail))
        known[name] = dates
        for field, value in dates.items():
            offset = i * 14 + (13 if field == "finishDate" else 0)
            anchor = dt.date.fromisoformat(value) - dt.timedelta(days=offset)
            if start and start != anchor:
                raise ValueError(f"Dates conflict for {name}. Check the iteration or omit --start.")
            start = anchor
    if known and start is None:
        print("Undated lab sprints: using Monday on or after today. Override with --start YYYY-MM-DD.")
    today = dt.date.today()
    start = start or today + dt.timedelta(days=(-today.weekday()) % 7)
    for i, name in enumerate(names):
        day = start + dt.timedelta(days=i*14)
        dates = {"startDate": day.isoformat(),
                 "finishDate": (day + dt.timedelta(days=13)).isoformat()}
        node = nodes.get(name.lower())
        repair = node and len(known[name]) < 2
        print("Set missing dates" if repair else "Reuse" if node else "Create",
              name, *dates.values())
        if apply and not node:
            node = api(root, {"name": name, "attributes": dates})
        elif apply and repair:
            api(root + "/" + segment(node["name"]), {"attributes": dates}, method="PATCH")
        if not node or node["identifier"] not in selected:
            print("  Add to team", team)
            if apply:
                api(team_path, {"id": node["identifier"]})

    def item(kind, title, description, iteration, priority, parent=None, **extra):
        old = existing.get((kind, title))
        print("Reuse" if old else "Create", kind, title, old["id"] if old else "")
        if old or not apply:
            return old
        fields = {"System.Title": title, "System.Description": description,
                  "System.Tags": TAG, "System.IterationPath": iteration,
                  "Microsoft.VSTS.Common.Priority": priority, **extra}
        patch = [{"op": "add", "path": "/fields/" + k, "value": v}
                 for k, v in fields.items()]
        if parent:
            patch.append({"op": "add", "path": "/relations/-",
                          "value": {"rel": "System.LinkTypes.Hierarchy-Reverse",
                                    "url": parent["url"]}})
        created = api(wit + "workitems/$" + kind, patch)
        print("  AB#" + str(created["id"]))
        return created

    epic = item("Epic", "Student Management System", "Manage student accounts.", project, 1)
    for i, (title, description, tasks) in enumerate(FEATURES):
        path = project + "\\" + names[i]
        priority = 2 if i == 2 else 1
        issue = item("Issue", title, description, path, priority, epic,
                     **{"Microsoft.VSTS.Scheduling.Effort": 5 if i else 3})
        for task in tasks:
            item("Task", task, description, path, priority, issue,
                 **{"Microsoft.VSTS.Scheduling.RemainingWork": 4})

    first = (project + "\\" + names[0]).replace("'", "''")
    queries = {
        "Pending Issues": "[System.WorkItemType] = 'Issue' AND [System.State] = 'To Do'",
        "My Work": "[System.AssignedTo] = @Me",
        "Completed Issues": "[System.WorkItemType] = 'Issue' AND [System.State] = 'Done'",
        "High Priority": "[Microsoft.VSTS.Common.Priority] = 1",
        "Sprint 1 Tasks": f"[System.WorkItemType] = 'Task' AND [System.IterationPath] = '{first}'",
    }
    for title, condition in queries.items():
        name = "Student Lab - " + title
        if name.lower() in saved:
            print("Keep query", name)
            continue
        print("Create query", name)
        if apply:
            api(folder, {"name": name, "wiql": "SELECT [System.Id], [System.Title], "
                         "[System.State] FROM WorkItems WHERE " + where + " AND " + condition})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--org", default="cloudnautic")
    parser.add_argument("--project", default="project")
    parser.add_argument("--team")
    parser.add_argument("--start", type=dt.date.fromisoformat, metavar="YYYY-MM-DD",
                        help="Optional first sprint date. Defaults to existing schedule or Monday on or after today.")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    team = args.team or args.project + " Team"
    print("APPLY" if args.apply else "PREVIEW", args.org, args.project, team)
    try:
        deploy(api_client(args.org, args.project), args.project, team, args.start, args.apply)
    except (RuntimeError, OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Stopped: {error}. Check Azure CLI login, project and permissions.")
