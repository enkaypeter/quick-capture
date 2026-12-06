# Contributing to Quick Capture

Quick Capture helps outreach workers at Simon on the Streets record people
they meet, support provided and follow-ups. This is a community project built
by volunteers with the charity. Availability varies; clear issues, focused PRs
and useful handovers help the next person continue the work.

## Priorities and scope

Customer feedback and agreed MVP issues drive delivery. Anyone can raise an
improvement issue: explain the problem, who benefits and the proposed outcome.
An open issue is a proposal, not automatic agreement to its solution or priority.
Keep broader improvements separate from an agreed MVP change.

Before starting, read the issue, its discussion, linked PRs and current code.
Open issues and [MVP status](docs/status.md) may lag behind implementation.
Record a clear expected outcome and acceptance criteria on the issue, resolving
uncertainty with the people involved before implementing a disputed approach.

## Set up locally

Fork [enkaypeter/quick-capture](https://github.com/enkaypeter/quick-capture)
into your own GitHub account, then clone your fork:

```bash
git clone https://github.com/<your-username>/quick-capture.git
cd quick-capture
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -q
.venv/bin/python main.py
```

See [README](README.md#run-locally) for local sign-in, fictional demo data and
Docker setup. Use synthetic data only. The existing
[go-live requirements](docs/operations/go-live-checklist.md) still apply;
development setup is not a production deployment.

## Pick up and hand over work

1. Check existing comments and PRs, then comment on the issue to say you are
   taking it. Keep one active issue at a time where practical.
2. Open a draft PR early to make progress and overlapping changes visible.
3. If you need to pause, leave a short handover: what works, what remains,
   checks run and any blockers. Explicitly hand the issue back if you can.
4. Before taking over apparently inactive work, contact its contributor in the
   issue discussion and check for an existing branch or draft PR.

There are no fixed volunteer response deadlines. Silence does not mean a design
is approved or an issue has been abandoned. Labels and assignees help where
permissions allow, but comments and linked PRs make the workflow usable without
those permissions.

## Branches and pull requests

Add an upstream remote once, then branch from its current `main`:

```bash
git remote add upstream https://github.com/enkaypeter/quick-capture.git
git fetch upstream
git switch -c <issue-number>-<short-description> upstream/main
```

Remote names vary: check `git remote -v` if you already have a checkout. The
important distinction is the repository each remote points to.

Push your branch to **your fork** and open a PR against **`main` on
`enkaypeter/quick-capture`**. Do not rely on being able to create an upstream
branch. [ADR-010](docs/adrs/010-repository-and-deployment-continuity.md)
explains why development remains here pending migration.

Use a descriptive commit message such as `fix: preserve the follow-up date`.
Keep each PR to one issue or one coherent outcome. Aim for about 400 changed
lines excluding tests where practical; this is a review aid, not a hard limit.
Explain larger changes and split independent work where useful.

Fill in the [PR template](.github/pull_request_template.md). Link the issue;
use `Closes #<number>` only if the PR fulfils it. Resolve review comments and
keep the branch ready as upstream changes. When concurrent PRs change the schema,
check their migration order and compatibility before final review.

## Peer review and final merge

Any volunteer is encouraged to review another contributor's PR. Check the
agreed issue outcome, relevant ADRs, implementation and definition of done.
Explain findings with file references and distinguish blocking problems from
suggestions. State what you actually inspected or ran, and whether the reviewed
revision has any unresolved blockers.

Peer review prepares a PR for final review. It does not confer merge authority
or guarantee that GitHub counts the review towards a required approval. The
repository owner, or a maintainer granted the appropriate permissions, gives
final sign-off and merges. Permissions remain unchanged by this guidance.

Authors remain responsible for resolving findings. If a revision materially
changes reviewed behaviour, ask for another look at that change. Reviewers and
authors can use a summary comment to make the final review easier even when
they cannot apply labels or approve a merge.

## Decisions and documentation

Technical direction is collaborative. Discussion may happen on issues, in Slack
or at meetups; repository ownership does not make those discussions irrelevant.
Summarise decisions reached elsewhere on the relevant issue, including the
reason, participants and any open questions. Refer customer-facing uncertainties
to the charity through the existing relationship. Where agreement is unresolved,
record the question and seek a decision rather than treating silence as assent.
The owner or authorised maintainer retains final sign-off for merging here.

Routine fixes can proceed within their agreed issue scope. Discuss changes to
architecture, major dependencies, access permissions, sensitive-data handling or
external services before implementation. Extend the current Flask architecture
and follow accepted ADRs until a replacement approach is agreed.

Use each document for its purpose:

- `AGENTS.md` gives coding assistants immediate instructions and pointers.
- This guide owns the contribution process and definition of done.
- [Architecture](docs/architecture.md) describes the system; user and operations
  guides describe how to use and operate it.
- [ADRs](docs/adrs) record lasting decisions and their reasons. Add an ADR when
  reversing the choice would be costly, the reason would surprise a future
  contributor, and a genuine trade-off was made. Routine conventions belong
  in this guide rather than a new ADR.

Use the next available ADR number in `docs/adrs/`, and keep the record concise:
context, decision, reason and material consequences. Make proposed versus accepted
status explicit; a draft or an agent's recommendation is not an accepted decision.
Link the record from its issue or PR and from the architecture ADR index where
relevant. When replacing a decision, explain the previous approach and why it is
changing, and make it clear which decision now applies.

Code and tests establish current behaviour; accepted decisions establish intended
constraints. Investigate and flag discrepancies. Neither stale prose nor an
implementation alone silently changes an accepted decision. Update affected docs
alongside the agreed change and link unresolved discrepancies for follow-up.

## Using coding assistants

AI assistance is welcome. You own the resulting change: read and understand it,
verify it, answer review questions and correct problems. Disclose substantial
assistance in the PR, for example, "an agent drafted the tests; I reviewed and
ran them". State checks accurately regardless of who ran them.

Use fictional data in prompts, tests, examples and screenshots. Never give an
assistant real case data, secrets, database copies or unredacted logs. Preserve
the existing private transcription approach; discuss any new external service
or data transfer before implementation.

Coding assistants follow [AGENTS.md](AGENTS.md), the same issue scope and the
same verification requirements as people. Authorise GitHub actions deliberately;
an agent can push or prepare a PR when you ask it to, within your permissions.
Merge and deployment require explicit authorisation and appropriate permissions.
Keep tool-specific instruction files as pointers to `AGENTS.md` so rules have
one maintained home.

## Definition of done

- The change meets its agreed outcome, with remaining limitations stated.
- Run `.venv/bin/python -m pytest -q`; new or changed behaviour has meaningful
  coverage. Report failures or checks you could not run. CI must pass before
  merge; documentation-only changes need link and consistency checks, without
  adding tests that merely repeat the prose.
- Schema changes include a new idempotent migration under
  [ADR-006](docs/adrs/006-lightweight-migrations.md). Existing rows keep working;
  deployed migrations are not rewritten.
- Follow the existing layers: thin views, service business logic, repository
  queries, and shared entities and choices in models. Case changes preserve
  audit logging; preserve authorisation, CSRF and encryption controls. See
  [security controls](docs/operations/security-controls.md) for the details.
- Check UI changes at 375px wide, with usable tap targets and the charity's
  agreed language. Provide screenshots where they help review.
- Update affected demo data, user guides, architecture and operational guidance.
  A change should not leave conflicting instructions for the next contributor.
- Use fictional data throughout. Use vendored browser assets and existing private
  transcription; any new external integration has an agreed approach.
- The PR links its issue, explains the change and checks, discloses substantial
  AI assistance, and addresses review findings.

Passing development checks does not authorise deployment or live data. Follow
the [deployment guide](docs/operations/deployment.md) and
[go-live checklist](docs/operations/go-live-checklist.md).
