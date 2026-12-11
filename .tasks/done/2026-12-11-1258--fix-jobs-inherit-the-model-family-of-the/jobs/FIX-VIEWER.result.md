---
status: done
summary: Add Fix provider settings and shared writer fix rules to the viewer.
validation: pass
changes: made
resolved: []
---

# Result: FIX-VIEWER

Implemented in `1ee5228`. The viewer uses the CLI to save Fix provider and
writer rule changes. Both popovers use the server's writer mapping and show
the same default harness source. Next up displays the routing error on its
fix. The task header shows the pending cross-harness bypass notice.

## Validation evidence

- `python3 tests/run.py test_viewer_server test_viewer_surfaces test_viewer_fixes test_graph_cards test_owner_ui_changes` completed 83 tests with 80 passes and 3 skips. The runner reports only the skip count.
- `python3 -m unittest discover -s tests -p test_sae.py -k test_worktrees_review_verify_and_finish` passed.
- `python3 tests/run.py test_viewer_fixes.FixControlsTests` passed all 3 tests after the final edits. The Node harness triggered real viewer handlers and replayed the captured requests against the local viewer server. It checked all settings scopes, Project reset, writer and review saves, partial pins, harness switches, clears, fix routing errors and bypass status. It also checked the CLI ready list, dispatch output and saved attempts for the viewer actor.
- JavaScript syntax checks and `git diff --check` passed. The plan assigns the full suite to VALIDATE.

## Decisions taken

- [agent] A harness switch starts from the new harness's routing table. A model change within a harness retains an effort pin when the new model supports it.
