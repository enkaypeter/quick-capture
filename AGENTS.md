# Working on Quick Capture

Quick Capture is a phone-first case management app for Simon on the Streets.
Volunteers develop it with the charity. Work should support the agreed MVP,
remain understandable to the next volunteer, and protect the people whose
information the app may hold.

## Before making changes

1. Read [CONTRIBUTING.md](CONTRIBUTING.md), including the definition of done.
2. Read the relevant issue, comments and linked PRs. Check the current code and
   tests before assuming an open issue is still unimplemented. Follow the scope
   agreed with the contributor; propose unrelated improvements separately.
3. Read [the architecture](docs/architecture.md) and the ADRs relevant to the
   change in [docs/adrs](docs/adrs). Extend the existing Flask application and
   its layers. Discuss significant changes before implementing them, as described
   in [decision-making](CONTRIBUTING.md#decisions-and-documentation).

## While working

- Use fictional data in prompts, fixtures, logs, examples and screenshots.
  Never request or upload real case data or secrets to an assistant. If supplied
  material appears to contain them, stop using it and request a synthetic or
  redacted replacement without repeating the sensitive content.
- Keep route handlers thin, business logic in services, database queries in
  repositories, and shared choices and entities in models. Preserve case audit
  logging, authorisation, CSRF protection and existing encryption controls.
- For schema changes, read [ADR-006](docs/adrs/006-lightweight-migrations.md).
  Append an idempotent migration and preserve compatibility with existing rows;
  do not rewrite deployed migrations.
- For case visibility, authentication, data handling or external integrations,
  read [security controls](docs/operations/security-controls.md) and relevant
  ADRs before editing. Use vendored browser assets and the existing private
  transcription service. Discuss new external services or data transfers first.
- For UI changes, use the charity's agreed language and check a 375px-wide phone
  layout. Update affected demo data and user guidance when behaviour changes.
- Treat code and tests as evidence of current behaviour, and accepted decisions
  as intended constraints. Flag contradictions, investigate them, and seek a
  decision if necessary. An implementation does not silently supersede an ADR.

## Before handing over

Run the checks in the [definition of done](CONTRIBUTING.md#definition-of-done).
Report what changed, checks actually run, results and any remaining limitations.
Describe blocked or unrun checks honestly. The contributor remains responsible
for understanding and reviewing agent-generated work.

Push or create, edit or comment on GitHub issues and PRs only when the contributor
has authorised that work. Use a branch in their fork and target upstream `main`;
see the [repository constraint](docs/adrs/010-repository-and-deployment-continuity.md).
Peer review does not grant merge or deployment authority. Merge and deployment
require explicit authorisation and the appropriate existing permissions.

For deployment or live-data questions, read the
[deployment guide](docs/operations/deployment.md) and
[go-live checklist](docs/operations/go-live-checklist.md). A merged PR or a
working demo does not establish readiness for live data.
