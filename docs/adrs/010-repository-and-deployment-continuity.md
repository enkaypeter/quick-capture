# ADR-010: Keep the current repository until deployment can transfer

Status: Accepted

Quick Capture is developed by volunteers for Simon on the Streets. The project
intends to move to another repository, but `enkaypeter/quick-capture` currently
provides the project's deployment route. Moving development before another
repository can deploy would disrupt the ability to deliver customer feedback.

Continue development here using branches in contributors' forks and PRs against
upstream `main`. The repository is owned by a volunteer, so final merge remains
with the owner or maintainers explicitly granted permissions. Encourage peer
reviews to prepare changes for that final review; do not assume additional
repository or deployment permissions.

This accepts a temporary ownership and merge bottleneck in exchange for
deployment continuity. It does not choose a permanent host or declare the app
ready for live data. Existing deployment permissions and the
[go-live requirements](../operations/go-live-checklist.md) remain in force.

Revisit migration when the team has agreed the destination and verified its
deployment, recovery and access arrangements. Capture the cutover decision and
update contributor instructions when that condition is met. Until then,
migration preparation must not block agreed MVP work.
