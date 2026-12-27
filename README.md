# Azure Boards Basics

Practice planning a **Student Management System** in Azure DevOps. Start with a student login requirement and follow it from the backlog to a completed board card.

**Lab goal** — 1 Epic, 3 Issues, 5 Tasks, 3 sprints, 5 saved queries and 1 delivery plan.

Use a project with the **Basic** process and permission to edit work items. The examples use project `project` and team `project Team`. Substitute your own names. Ask a team administrator for help if sprint settings are unavailable.

## Choose your setup

**Azure Boards** is the part of Azure DevOps where teams plan work, assign responsibilities and track progress. In this lab, you track the work needed to build a student application. The scripts create planning records only.

| Concept | Meaning | Lab example |
|---|---|---|
| Organization | Groups related Azure DevOps projects | `cloudnautic` |
| Project | Workspace for a product or initiative | `project` |
| Team | People who share a board and backlog | `project Team` |
| Process | Defines the available work item types and states | Basic |

### What you will build

Read the diagram from top to bottom. The Epic groups three student features. Each Issue describes one feature, and its Tasks describe the work needed to deliver it.

```mermaid
flowchart TD
    E["Epic · Student Management System"] --> L["Issue · Student Login"]
    E --> R["Issue · Student Registration"]
    E --> D["Issue · Student Dashboard"]
    L --> A["Task · Create login form"]
    L --> B["Task · Validate credentials"]
    R --> C["Task · Create registration form"]
    R --> F["Task · Save student record"]
    D --> G["Task · Display student details"]
```

