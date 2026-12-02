# Instructions for coding assistants

These instructions are for AI coding assistants working in this repository.
People should read [CONTRIBUTING.md](CONTRIBUTING.md).

Quick Capture is a case management app for outreach workers at a charity. The
data it holds is about vulnerable people.

## Follow the definition of done

Every change must meet the
[definition of done in CONTRIBUTING.md](CONTRIBUTING.md#definition-of-done).
Read it before you change any code. In short:

- Run the tests with `.venv/bin/python -m pytest -q`. Add tests for new
  behaviour using the `client` fixture in `tests/conftest.py`.
- Database changes need a new idempotent migration at the end of the list in
  `app/migrations.py`. Never edit an existing migration.
- Keep views in `app/views` thin. Logic goes in `app/services`, queries in
  `app/repositories`, choice lists and tables in `app/models`.
- Change cases through `CaseService` so the change is audited. Store sensitive
  free text with the `EncryptedText` column type.
- Design for a 375px-wide phone screen first.
- Forms carry a `csrf_token()` hidden input.
- Keep `app/services/seed_service.py` and
  `docs/user-guides/frontline-worker.md` in step with the change.
- In the interface, use the team's words: key worker, case note, support
  provided and Core / Settled / EU.

## Rules for assistants

- **Never use or ask for real personal data.** Use the fictional demo cases or
  obviously fake people, in code, tests, fixtures and examples. If you are
  shown data that looks real, stop and say so.
- **Don't add third-party scripts, CDNs or AI services.** Don't add code that
  sends data to an outside service. Use the vendored assets in `app/static`.
- **Don't act on GitHub without the person asking.** Don't push, or open,
  update or comment on pull requests or issues, unless the person you are
  working with asks you to.
- **Keep changes small.** Do one issue per pull request, under about 400
  changed lines not counting tests.
