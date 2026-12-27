# Azure Boards Basics

Learn Azure Boards by following **Student Login** from a new requirement to a completed feature. You’ll plan the work, update the board and check the result with a saved query. The Boards exercises work independently of the optional demo.

### Run Student Login, Registration and Dashboard

From the cloned repository, run [server.py](server.py) with Python 3. No extra packages are required.

```bash
python3 server.py
```

1. Open [the local portal](http://127.0.0.1:8000) and choose **Create student account**.
2. Enter a sample name, email and password of at least 8 characters. Select **Register**.
3. Sign in to open **Student dashboard**. Verify your name and email. Tick a sprint exercise and check that the progress bar advances. Sign out to clear the profile and checklist. Refreshing also resets the checklist. These checks do not update Azure Boards.
4. Try a duplicate email and a wrong password. Both should show errors.

SQLite keeps accounts in memory across refreshes and sign-outs. Press **Ctrl+C** to stop the server and erase registrations. Each start restores the demo account (`student@example.com` / `Sprint1!`). Passwords are stored as salted hashes. Use sample data only. This local exercise has no protected sessions and does not change Azure Boards.

Opening [index.html](index.html) directly supports only the original demo login.

**Start with an existing Azure DevOps project that uses the Basic process.** Choose one setup method, then follow the same exercises.

| Choose | What you do |
|---|---|
| [A. Run the scripts](#scripted-setup) | Create the sprints, work items and queries from your terminal. |
| [B. Use the portal](#manual-setup) | Create each item yourself in Azure Boards. No command line needed. |

**Quick commands** · [Preview](#preview) · [Create All and Verify](#create-all-and-verify) · [Query examples](#query-examples) · [Delete All](#delete-all)

Already deployed? [Update and verify](#existing-lab) · [Start the exercises](#practice-in-azure-boards) · [Find a command](#command-reference) · [Fix a problem](#troubleshooting) · [Clean up](#clean-up-the-lab)

## Create All

A **sprint** is a fixed period in which a team works toward a specific goal. In this lab, each sprint lasts two weeks.

The goal of Student Lab Sprint 1 is to let students sign in. The team breaks the **Student Login** Issue into two Tasks, **Create login form** and **Validate credentials**.

The commands below use `--start 2026-12-28` to reproduce this classroom schedule. Each sprint lasts 14 days, including the finish date.

| Sprint | Start | Finish | Issue |
|---|---|---|---|
| Student Lab Sprint 1 | 28 Dec 2026 | 10 Jan 2027 | Student Login |
| Student Lab Sprint 2 | 11 Jan 2027 | 24 Jan 2027 | Student Registration |
| Student Lab Sprint 3 | 25 Jan 2027 | 7 Feb 2027 | Student Dashboard |

Use the same start date for preview and apply. For a different batch, change both dates to your first sprint’s start date in `YYYY-MM-DD` format. If your existing lab already uses another schedule, omit `--start` from both commands to keep it. A conflicting date stops deployment.

Run from the cloned repository after [installing the tools and signing in](#1-get-the-scripts-and-sign-in). These examples use **cloudnautic → project → project Team**. For another destination, keep the same [custom flags](#2-preview-before-you-apply) throughout.

### Preview

On macOS or Linux, run this block first. Check the project, team, dates and plan name.

```bash
git pull --ff-only origin main &&
bash deploy.sh --start 2026-12-28 &&
python3 lab.py plan
```

### Create All and Verify

Run this block after both previews succeed. The sequence stops if a command fails.

```bash
bash deploy.sh --start 2026-12-28 --apply &&
python3 lab.py plan --apply &&
bash verify.sh --check-plan
```

Expect **3 team sprints, 1 Epic, 3 Issues, 5 Tasks, 5 personal queries and 1 Delivery Plan**. The final check should print `Lab checks passed`. For undated lab sprints, the preview shows `Set missing dates`. Only `--apply` saves the dates. Check **Boards → Sprints** and select **Student Lab Sprint 1** to confirm the schedule.

<details>
<summary>Windows PowerShell · Create All</summary>

Preview first.

```powershell
git pull --ff-only origin main
if ($LASTEXITCODE -eq 0) { python deploy.py --start 2026-12-28 }
if ($LASTEXITCODE -eq 0) { python lab.py plan }
```

After a successful preview, run the following block.

```powershell
python deploy.py --start 2026-12-28 --apply
if ($LASTEXITCODE -eq 0) { python lab.py plan --apply }
if ($LASTEXITCODE -eq 0) { python lab.py verify --check-plan }
```

</details>

Assignments and state changes are [optional classroom exercises](#4-optional-classroom-demonstration). Custom Analytics views are [configured in the portal](#7-analytics-views).

## Delete All

This removes the matching scripted Delivery Plan, recycles matching lab work items across the project and deletes matching queries under the signed-in user’s **My Queries**. It **retains all sprints**, team iteration selections, Analytics views, shared queries and the Azure DevOps project. Save any customizations you need before cleanup.

**1. Preview both selections** using the same account as deployment. Check the IDs against your lab. An unchanged full lab has one plan, nine work items and five personal queries.

```bash
python3 lab.py remove-plan &&
bash delete.sh
```

**2. Remove the plan.** Run this command alone and enter the displayed plan ID when prompted. Skip it if there is no matching plan.

```bash
python3 lab.py remove-plan --apply
```

**3. Remove work items and personal queries.** Run this command separately. Type `DELETE` only if the selection is correct. This command applies project-wide, even when the plan belongs to one team.

```bash
bash delete.sh --apply
```

**4. Verify cleanup.** Repeat the two previews. Expect `No matching lab delivery plan` and `0 work items, 0 queries. Sprints retained.` See [cleanup details](#clean-up-the-lab) for exclusions and recovery.

<details>
<summary>Windows PowerShell · Delete All</summary>

Run each line separately. Review both previews before running either removal command.

```powershell
python lab.py remove-plan
python delete.py
```

Remove the plan first and confirm its ID.

```powershell
python lab.py remove-plan --apply
```

Then confirm work item and query cleanup with `DELETE`.

```powershell
python delete.py --apply
```

Repeat both preview commands to verify cleanup.

</details>

## Existing lab

If you already deployed to **cloudnautic / project / project Team**, open the cloned folder and run these read-only Azure Boards checks. Git updates your local copy. If you need to sign in or install tools, follow [step 1](#1-get-the-scripts-and-sign-in) first.

**macOS or Linux**

```bash
git pull --ff-only origin main && bash verify.sh
```

**Windows PowerShell**

```powershell
git pull --ff-only origin main
if ($LASTEXITCODE -eq 0) { python lab.py verify }
```

When you see **Lab checks passed**, skip deployment. Continue with [the classroom demo](#4-optional-classroom-demonstration), [the Delivery Plan](#5-create-a-delivery-plan-optional) or [manual practice](#practice-in-azure-boards). For missing resources, review the [deployment preview](#2-preview-before-you-apply) first.

## What you will build

An **Epic** groups a large goal. Each **Issue** describes a feature, and each **Task** describes one piece of work needed to deliver it. For example, Student Login has two Tasks.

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

<details>
<summary>New to Azure DevOps? See where the project and team fit.</summary>

| Concept | Meaning | Lab example |
|---|---|---|
| Organization | Groups related Azure DevOps projects | `cloudnautic` |
| Project | Workspace for a product or initiative | `project` |
| Team | People who share a board and backlog | `project Team` |
| Process | Defines the available work item types and states | Basic |

</details>

## Scripted setup

The default destination is **cloudnautic → project → project Team**. Use an account that can manage iterations, edit work items and save personal queries. If you’re using a different project, use the custom commands in step 2.

### 1. Get the scripts and sign in

Install [Git](https://git-scm.com/downloads/), [Python 3.9 or later](https://www.python.org/downloads/) and [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli). The scripts use the Python standard library. Install the Azure DevOps CLI extension once with the command below. On Windows, use `python` wherever the examples show `python3`.

For your first run, open Terminal or PowerShell.

```bash
git clone https://github.com/atulkamble/azure-boards-basics.git
cd azure-boards-basics
```

Already cloned the repository? Open its folder and run `git pull --ff-only` instead.

From the repository folder, install the extension if needed, sign in and confirm that the team is visible. Substitute your own organization URL and project if different.

```bash
az extension add --name azure-devops
az login --allow-no-subscriptions
az devops team list --org https://dev.azure.com/cloudnautic --project project --detect false --output table
```

Sign in with the account you use for Azure DevOps. If `AZURE_DEVOPS_EXT_PAT` is set, the script uses that token first. Keep tokens out of the repository.

For the default project, look for **project Team**. If you have already deployed, return to [Existing lab](#existing-lab).

### 2. Preview before you apply

These commands use the [classroom schedule](#create-all) from 28 Dec 2026 through 7 Feb 2027. Run the **preview** for your platform. Check the project, team and dates in the output. Only run **apply** when the preview matches your intended destination.

| Platform | Preview | Apply |
|---|---|---|
| macOS or Linux | `bash deploy.sh --start 2026-12-28` | `bash deploy.sh --start 2026-12-28 --apply` |
| Windows PowerShell | `python deploy.py --start 2026-12-28` | `python deploy.py --start 2026-12-28 --apply` |

<details>
<summary>Use a different organization, project, team or start date</summary>

Replace the example values below. On Windows, use `python` in place of `python3`. Run the first line, review the preview, then run the second line.

```bash
python3 deploy.py --org myorg --project Demo --team "Demo Team" --start 2026-12-28
python3 deploy.py --org myorg --project Demo --team "Demo Team" --start 2026-12-28 --apply
```

| Option | Example | Effect |
|---|---|---|
| `--org` | `cloudnautic` | Selects the Azure DevOps organization |
| `--project` | `project` | Selects the existing Basic project |
| `--team` | `"project Team"` | Selects the team for sprint planning |
| `--start` | `2026-12-28` | Sets the first day of three consecutive two-week sprints |
| `--apply` | `bash deploy.sh --start 2026-12-28 --apply` | Writes changes to Azure DevOps |

The team setting controls sprint membership. The script looks for matching work items across the project. Replace `project` in the examples below with your own project name.

</details>

<details>
<summary>See the deployment flow and what happens on a second run</summary>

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
    H --> I["Run lab.py verify"]
```

A fresh deployment starts on the next Monday, or today if it’s Monday, unless you specify `--start`. Subsequent runs reuse existing lab dates. Items are matched by type, title and the `StudentBoardsLabV1` tag. Queries are matched by name. The script keeps existing work items and fills missing sprint dates when it has a start date. If all lab sprints are undated, the fresh deployment rule applies. To restore an earlier schedule, specify the original date, for example `bash deploy.sh --start 2026-12-28`. Review the preview and repeat with `--apply`. Conflicting dates stop deployment.

Run one deployment at a time. Changes are saved individually. If interrupted, preview again before applying. Renaming an item or removing the tag can cause a new item to be created.

</details>

### 3. Verify the deployment

Run verification after applying the deployment. Keep the same account throughout. For CLI authentication, unset any stale `AZURE_DEVOPS_EXT_PAT` first.

```bash
bash verify.sh
```

On Windows run `python lab.py verify`. Expect `9/9 work items, 5/5 personal queries` and `Lab checks passed`. All lab commands accept `--org`, `--project` and `--team`. Use the organization name alone. Verification reads the project and returns a nonzero exit code for missing items, broken parent links, incorrect iteration paths, invalid dates, unselected sprints or missing tagged personal queries.

| Where to look | Expected result |
|---|---|
| Backlogs → Epics | One Student Management System Epic. |
| Boards → Issues | Three Issues, initially in To Do. |
| Sprints → Taskboard | Two login Tasks, two registration Tasks and one dashboard Task across the three lab sprints. |
| Sprints → sprint selector | Choose **Student Lab Sprint 1**, not the default **Sprint 1**. Check all three consecutive 14-day periods. |
| Queries → All → My Queries | Five Student Lab queries. Star each one to display it under Favorites. |
| Delivery Plans | Optional. Run the plan command below to add the timeline. |

### 4. Optional classroom demonstration

Skip this section if you want to move the cards manually during practice. Replace `student@example.com` with a project member’s sign-in email in both commands. Preview the three Issues first.

```bash
python3 lab.py demo --assign student@example.com
```

If the preview looks correct, apply the changes.

```bash
python3 lab.py demo --assign student@example.com --apply
```

| Issue | Target state | Sprint |
|---|---|---|
| Student Login | Doing | 1 |
| Student Registration | Done | 2 |
| Student Dashboard | To Do | 3 |

The demo assigns the three tagged Issues across the project. It leaves Tasks and the Epic unchanged, so a Done Issue may still have open Tasks. It stops if another owner or a conflicting state is found. It does not reset progress. My Work shows these Issues only for the assigned account.

### 5. Create a Delivery Plan (optional)

You can skip the demo and create the plan directly. Preview first.

```bash
python3 lab.py plan
```

If the team is correct, create or reuse the plan and verify it.

```bash
python3 lab.py plan --apply
python3 lab.py verify --check-plan
```

Open **Boards → Delivery Plans → Student Application Release Plan** and navigate to your sprint dates. Continue to [Practice in Azure Boards](#practice-in-azure-boards) and skip manual setup to avoid duplicates.

The plan uses the selected team’s Issues backlog and a **StudentBoardsLabV1** tag filter. It requires plan creation permission. A matching lab plan is reused. A conflicting plan with the same name stops the command. Verification checks the plan name, description marker and team backlog mapping. It does not validate the rendered timeline.

## Manual setup

### 1. Prepare three sprints

In **Boards → Sprints**, select the first lab sprint and choose **Set dates**. Repeat for the other two. If the sprints are missing, ask your team administrator to create them and select them for your team.

Use the dates below as an example. Choose three consecutive two-week periods that fit your schedule. Leave shared sprint dates unchanged.

| Sprint | Start | End | Expected result |
|---|---|---|---|
| Student Lab Sprint 1 | 28 Dec 2026 | 10 Jan 2027 | Students can sign in |
| Student Lab Sprint 2 | 11 Jan 2027 | 24 Jan 2027 | New students can register |
| Student Lab Sprint 3 | 25 Jan 2027 | 7 Feb 2027 | Students can view their details |

### 2. Create and link the work items

1. Open **Boards → Work items → New Work Item**. Create the Epic first. Save it and note its ID.
2. Create the three Issues. For each Issue, choose **Add link → Existing item → Parent**, select the Epic and save.
3. Create each Task under the Issue immediately above it in the table. Use the same Parent link to connect them.
4. Add the tag `StudentManual` to all nine items so your queries can find them. Leave **Assigned To** blank for now.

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

<details>
<summary>Example fields for Student Login</summary>

| Field | Example | What it tells the team |
|---|---|---|
| Title | Student Login | What to build |
| Description | Students can sign in with email and password. Invalid credentials show an error. | How to check the result |
| Assigned To | Leave blank during setup | Who owns the work |
| State | To Do | Current progress |
| Area Path | `project` | Which team area owns it |
| Iteration Path | `project\Student Lab Sprint 1` | When to work on it |
| Priority | 1 | Importance, with 1 highest |
| Tags | `StudentManual` | How to group related items |
| Parent link | Student Management System | Which larger item contains this Issue |
| Effort on an Issue | 3 points | Relative size |
| Remaining Work on a Task | 4 hours | Time still needed |

</details>

## Practice in Azure Boards

Both setup methods continue here. Use your own team and project names. The **Issues board** shows features. The **sprint Taskboard** shows the work inside each feature.

### 1. Prioritize the backlog

Open **Boards → Backlogs → project Team → Issues**. Assign **Student Login** to yourself, then drag the Issues into this order.

| Order | Issue | Priority | Effort | Sprint |
|---|---|---|---|---|
| 1 | Student Login | 1 | 3 | Student Lab Sprint 1 |
| 2 | Student Registration | 1 | 5 | Student Lab Sprint 2 |
| 3 | Student Dashboard | 2 | 5 | Student Lab Sprint 3 |

**Priority** tells you how important an Issue is. **Backlog order** tells you which one to pick up first. Login and Registration both have priority 1. You can start with Login by using an existing test account.

### 2. Plan the first sprint

Open **Boards → Sprints → Student Lab Sprint 1**. Check that Student Login and its two Tasks appear in the sprint backlog. Assign both Tasks to yourself for this exercise.

In **Capacity**, select your name, choose **Development** and enter 6 hours per day. Assuming ten working days with no other commitments, do the two Tasks fit?

| Measure | Calculation | Example |
|---|---|---|
| Available capacity | 10 working days × 6 hours | 60 hours |
| Login tasks | 4 hours for the form + 4 hours for validation | 8 hours |
| Unallocated capacity | 60 hours − 8 hours | 52 hours |

They fit with 52 hours left. **Effort** compares the size of Issues in points. **Remaining Work** estimates Task hours. Use hours when comparing work with capacity.

### 3. Move Student Login across the board

1. In **Boards → Boards → Issues**, move **Student Login** from **To Do** to **Doing**.
2. In **Sprints → Taskboard**, move **Create login form** and **Validate credentials** to **Doing**.
3. For this simulation, assume both checks below pass. Set **Remaining Work** to zero on each Task and move both to **Done**.
4. Return to the Issues board. Move **Student Login** to **Done** and **Student Registration** to **Doing**.

| Test case | Expected result |
|---|---|
| Registered email and correct password | Student signs in |
| Registered email and wrong password | An error appears and access is denied |

**Your board should now look like this.**

| To Do | Doing | Done |
|---|---|---|
| Student Dashboard | Student Registration | Student Login |

A **WIP limit** tells you how many cards the team wants in progress at once. If Doing shows **1/5**, one card is in progress against a limit of five.

<details>
<summary>What if a login check fails?</summary>

```mermaid
flowchart TD
    A["To Do · Student Login"] --> B["Doing · Build the form and validate credentials"]
    B --> C{"Do both login checks pass?"}
    C -->|No| D["Keep the Issue in Doing and fix the failed check"]
    D --> C
    C -->|Yes| E["Mark both Tasks Done with zero hours left"]
    E --> F["Move Student Login to Done"]
```

</details>

### 4. Check progress with queries

A **saved query** stores filters. Run it again after moving a card to see the latest results.

- **Scripted setup** — Open **Boards → Queries → All → My Queries**. Run the five queries in the first column. Each filters by project and the `StudentBoardsLabV1` tag.
- **Manual setup** — Choose **New query → Flat list of work items**. Start each query with `Team Project = @Project` and `Tags Contains StudentManual`. Add the conditions below using **And** and save under **My Queries** with the name in the second column.

| Saved by deploy.py | Manual name | Additional conditions |
|---|---|---|
| Student Lab - Pending Issues | Pending Issues | `Work Item Type = Issue` and `State = To Do` |
| Student Lab - My Work | My Work | `Assigned To = @Me` |
| Student Lab - Completed Issues | Completed Issues | `Work Item Type = Issue` and `State = Done` |
| Student Lab - High Priority | High Priority | `Priority = 1` |
| Student Lab - Sprint 1 Tasks | Sprint 1 Tasks | `Work Item Type = Task` and `Iteration Path = project\Student Lab Sprint 1` |

**Check your work.** Completed Issues should include Student Login. Pending Issues should show Student Dashboard. Sprint 1 Tasks should return both login Tasks, even though they are done. The query filters by sprint and type, with no state restriction.

#### Query examples

**Try Pending Issues in the portal.** Open **Boards → Queries → All → My Queries → Student Lab - Pending Issues**. Select **Run query**, then open **Editor** to inspect the filters. To build it yourself, choose **New query → Flat list of work items** and use these rows.

| Join | Field | Operator | Value |
|---|---|---|---|
| | Team Project | = | @Project |
| And | Tags | Contains | StudentBoardsLabV1 |
| And | Work Item Type | = | Issue |
| And | State | = | To Do |

On a fresh lab, look for **Student Login**, **Student Registration** and **Student Dashboard**. Move Student Login to Doing and rerun the query. The other two Issues should remain. To try a variation, change **State** to **Doing** and use **Save As** with a new name.

**Expected results for the scripted lab**

Compare a fresh deployment with the optional `lab.py demo` run on that fresh deployment. The manual exercise above finishes **Student Login** instead of **Student Registration**, so its Completed Issues result differs.

| Query | Fresh deployment | After the scripted demo |
|---|---|---|
| Pending Issues | All three Issues | Student Dashboard |
| My Work | No items | All three Issues for the assignee |
| Completed Issues | No items | Student Registration |
| High Priority | 7 items | 7 items |
| Sprint 1 Tasks | 2 login Tasks | 2 login Tasks |

High Priority includes the Epic, two Issues and their four Tasks. My Work uses the signed-in identity, so it stays empty if the demo assigned the Issues to someone else.

**Run the same filters from the terminal**

WIQL is the Work Item Query Language used by Azure Boards. Each read-only command runs independently in Bash, Zsh or PowerShell. These commands work even if you have no saved queries. For another project, replace the organization URL, project name and sprint path. For manual setup, use `StudentManual` as the tag.

**Pending Issues** — Which Issues can I start?

```bash
az boards query --org https://dev.azure.com/cloudnautic --project project --detect false --wiql "SELECT [System.Id], [System.Title], [System.State] FROM WorkItems WHERE [System.TeamProject] = @project AND [System.Tags] CONTAINS 'StudentBoardsLabV1' AND [System.WorkItemType] = 'Issue' AND [System.State] = 'To Do' ORDER BY [System.Id]" --output table
```

**My Work** — What is assigned to me?

```bash
az boards query --org https://dev.azure.com/cloudnautic --project project --detect false --wiql "SELECT [System.Id], [System.Title], [System.State] FROM WorkItems WHERE [System.TeamProject] = @project AND [System.Tags] CONTAINS 'StudentBoardsLabV1' AND [System.AssignedTo] = @Me ORDER BY [System.Id]" --output table
```

**Completed Issues** — Which Issues are finished?

```bash
az boards query --org https://dev.azure.com/cloudnautic --project project --detect false --wiql "SELECT [System.Id], [System.Title], [System.State] FROM WorkItems WHERE [System.TeamProject] = @project AND [System.Tags] CONTAINS 'StudentBoardsLabV1' AND [System.WorkItemType] = 'Issue' AND [System.State] = 'Done' ORDER BY [System.Id]" --output table
```

**High Priority** — Which items have priority 1?

```bash
az boards query --org https://dev.azure.com/cloudnautic --project project --detect false --wiql "SELECT [System.Id], [System.Title], [System.State] FROM WorkItems WHERE [System.TeamProject] = @project AND [System.Tags] CONTAINS 'StudentBoardsLabV1' AND [Microsoft.VSTS.Common.Priority] = 1 ORDER BY [System.Id]" --output table
```

**Sprint 1 Tasks** — Which Tasks belong to the first lab sprint?

```bash
az boards query --org https://dev.azure.com/cloudnautic --project project --detect false --wiql "SELECT [System.Id], [System.Title], [System.State] FROM WorkItems WHERE [System.TeamProject] = @project AND [System.Tags] CONTAINS 'StudentBoardsLabV1' AND [System.WorkItemType] = 'Task' AND [System.IterationPath] = 'project\Student Lab Sprint 1' ORDER BY [System.Id]" --output table
```

### 5. Review the sprint

Open **Sprints → Analytics**. The **burndown chart** tracks remaining work over time. In this exercise, the two login Tasks started with eight hours and now have zero. A short practice session may not show a visible trend yet.

### 6. Delivery Plans

If you used the plan command, open **Student Application Release Plan** and skip manual creation. A **Delivery Plan** shows when features are scheduled. In **Boards → Delivery Plans → New plan**, enter these values and select **Create**.

| Field | Value |
|---|---|
| Name | Student Application Release Plan |
| Description | Track login, registration and dashboard delivery |
| Project | project |
| Team | project Team |
| Backlog level | Issues |

Navigate to your actual sprint dates. Look for one Issue in each sprint. This sample timeline uses the manual schedule.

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

### 7. Analytics views

Open **Boards → Analytics views → All**. Choose a view based on the question you want to answer in Power BI.

| View | Question |
|---|---|
| Issues – Today | Which Issues are open? |
| Tasks – Today | Who owns each Task? |
| Issues – Last 30 days | How did Issue states change? |
| Work Items – All history by month | How has the workload changed over time? |

**Create a custom view in the portal** — Choose **New view**, name it **Student Lab Progress**, select a private view, choose the project team and filter by the lab iteration paths or the lab tag where supported. Include Issues and Tasks. Select **Current only** for a snapshot or daily history for a trend, verify the preview and save. These Power BI views are separate from saved queries. The scripts leave analytics views and Favorites unchanged.

For a simple report, start with **ID**, **Title**, **State**, **Assigned To** and **Iteration Path**.

## Quick revision

| Question | Open | What to check |
|---|---|---|
| What should we build next? | Backlogs | Issue order |
| What is in progress now? | Boards | Cards in Doing |
| How much work remains this sprint? | Sprints → Taskboard | Remaining Work on Tasks |
| Which Issues are complete? | Queries | Completed Issues results |
| When is a feature planned? | Delivery Plans | Issue placement by sprint |
| How has progress changed? | Analytics views | Historical data for reporting |

With a connected GitHub repository, include `AB#123` in a commit message to link it to work item 123. Substitute your real ID. The reference alone does not move the card to Doing.

[Microsoft Learn · Azure Boards](https://learn.microsoft.com/en-us/azure/devops/boards/) · [Process comparison](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/guidance/choose-process) · [Delivery Plans](https://learn.microsoft.com/en-us/azure/devops/boards/plans/review-team-plans)

## Command reference

Run these commands from the repository folder. These examples target **cloudnautic / project**. Keep your custom destination flags on every run. Replace `student@example.com` with a project member’s sign-in address. Choose the action you need and review its preview before applying changes. Cleanup is optional.

### Update and inspect the lab

Run these commands individually in Terminal or PowerShell. The Azure CLI checks below only read data.

```bash
git pull --ff-only origin main
git log -1 --oneline
az extension show --name azure-devops --query version --output tsv
az boards iteration team list --org https://dev.azure.com/cloudnautic --project project --team "project Team" --detect false --output table
az boards query --org https://dev.azure.com/cloudnautic --project project --detect false --wiql "SELECT [System.Id], [System.WorkItemType], [System.Title], [System.State], [System.IterationPath] FROM WorkItems WHERE [System.TeamProject] = @project AND [System.Tags] CONTAINS 'StudentBoardsLabV1' ORDER BY [System.Id]" --output table
```

Check the three **Student Lab** sprint dates and the nine expected work items. Other team sprints may also appear. Use the verification command below to check parent links and personal queries.

### Deploy, verify and demonstrate

| Action | macOS or Linux | Windows PowerShell |
|---|---|---|
| Preview deployment | `bash deploy.sh --start 2026-12-28` | `python deploy.py --start 2026-12-28` |
| Create lab resources | `bash deploy.sh --start 2026-12-28 --apply` | `python deploy.py --start 2026-12-28 --apply` |
| Verify deployment | `bash verify.sh` | `python lab.py verify` |
| Preview assignment and states | `python3 lab.py demo --assign student@example.com` | `python lab.py demo --assign student@example.com` |
| Apply assignment and states | `python3 lab.py demo --assign student@example.com --apply` | `python lab.py demo --assign student@example.com --apply` |
| Preview Delivery Plan | `python3 lab.py plan` | `python lab.py plan` |
| Create or reuse Delivery Plan | `python3 lab.py plan --apply` | `python lab.py plan --apply` |
| Verify including plan | `bash verify.sh --check-plan` | `python lab.py verify --check-plan` |

### Optional cleanup commands

Plan removal prompts for the plan ID. Work item cleanup prompts for `DELETE` and retains sprints. Review [cleanup scope](#clean-up-the-lab) first.

| Action | macOS or Linux | Windows PowerShell |
|---|---|---|
| Preview plan removal | `python3 lab.py remove-plan` | `python lab.py remove-plan` |
| Request plan removal | `python3 lab.py remove-plan --apply` | `python lab.py remove-plan --apply` |
| Preview cleanup | `bash delete.sh` | `python delete.py` |
| Request cleanup confirmation | `bash delete.sh --apply` | `python delete.py --apply` |

### Help and offline tests

Use `python` instead of `python3` on Windows. These commands do not contact Azure DevOps.

```bash
python3 deploy.py --help
python3 lab.py --help
python3 delete.py --help
```

To clear the visible terminal output, use `clear` on macOS or Linux, or `Clear-Host` in PowerShell. This leaves Azure Boards unchanged.

For offline tests, run `python3 -m unittest test_deploy test_delete test_lab` on macOS or Linux, or `python -m unittest test_deploy test_delete test_lab` on Windows.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Cannot find deploy.sh or deploy.py | Run the command from the folder containing README.md and both scripts. |
| 401 or 403 | Check the active account, any token override and project permissions. |
| 404 | Check organization, project and team names. Pass the organization name without the URL. |
| Missing dates on all lab sprints | Run `git pull --ff-only origin main` and preview again. The default Monday schedule now works for undated lab sprints. Use `--start YYYY-MM-DD` to choose a different date. |
| Sprint dates conflict | Review the existing lab dates and retry without `--start` to reuse them. |
| Empty board | Clear filters, check the selected team and Area Path, and look for Tasks on the sprint Taskboard. |
| Empty My Work query | Check that the item is assigned to the signed-in account and has the correct lab tag. |
| Wrong account | Clear the token override with `unset AZURE_DEVOPS_EXT_PAT` in Bash or Zsh, or `Remove-Item Env:AZURE_DEVOPS_EXT_PAT` in PowerShell. Sign in again. |
| Missing plan cards | Check the team’s selected sprints, their dates and each Issue’s Iteration Path. |

## Clean up the lab

**Manual setup** — Use the portal to remove only the items, queries and plan you created. Check the IDs you recorded. Leave shared sprints in place.

**Scripted setup** — Sign in with the deploying account. You need permission to delete work items and personal queries. Save copies of any queries you modified.

> **Cleanup searches the entire project, across all teams.** Another user’s matching items can appear. Check every ID before confirming.

### Optional delivery plan cleanup

```bash
python3 lab.py remove-plan
python3 lab.py remove-plan --apply
```

Use the same team and project as creation. Confirm with the displayed plan ID. This deletes the entire matching lab plan, including any personalizations. Review its contents first. Manually created plans without the lab marker are excluded. Delete custom analytics views separately in the portal if needed.

### Preview the selection

| Destination | macOS or Linux | Windows PowerShell |
|---|---|---|
| Default | `bash delete.sh` | `python delete.py` |
| Custom example | `bash delete.sh --org myorg --project Demo` | `python delete.py --org myorg --project Demo` |

An unchanged lab should list **9 work items and 5 queries**. The script checks the original item type, title and exact lab tag. Renamed or untagged items stay in place. Duplicate matches stop cleanup. Personal queries must have a matching name and contain the lab tag in their query text.

### Confirm and verify

1. Repeat the preview command with `--apply`. Keep the same `--org` and `--project` flags. Cleanup does not accept `--team` or `--start`.
2. Review the list again. Type `DELETE` to proceed or press Enter to cancel.
3. Repeat the preview without `--apply`. After a complete cleanup, expect `0 work items, 0 queries. Sprints retained.`

| Resource | Result |
|---|---|
| Tagged Tasks, Issues and Epic | Moved to the Recycle Bin, children first |
| Matching queries under My Queries | Deleted. Save a copy of any customizations first. |
| Sprints, team iterations, delivery plans and shared queries | Preserved |

<details>
<summary>See the cleanup flow</summary>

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

</details>

If interrupted, preview again before retrying. Earlier deletions still apply. To restore work items, open **Boards → Work items → Recycle Bin**. Remove the practice Delivery Plan separately if you no longer need it.
