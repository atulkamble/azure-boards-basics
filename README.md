# Azure Boards Basics

Practice planning a **Student Management System** in Azure DevOps. Start with a student login requirement and follow it from the backlog to a completed board card.

**Lab goal** — 1 Epic, 3 Issues, 5 Tasks, 3 sprints, 5 saved queries and 1 delivery plan.

Use a project with the **Basic** process and permission to edit work items. The examples use project `project` and team `project Team`. Substitute your own names. Ask a team administrator for help if sprint settings are unavailable.

## Deploy the lab directly

Use Python 3.9+ and Azure CLI with access to the existing Basic project. The account needs permission to create iterations, manage team iterations, edit work items and save personal queries.

```bash
git clone https://github.com/atulkamble/azure-boards-basics.git
cd azure-boards-basics
az login --allow-no-subscriptions
bash deploy.sh          # Preview against cloudnautic / project / project Team
bash deploy.sh --apply  # Create the lab
```

On Windows use `python deploy.py` and `python deploy.py --apply` after signing in. An existing `AZURE_DEVOPS_EXT_PAT` takes precedence over Azure CLI login. Keep tokens out of source control.

For another project, preview with `python3 deploy.py --org myorg --project Demo --team "Demo Team" --start 2027-01-04`. Repeat with the same arguments and append `--apply` to create resources.

- The script creates **Student Lab Sprint 1–3** starting on Monday (today or next Monday), 9 linked work items and 5 personal queries filtered by the tag `StudentBoardsLabV1`. Use these sprint names throughout the exercises below. Skip manual creation of those resources.
- Check **Boards → Sprints** for two tasks in the first lab sprint and **Queries → My Queries** for five Student Lab queries. Items start unassigned. Assign one to yourself to populate My Work.
- Set capacity, backlog order, card states and the Delivery Plan manually. Use the existing Analytics views.
- Reruns reuse matching sprint dates, tagged items by type and title, and personal queries by name. Existing items are left unchanged. Avoid simultaneous runs or renaming items before rerunning. If interrupted, preview again before applying. Changes are saved individually.
- Run `python3 -m unittest test_deploy` for an offline simulation of preview, creation, parent links and repeat deployment.

## 1. Work items

Open **Boards → Work items → New Work Item**. Create the Epic first, then the Issues, then the Tasks. Save each item and note its ID.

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

For each child, select **Add link → Existing item → Parent**, enter the parent ID and save. For example, link **Create login form** to **Student Login**.

### Fields to fill in

| Field | Example | What it tells the team |
|---|---|---|
| Title | Student Login | What to build |
| Description | Students can sign in with email and password. Invalid credentials show an error. | How to check the result |
| Assigned To | Your name | Who owns the work |
| State | To Do | Current progress |
| Area Path | `project` | Which team area owns it |
| Iteration Path | `project\Sprint 1` | When to work on it |
| Priority | 1 | Importance, with 1 highest |
| Tags | Frontend, Login | How to group related items |
| Parent link | Student Management System | Which larger item contains this Issue |
| Effort on an Issue | 3 points | Relative size |
| Remaining Work on a Task | 4 hours | Time still needed |

## 2. Backlogs

Open **Boards → Backlogs → project Team → Issues**. Drag the existing Issues into this order. Assign each Issue and its Tasks to the same sprint.

| Order | Issue | Priority | Effort | Sprint |
|---|---|---|---|---|
| 1 | Student Login | 1 | 3 | Sprint 1 |
| 2 | Student Registration | 1 | 5 | Sprint 2 |
| 3 | Student Dashboard | 2 | 5 | Sprint 3 |

## 3. Sprints

Open **Boards → Sprints**, select **Sprint 1 → Set dates** and enter the dates. Repeat for the other sprints. Use these sample dates or start with your next Monday.

| Sprint | Start | End | Expected result |
|---|---|---|---|
| Sprint 1 | 28 Dec 2026 | 10 Jan 2027 | Students can sign in |
| Sprint 2 | 11 Jan 2027 | 24 Jan 2027 | New students can register |
| Sprint 3 | 25 Jan 2027 | 7 Feb 2027 | Students can view their details |

- **Backlog** — Check that Student Login appears in Sprint 1.
- **Capacity** — Select your name, choose Development and enter 6 hours per day. Ten working days with no days off give 60 hours.
- **Taskboard** — Move Create login form to Doing. Update Remaining Work as you progress.
- **Analytics** — Review the burndown chart as remaining work decreases.

## 4. Boards

Open **Boards → Boards → Issues**. Drag **Student Login** from **To Do** to **Doing**. Once both login tasks are complete, test a valid and an invalid login before moving the Issue to **Done**.

| To Do | Doing | Done |
|---|---|---|
| Student Dashboard | Student Registration | Student Login |

This example shows the board after registration work starts. **0/5** on Doing means zero cards against a work-in-progress limit of five.

## 5. Queries

Open **Boards → Queries → New query**. Choose **Flat list of work items**. Keep `Team Project = @Project`. Add the conditions below with **And**. Run and save each query separately under **My Queries**.

| Save as | Conditions |
|---|---|
| Pending Issues | `Work Item Type = Issue` and `State = To Do` |
| My Work | `Assigned To = @Me` |
| Completed Issues | `Work Item Type = Issue` and `State = Done` |
| High Priority | `Priority = 1` |
| Sprint 1 Tasks | `Work Item Type = Task` and `Iteration Path = project\Sprint 1` |

**Check your results** — After the login exercise, Completed Issues should include Student Login. Sprint 1 Tasks should include both login tasks. Use **Shared Queries** for team access and **Favorites** for shortcuts.

## 6. Delivery Plans

Open **Boards → Delivery Plans → New plan**.

| Field | Value |
|---|---|
| Name | Student Application Release Plan |
| Description | Track login, registration and dashboard delivery |
| Project | project |
| Team | project Team |
| Backlog level | Issues |

Select **Create**. Navigate to the sample dates and check for one Issue per sprint. If cards are missing, verify the team's selected iterations, sprint dates and each Issue's Iteration Path.

## 7. Analytics views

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
