# Contributing to Quick Capture

Quick Capture is a phone-first case management app for outreach workers at
Simon on the Streets, a charity that supports people sleeping rough and people
newly housed. Workers use it to record people they meet, the support they gave
and follow-ups. Managers use it to report.

The data it holds is about vulnerable people. Please read the
[definition of done](#definition-of-done) before you start.

## Set up

Fork [enkaypeter/quick-capture](https://github.com/enkaypeter/quick-capture),
then clone your fork and run the tests:

```bash
git clone https://github.com/<your-username>/quick-capture.git
cd quick-capture
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -q
.venv/bin/python main.py
```

The [README](README.md#run-locally) explains how to sign in locally, use the
demo data and run the app with Docker.

## Pick up an issue

1. **Comment on the issue to claim it.** Read the comments first, because
   someone may already be working on it. Take one issue at a time.
2. **Open a draft pull request early.** A draft shows that the work is moving,
   even if it only holds a failing test.
3. **Hand it back if you need to.** If you get stuck or run out of time, say so
   on the issue so someone else can pick it up.
4. **Ask for review.** When the work is ready, mark the pull request ready for
   review. The repository owner gives the final sign-off and merges it.

If you want to change something that has no issue yet, open one first so the
change can be discussed.

**You own your change, whatever tools you used.** See
[Using AI tools](#using-ai-tools).

## Branch and commit

Branch from an up-to-date `main` on the upstream repository:

```bash
git remote add upstream https://github.com/enkaypeter/quick-capture.git
git fetch upstream
git switch -c <issue-number>-<short-description> upstream/main
```

Start each commit message with its type: `feat:`, `fix:`, `test:`, `docs:`,
`refactor:` or `chore:`. For example:

```text
fix: keep the follow-up date when a case note is edited
```

## Open a pull request

Push your branch to your fork and open a pull request against `main` on
`enkaypeter/quick-capture`. The description is pre-filled from
[the pull request template](.github/pull_request_template.md). Fill in each
section and tick the checklist.

Keep each pull request to one issue and under about 400 changed lines, not
counting tests. If the work turns out bigger, suggest on the issue how to split
it.

## Using AI tools

You may use AI coding assistants such as Copilot, Claude or Cursor. Whatever
you use, you own the change.

- **Never give an AI tool real case data.** That includes data from any
  deployed environment, and logs, database copies and screenshots taken from
  one. Pasting it into a hosted assistant sends information about vulnerable
  people to a third party. Use the fictional demo cases instead.
- **Don't add AI services to the app.** The app must not send case data to a
  third-party AI service. Voice notes are transcribed on infrastructure the
  charity controls, and that is deliberate.
- **Review everything before you push.** Read every line, run the tests
  yourself and check the screen at 375px wide. You should be able to explain
  every line of your pull request, answer review comments yourself and fix
  what breaks.
- **Don't let an agent act for you on GitHub.** Don't let an agent open,
  update or comment on pull requests or issues without you checking what it
  sends.
- **Say how you used AI** in the pull request description, for example
  "Copilot autocomplete" or "an agent drafted the tests, which I reviewed".

Instructions for coding assistants live in [AGENTS.md](AGENTS.md). Change them
there rather than adding a separate file for each tool.

## Definition of done

- **Tests pass and cover the change.** Run `.venv/bin/python -m pytest -q`. Add
  tests for new behaviour using the `client` fixture in
  [`tests/conftest.py`](tests/conftest.py).
  [`tests/test_client_feedback.py`](tests/test_client_feedback.py) is a good
  model.
- **Never use real personal data.** Use the fictional demo cases or make up
  obviously fake people, in code, tests and screenshots.
- **Database changes need a migration.** Add a new idempotent function to the
  end of the list in [`app/migrations.py`](app/migrations.py) (see
  [ADR-006](docs/adrs/006-lightweight-migrations.md)). Never edit an existing
  migration. Old rows must keep working.
- **Follow the layers.** Views in `app/views` stay thin. Logic goes in
  `app/services`, queries in `app/repositories`, choice lists and tables in
  `app/models`. Define a choice list once and reuse it; don't copy it into
  templates.
- **Changes to a case are audited.** Go through `CaseService`
  ([`app/services/case_service.py`](app/services/case_service.py)) so the audit
  log records who changed what. Sensitive free text such as risk notes uses the
  `EncryptedText` column type.
- **Design for a phone on the street first.** Check every screen at 375px wide.
  Use large tap targets and keep the number of taps low.
- **No third-party scripts, CDNs or AI services.** The Content Security Policy
  blocks them, and this data is about vulnerable people. Use the vendored
  assets already in `app/static`.
- **Forms carry a CSRF token.** Copy the `csrf_token()` hidden input from any
  existing form.
- **Keep demo data and docs in step.** Update
  [`app/services/seed_service.py`](app/services/seed_service.py) so the demo
  shows your feature. If workers will see a difference, update
  [`docs/user-guides/frontline-worker.md`](docs/user-guides/frontline-worker.md).
- **Use the team's words.** Write key worker, case note, support provided and
  Core / Settled / EU in the interface, not developer terms.