| Path | Start here | Continue with |
|---|---|---|
| A · Automated | [Run the scripts](#how-to-run-the-deployment-scripts) to create the sprints, linked work items and queries. | [Backlogs](#2-backlogs) |
| B · Manual | [Prepare sprints](#manual-setup) and [create work items](#1-work-items) in the portal. No CLI required. | [Backlogs](#2-backlogs) |

Choose one path to avoid duplicate work items. Both paths use the same exercises, from prioritizing Issues to reviewing reports.

[Command reference](#command-reference) · [Troubleshooting](#troubleshooting) · [Cleanup](#clean-up-the-lab)

## How to run the deployment scripts

**Preview** reads the project and lists proposed changes. **Apply** creates missing lab records. For example, if Student Login already exists with the expected type, title and lab tag, the script reuses it.

### How preview and deployment differ

```mermaid
flowchart TD
    A["Sign in and select the project"] --> B["Preview with deploy.py or deploy.sh"]
    B --> C{"Correct project, team and dates?"}
    C -->|No| D["Adjust the command options"]
    D --> B
    C -->|Yes| E["Run the same command with --apply"]
    E --> F["Create or reuse three team sprints"]
    F --> G["Create or reuse nine linked work items"]
    G --> H["Save missing personal queries"]
    H --> I["Preview again to verify"]
```

| Option | Example | Effect |
|---|---|---|
| `--org` | `cloudnautic` | Selects the Azure DevOps organization |
| `--project` | `project` | Selects the existing Basic project |
| `--team` | `"project Team"` | Selects the team for sprint planning |
| `--start` | `2027-01-04` | Sets the first day of three consecutive two-week sprints |
| `--apply` | `bash deploy.sh --apply` | Writes changes to Azure DevOps |

**Default destination** — `cloudnautic` → `project` → `project Team`. The project and team must already exist. If you use another project, follow **Choose another destination** below before running the preview.

### Step 1. Check prerequisites

Install [Git](https://git-scm.com/downloads), [Python 3.9 or later](https://www.python.org/downloads/) and [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli). No pip packages or Azure DevOps CLI extension are needed.

```bash
git --version
python3 --version
az version
```

On Windows, use `python --version` in PowerShell. Your Azure DevOps account needs permission to create iterations, manage team iterations, edit work items and save personal queries.

### Step 2. Get the scripts

For a **first run**, open Terminal or PowerShell and run these commands.

```bash
git clone https://github.com/atulkamble/azure-boards-basics.git
cd azure-boards-basics
```

For an **existing clone**, open a terminal inside the repository and run only this command.

```bash
git pull --ff-only
```

### Step 3. Sign in

```bash
az login --allow-no-subscriptions
```

Choose the account that can open the Azure DevOps project. If `AZURE_DEVOPS_EXT_PAT` is set, the script uses that token instead. To use your CLI login, clear it with `unset AZURE_DEVOPS_EXT_PAT` in Bash or Zsh, or `Remove-Item Env:AZURE_DEVOPS_EXT_PAT` in PowerShell. Never commit a token.

### Step 4. Preview, then apply

Preview reads Azure DevOps without creating resources. Check the destination, sprint dates and proposed changes before running the second command. **Only run one platform's instructions.**

**macOS or Linux**

```bash
bash deploy.sh
```

```bash
bash deploy.sh --apply
```

**Windows PowerShell**

```powershell
python deploy.py
```

```powershell
python deploy.py --apply
```

**Choose another destination**

Replace the example values. Use `python` instead of `python3` on Windows. Omit `--start` to use the automatic schedule.

```bash
python3 deploy.py --org myorg --project Demo --team "Demo Team" --start 2027-01-04
```

After reviewing the preview, repeat with the same options and add `--apply`.

```bash
python3 deploy.py --org myorg --project Demo --team "Demo Team" --start 2027-01-04 --apply
```

### Step 5. Verify the deployment

Match the IDs printed as `AB#<id>` during creation with the titles below. The Epic uses the project root. The script sets each Task’s sprint and priority to match its parent Issue at creation.

| Type | Title | Iteration Path | Priority | Estimate |
|---|---|---|---|---|
| Epic | Student Management System | `project` | 1 | — |
| Issue | Student Login | `project\Student Lab Sprint 1` | 1 | 3 points |
| Task | Create login form | `project\Student Lab Sprint 1` | 1 | 4 hours |
| Task | Validate credentials | `project\Student Lab Sprint 1` | 1 | 4 hours |
| Issue | Student Registration | `project\Student Lab Sprint 2` | 1 | 5 points |
| Task | Create registration form | `project\Student Lab Sprint 2` | 1 | 4 hours |
| Task | Save student record | `project\Student Lab Sprint 2` | 1 | 4 hours |
| Issue | Student Dashboard | `project\Student Lab Sprint 3` | 2 | 5 points |
| Task | Display student details | `project\Student Lab Sprint 3` | 2 | 4 hours |

The script sets `StudentBoardsLabV1` on all nine items. Azure DevOps supplies the default state and area. The script leaves Assigned To unset. The `--team` option selects the team for sprint membership. Work item matching and cleanup span the project.

| Where to look | Expected after a fresh deployment |
|---|---|
| Backlogs → Epics | 1 Student Management System Epic |
| Boards → Issues | 3 lab Issues in To Do |
| Sprints → Taskboard | 2 login Tasks, 2 registration Tasks and 1 dashboard Task across the three sprints |
| Queries → My Queries | 5 queries starting with Student Lab - |
| Delivery Plans | Create the plan yourself in [section 6](#6-delivery-plans) |

Run the same preview again without `--apply`. Expect **Reuse** for the sprints and work items and **Keep query** for the saved queries.

- The script creates **Student Lab Sprint 1**, **Student Lab Sprint 2** and **Student Lab Sprint 3**. On a fresh run without `--start`, the first sprint starts today if Monday or next Monday otherwise. The script also creates 9 linked work items and 5 personal queries filtered by the tag `StudentBoardsLabV1`. Use these sprint names throughout the exercises below. Skip manual creation of those resources.
- Check **Boards → Sprints** for two tasks in the first lab sprint and **Queries → My Queries** for five Student Lab queries. The My Work query can be empty until you assign yourself an item.
- Set assignments, capacity, backlog order, card states and the Delivery Plan manually. Use the existing Analytics views.
- Reruns reuse matching sprint dates, tagged items by type and title, and personal queries by name. Existing items are left unchanged. Avoid simultaneous runs or renaming items before rerunning. If interrupted, preview again before applying. Changes are saved individually.
- Run `python3 -m unittest test_deploy` for an offline simulation of preview, creation, parent links and repeat deployment.

**Next** — Go directly to [Backlogs](#2-backlogs). The next two sections are for manual setup only.

## Manual setup

For a manual-only lab, use the three names below in a dedicated project or substitute your own sprint names throughout. Ask your team administrator to create and select them for the team if needed. In a shared project, use dedicated lab sprints to avoid changing another team's schedule.

Open **Boards → Sprints**, select **Student Lab Sprint 1 → Set dates** and enter the dates. Repeat for the other sprints. Use these sample dates or start with your next Monday.

| Sprint | Start | End | Expected result |
|---|---|---|---|
| Student Lab Sprint 1 | 28 Dec 2026 | 10 Jan 2027 | Students can sign in |
| Student Lab Sprint 2 | 11 Jan 2027 | 24 Jan 2027 | New students can register |
| Student Lab Sprint 3 | 25 Jan 2027 | 7 Feb 2027 | Students can view their details |

## 1. Work items

A **work item** is a record with a unique ID, a title and a state. A **parent–child link** shows how a larger goal breaks down into smaller pieces.

| Basic process type | Question it answers | Example |
|---|---|---|
| Epic | What larger goal are we working toward? | Student Management System |
| Issue | What should a user be able to do? | Sign in with an email and password |
| Task | What specific work will deliver that capability? | Create the login form |

In the Basic process, an **Issue** can describe a feature, a problem or another piece of work. Student Login is a feature.

Open **Boards → Work items → New Work Item**. Create the Epic first, then the Issues, then the Tasks. Save each item and note its ID.


Follow the [hierarchy diagram](#choose-your-setup) above.

For each child, select **Add link → Existing item → Parent**, enter the parent ID and save. For example, link **Create login form** to **Student Login**.

### Fields to fill in

For manual setup, copy the titles, priorities and estimates from the [deployment table](#step-5-verify-the-deployment). Use `StudentManual` on each manual item to keep it separate from scripted cleanup.

| Field | Example | What it tells the team |
|---|---|---|
| Title | Student Login | What to build |
| Description | Students can sign in with email and password. Invalid credentials show an error. | How to check the result |
| Assigned To | Leave blank until section 2 | Who owns the work |
| State | To Do | Current progress |
| Area Path | `project` | Which team area owns it |
| Iteration Path | `project\Student Lab Sprint 1` | When to work on it |
| Priority | 1 | Importance, with 1 highest |
| Tags | `StudentManual` | How to group related items |
| Parent link | Student Management System | Which larger item contains this Issue |
| Effort on an Issue | 3 points | Relative size |
| Remaining Work on a Task | 4 hours | Time still needed |

## 2. Backlogs

A **backlog** is an ordered list of work the team plans to deliver. **Priority** tells you how important an item is. **Backlog order** tells you which item to pick up first.

Student Login and Student Registration both have priority 1. The team places Login first so it can test sign-in with an existing account.

**Both paths resume here.** Assign Student Login to yourself so it appears in My Work.

Open **Boards → Backlogs → project Team → Issues**. Drag the existing Issues into this order. Verify that each Issue and its Tasks share the same sprint.

| Order | Issue | Priority | Effort | Sprint |
|---|---|---|---|---|
| 1 | Student Login | 1 | 3 | Student Lab Sprint 1 |
| 2 | Student Registration | 1 | 5 | Student Lab Sprint 2 |
| 3 | Student Dashboard | 2 | 5 | Student Lab Sprint 3 |

## 3. Sprints

A **sprint** is a short period set aside for planned work. The **Iteration Path** assigns an item to a sprint. The **Area Path** groups work by team or product area.

**Capacity** is the time people have available. **Remaining Work** estimates how much time a Task still needs. A **burndown chart** shows how that remaining work changes over the sprint.

### Can one person finish the login tasks?

| Measure | Calculation | Example |
|---|---|---|
| Available capacity | 10 working days × 6 hours | 60 hours |
| Login tasks | 4 hours for the form + 4 hours for validation | 8 hours |
| Unallocated capacity | 60 hours − 8 hours | 52 hours |

This example assumes one person owns both Tasks and has no other work or days off. The Issue’s 3 effort points describe relative size. Use Task hours for the capacity calculation.

Open **Boards → Sprints** and select the first lab sprint.

- **Backlog** — Check that Student Login appears in Student Lab Sprint 1.
- **Capacity** — Select your name, choose Development and enter 6 hours per day. Ten working days with no days off give 60 hours.
- **Taskboard** — Move Create login form to Doing. Update Remaining Work as you progress.
- **Analytics** — Review the burndown chart as remaining work decreases.

## 4. Boards

A **Kanban board** displays work as cards in columns. A card represents a work item, and its column shows where it is in the workflow.

**Work in progress (WIP)** counts cards in a column such as Doing. A **WIP limit** helps the team spot when too many items are underway at once.

### Student Login from start to finish

```mermaid
flowchart TD
    A["To Do · Student Login"] --> B["Doing · Build the form and validate credentials"]
    B --> C{"Do both login checks pass?"}
    C -->|No| D["Keep the Issue in Doing and fix the failed check"]
    D --> C
    C -->|Yes| E["Mark both Tasks Done with zero hours left"]
    E --> F["Move Student Login to Done"]
```

| Test case | Expected result |
|---|---|
| Registered email and correct password | Student signs in |
| Registered email and wrong password | An error appears and access is denied |

Use the **sprint Taskboard** for individual Tasks and the **Issues board** for the parent Issue.

Open **Boards → Boards → Issues**. Drag **Student Login** from **To Do** to **Doing**. For this simulation, mark both login Tasks **Done** and set Remaining Work to zero. Assume valid and invalid login checks passed, then move the Issue to **Done**. Move Student Registration to **Doing** to match the example.

| To Do | Doing | Done |
|---|---|---|
| Student Dashboard | Student Registration | Student Login |

This example shows the board after registration work starts. **0/5** on Doing means zero cards against a work-in-progress limit of five.

## 5. Queries

A **query** finds work items that match conditions. A saved query stores the conditions, so running it again shows the latest matches.

For example, Student Login leaves Pending Issues when it moves to Doing. It appears in Completed Issues when it reaches Done. `@Me` means the signed-in user, and `@Project` means the current project.

**Automated setup** — Open **Boards → Queries → My Queries** and run the five saved queries beginning with **Student Lab -**. They already filter by the lab tag and use the deployed sprint names.

**Manual setup** — Open **Boards → Queries → New query**. Choose **Flat list of work items**. Keep `Team Project = @Project` and add `Tags Contains StudentManual`. Use the short query names in the second column. Add the conditions below with **And**. Run and save each query separately under **My Queries**.

| Saved by deploy.py | Manual name | Additional conditions |
|---|---|---|
| Student Lab - Pending Issues | Pending Issues | `Work Item Type = Issue` and `State = To Do` |
| Student Lab - My Work | My Work | `Assigned To = @Me` |
| Student Lab - Completed Issues | Completed Issues | `Work Item Type = Issue` and `State = Done` |
| Student Lab - High Priority | High Priority | `Priority = 1` |
| Student Lab - Sprint 1 Tasks | Sprint 1 Tasks | `Work Item Type = Task` and `Iteration Path = project\Student Lab Sprint 1` |

For a different project, replace `project` in the iteration path with the actual project name. The scripted queries use `Team Project = @Project` and `Tags Contains StudentBoardsLabV1`.

**Check your results** — After the login exercise, Completed Issues should include Student Login. Sprint 1 Tasks should include both login tasks. Use **Shared Queries** for team access and **Favorites** for shortcuts.

## 6. Delivery Plans

A **Delivery Plan** places work from one or more team backlogs on a calendar. Use it to see when features are scheduled and where work overlaps. In this lab, the plan shows Login before Registration.

### Example release timeline

```mermaid
gantt
    title Student Management System · Sample schedule
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Sprint 1
    Student Login         :login, 2026-12-28, 14d
    section Sprint 2
    Student Registration  :reg, after login, 14d
    section Sprint 3
    Student Dashboard     :dash, after reg, 14d
```

Each bar shows the sprint assigned to an Issue. This example follows the manual setup dates. For a scripted deployment, use the dates printed by your preview.

Open **Boards → Delivery Plans → New plan**.

| Field | Value |
|---|---|
| Name | Student Application Release Plan |
| Description | Track login, registration and dashboard delivery |
| Project | project |
| Team | project Team |
| Backlog level | Issues |

Select **Create**. Navigate to your sprint dates and check for one Issue per sprint. If cards are missing, verify the team's selected iterations, sprint dates and each Issue's Iteration Path.

## 7. Analytics views

An **Analytics view** selects work item data for reporting in Power BI. A **snapshot** shows the work at one point in time. **History** lets you compare snapshots, such as the number of open Issues each day.

| Question | Open | What to check |
|---|---|---|
| What should we build next? | Backlogs | Issue order |
| What is in progress now? | Boards | Cards in Doing |
| How much work remains this sprint? | Sprints → Taskboard | Remaining Work on Tasks |
| Which Issues are complete? | Queries | Completed Issues results |
| When is a feature planned? | Delivery Plans | Issue placement by sprint |
| How has progress changed? | Analytics views | Historical data for reporting |

Open **Boards → Analytics views → All**. Choose a view for your Power BI report.

| View | Question |
|---|---|
| Issues – Today | Which Issues are open? |
| Tasks – Today | Who owns each Task? |
| Issues – Last 30 days | How did Issue states change? |
| Work Items – All history by month | How has the workload changed over time? |

Useful report fields include Work Item ID, Title, State, Assigned To, Priority, Iteration Path, Created Date and Changed Date.

## Quick revision

- **Epic → Issue → Task** groups a goal, a requirement and an action.
- **Backlog** gives the work order. **Board** shows progress. **Sprint** sets the time window.
- **Effort** compares Issue sizes. **Capacity** and **Remaining Work** help plan time.
- **Queries** find matching items. **Delivery Plans** show the schedule. **Analytics views** supply reporting data.
- **Empty board?** Clear filters, check the selected team and Area Path, and look for Tasks on the sprint Taskboard.
- **GitHub integration** — With a connected repository, include `AB#123` in a commit message to link work item 123. Replace 123 with your actual ID. The reference alone does not move the card to Doing.

[Microsoft Learn · Azure Boards](https://learn.microsoft.com/en-us/azure/devops/boards/) · [Process comparison](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/guidance/choose-process) · [Delivery Plans](https://learn.microsoft.com/en-us/azure/devops/boards/plans/review-team-plans)

## Command reference

Run one command at a time from the repository folder after signing in. The defaults target **cloudnautic / project**. Review each preview before using `--apply`.

| Action | macOS or Linux | Windows PowerShell |
|---|---|---|
| Preview deployment | `bash deploy.sh` | `python deploy.py` |
| Create lab resources | `bash deploy.sh --apply` | `python deploy.py --apply` |
| Preview cleanup | `bash delete.sh` | `python delete.py` |
| Request cleanup confirmation | `bash delete.sh --apply` | `python delete.py --apply` |

**Cleanup searches all teams in the project.** Check the listed IDs before typing `DELETE`. Sprint dates and team iterations stay in place.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Cannot find deploy.sh or deploy.py | Run the command from the folder containing README.md and both scripts. |
| 401 or 403 | Check the active account, any token override and project permissions. |
| 404 | Check organization, project and team names. Pass the organization name without the URL. |
| Sprint dates conflict | Review the existing lab dates and retry without `--start` to reuse them. |

## Clean up the lab

**Cleanup** removes practice records after the exercise. The **Recycle Bin** lets you restore deleted work items. Save a separate copy of any personal query you want to keep before cleanup.

**Manual setup** — Remove only the practice items, queries and plan you created, using their IDs or names in the portal. Leave shared sprints unchanged.

**Automated setup** — Use the deploying account with permission to delete work items and personal queries. The cleanup script covers the tagged work items and matching personal queries. Remove the practice delivery plan separately if you no longer need it.

Sign in with the account that deployed the lab. Work from the repository folder. If your clone predates the cleanup scripts, run `git pull --ff-only` first.

### 1. Preview cleanup

```mermaid
flowchart TD
    A["Preview project-wide matches"] --> B{"Does every ID belong to this lab?"}
    B -->|No| C["Stop and review the matches"]
    B -->|Yes| D["Run cleanup with --apply"]
    D --> E{"Type DELETE?"}
    E -->|No| F["Cancel without changes"]
    E -->|Yes| G["Recycle Tasks, then Issues, then the Epic"]
    G --> H["Delete matching personal queries"]
    H --> I["Preview again and check for zero matches"]
```

Use the same organization and project as deployment. Cleanup ignores team boundaries and does not accept `--team` or `--start`.

| Destination | macOS or Linux | Windows PowerShell |
|---|---|---|
| Default | `bash delete.sh` | `python delete.py` |
| Custom example | `bash delete.sh --org myorg --project Demo` | `python delete.py --org myorg --project Demo` |

A fresh, unchanged lab should show **9 work items and 5 personal queries**. Check every ID, especially in a shared project.

### 2. Confirm cleanup

Repeat your preview command with `--apply` appended. Keep the same destination flags. Type `DELETE` only if every listed resource belongs to your lab. Press Enter without typing anything to cancel.

| Resource | Result |
|---|---|
| Tagged Tasks, Issues and Epic | Moved to the Recycle Bin, children first |
| Matching queries under My Queries | Deleted. Save a copy of any customizations first. |
| Sprints, team iterations, delivery plans and shared queries | Preserved |

Work items must have the exact `StudentBoardsLabV1` tag and original type and title. Renamed or untagged items remain. Duplicate matches stop cleanup. Another user's matching item can still qualify. Personal queries must match a lab query name and contain the lab tag in their WIQL.

### 3. Verify cleanup

Repeat the preview without `--apply`. Expect `0 work items, 0 queries. Sprints retained.` after a complete cleanup. If interrupted, earlier deletions still apply. Review the remaining matches before retrying. To recover work items, open **Boards → Work items → Recycle Bin**.

Run `python3 -m unittest test_delete test_deploy` to simulate both workflows offline. On Windows use `python` instead of `python3`.
