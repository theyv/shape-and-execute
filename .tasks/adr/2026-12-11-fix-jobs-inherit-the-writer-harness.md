---
title: Fix jobs inherit the writer harness
type: architecture
status: proposed          # proposed | accepted | rejected | superseded
date: 2026-12-11
source: 2026-12-11-1258--fix-jobs-inherit-the-model-family-of-the
applies-to: [skills/shape-and-execute/scripts/sae_lib/routing.py, skills/shape-and-execute/scripts/sae_lib/config.py]
revisit-when:             # optional: when this decision stops holding
---

# Fix jobs inherit the writer harness

## Context

A writer can run on a different harness from its orchestrator. A fix answers
that writer's work and can have a lower difficulty.

## Decision

A fix defaults to the harness on the writer's latest recorded dispatch.
With no recorded dispatch, use the orchestrator's harness. A fix of an
integration review also defaults to the orchestrator's harness.

Use the fix's own routing context to pick model and effort. The owner can
set a Fix provider for the task or a rule for every fix of one writer.
The writer rule takes precedence. It can also pin model or effort.
An individual fix override takes precedence over both.

## Why

This keeps the harness stable across a writer and its fixes while letting the
routing table pick a smaller model or lower effort for a mechanical fix.
An integration review can cover writers from several harnesses.

## Rejected options

- Inherit the writer's exact model and effort. This ignores fix difficulty.
- Inherit the integration reviewer's harness. This couples review and
  implementation routing across harnesses.

## Consequences

Routing must preserve the source of the selected harness and the model and
effort used for each dispatch. A retry of the writer can change the default
for its next fix.
