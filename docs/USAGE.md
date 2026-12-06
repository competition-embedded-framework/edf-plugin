# Team usage guide

**English** · [Português](USAGE.pt-BR.md)

How to use the EDF plugin day to day. To install it, see the [README](../README.md#install).

## The idea in one sentence

You talk to the assistant normally and it picks the part of the framework that fits the subject.
Everything it produces becomes a **file in the team's repository**, never only chat, so the next
team inherits the project.

## 1. Open the project folder

In **Cowork** (the Claude desktop app) or **Claude Code**, start from the team's repository folder,
the GitHub clone. That is where the assistant reads and writes the documents.

With the **Project kit** (free plans) the assistant cannot see the folder: paste or upload the files
it asks for and save what it returns in the repository.

## 2. First time: start the project

> *"Let's start our Baja electronics project with EDF."*

If you are new to the framework, the assistant first explains it in a few lines (what it is for,
the seven phases, the files it creates, who approves) and asks whether you want more detail.
Then it asks one short round of questions:

1. Category, competition and **the rulebook in force** (attach the PDF: the assistant reads your
   document instead of quoting rule items from memory)
2. The system's purpose in one sentence (e.g. "data acquisition and telemetry for the car")
3. How many people work on electronics, until when, and who outside can review
4. What exists from previous cycles (documents, boards, code, data, lessons)
5. The cycle deadline
6. Whether the team will design any **safety-critical** system, and who can review it

Then it sets up the repository:

- `edf.yaml`: the project's state, the first file a new member reads
- `edf/profile.yaml`: the category profile (Baja SAE, Formula SAE, drones, rockets or a new one)
- the seven phase folders, `records/`, `reviews/` and `trace/traceability.csv`
- `DEC-001`: what was tailored to the team's size and deadline

## 3. Day to day: ask for what you need

| You say | What happens |
|---|---|
| "Where is the project at?" | Reads `edf.yaml` and shows current phase, open items and next step |
| "I'm new on the team, where do I start?" | Summarises the project from its documents and says what to read |
| "Let's gather the telemetry requirements" | Runs Phase 1 with the framework's methods and fills in the DPR |
| "Compare CAN and RS-485 for our car" | Does the Phase 2 analysis and records the choice in a DEC |
| "We picked the ESP32 over the STM32, record it" | Creates the next DEC with the right number |
| "Write the bring-up plan for the dashboard board" | Prepares the Phase 3 bring-up log |
| "The RPM sensor failed the test" | Opens an NC and links the failure to its requirement |
| "Size the fuse and wire gauge of the dashboard harness" | Writes the Phase 5 calculation memo |
| "Plan the validation tests" | Builds the Phase 6 DVP&R from the requirements |
| "What is missing to close the phase?" | Runs the checks and lists the gaps |
| "Audit the traceability" | Lists, by ID, requirements without origin, design item or test |
| "Show me the project status" | Generates the visual report (below) |
| "We already have the requirements in a spreadsheet" (attach the .xlsx or .csv) | Shows how it will import it (which column goes where, what is left out) and writes the matrix only after the team agrees |
| "Give me the matrix in Excel" | Writes `reports/traceability.xlsx` with gaps in red |
| "Something is not working" | Runs the self-check (`doctor`) and explains what is missing |

The more concrete the request (measured values, the rulebook item, a photo of the schematic), the
better the result. When a value comes from a rulebook or a standard, give it the document: the
assistant does not invent rule items or measured values and marks estimates as *preliminary*.

## 4. Closing a phase

> *"Let's close Phase 2."*

The assistant checks the transition criteria and prepares the review record in `reviews/`. **The
phase is approved by a person of the team** — preferably someone who did not write its documents
(another member, the advisor); if that is not practical, the authors review it themselves and the
record says *self-review*. The result is one of three: approved, approved with open items, not approved. The plugin
points out what is missing; it never approves.

## Seeing the project

After each step the assistant ends with a short visual summary in the chat (the seven phases as
✅ 🔶 ⬜, what changed) and draws diagrams such as the architecture right in the conversation.

When you ask for the status, at the end of a session and at every phase review, it also generates
**`reports/edf-status.html`**: phase timeline, indicators (requirements verified, critical ones,
open NCs, decisions), what the current phase still needs, and the traceability matrix with every
gap in red. It opens in any browser; **Ctrl+P → Save as PDF** gives a PDF for the advisor or the
team meeting. The report is built by code from your files, so it always shows the real state.

The report also shows the **evolution**: each run keeps one point per day in
`reports/history.json` (requirements, % verified, gaps, NCs). Commit that file so the chart grows
over the season.

**Spreadsheets.** The official matrix is `trace/traceability.csv`. If the team already keeps its
requirements in a spreadsheet (Excel, Google Sheets → *File → Download → .xlsx*), the assistant
imports it, taking column names in English or Portuguese. To show the matrix to someone who prefers
Excel, it exports a copy with gaps in red; changes made in the copy come back through the import.

**Automatic checks on GitHub.** Copy [`templates/ci/edf-check.yml`](../templates/ci/edf-check.yml)
to the team repository's `.github/workflows/`. On every push the run page (*Actions* tab) shows the
gaps and the current phase's criterion, with the report and the spreadsheet attached. It blocks
nothing unless the team adds `--strict`.

## 5. Save to GitHub

What the assistant creates are plain files (Markdown and CSV). Review them, commit and push. Next
season, whoever joins opens the same folder and asks *"where is the project at?"*.

## Safety-critical systems

Flight controller, ignition, recovery deployment, emergency stop, shutdown circuit: these enter the
project only with the **safety module** enabled, which adds hazard analysis and stricter tests and
asks the team to name a **safety reviewer** (recommended: someone qualified who did not design the
system; otherwise a self-review recorded in a DEC). Without the module, the assistant documents only
their interfaces. High-voltage traction is
always out of scope. The assistant never declares a system safe.

## Rules for the team

- **The assistant helps write and check; engineering decisions belong to the team.** Components,
  limits and test results are decided by people.
- **"The AI said it's fine" is not a review.** A phase review is always done by a person who is not
  an author.
- **Asking it to decide gives a proposal.** If you say "decide it yourself", the DEC comes out as
  *proposed* (proposed by the assistant, approval pending) and shows up as pending until someone
  of the team approves, changes or replaces it.
- **Its numbers get tested.** Values the assistant computes in a design review are preliminary;
  each correction comes with a planned bench test.
- **Nothing stays only in chat.** If a decision was made in the conversation, ask for a DEC.
- **IDs are never changed or reused.** The number of a deleted item is never given to another one.
- **Profile items marked "to confirm"** must be checked against the current rulebook first.

## Common problems

| Symptom | What to do |
|---|---|
| The assistant ignores the framework | Say "using EDF" in the request, or check that the plugin is installed and enabled |
| "I don't have the edf tools" / no report | The MCP server did not start: connect **edf** in the plugin's *Connectors* tab and check that Python ≥ 3.10 is installed (no packages needed). Meanwhile, where the assistant can run commands (Cowork, Claude Code) it uses the plugin's CLI for the checks and the report; elsewhere it counts by hand |
| Something fails and you don't know why | Ask "run the EDF self-check" and paste the result when asking for help: it shows the Python, whether the tools loaded and where `edf.yaml` is |
| It reused a DEC or REQ number | Ask it to check with `next_id`, or tell it the highest existing number |
| The chat got long and it "forgot" things | Ask for the state summary, save it in `edf.yaml` and start a new chat |
