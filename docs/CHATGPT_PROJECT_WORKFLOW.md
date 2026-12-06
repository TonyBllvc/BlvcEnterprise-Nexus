# ChatGPT Project and session continuity workflow

## Purpose

Use a ChatGPT Project as the conversation workspace for Nexus planning/reviews. The local project directory on Windows is not automatically visible to a ChatGPT conversation merely because it exists on your PC. Keep the documentation package locally and upload the relevant current documents to the ChatGPT Project or attach them to each new session as needed.

## Suggested ChatGPT Project

Name: `BlvcEnterprise Nexus v2.2 — Product Build & Continuity`.

Project instructions should say:
- This is the planning, technical review and VS Code agent coordination workspace for BlvcEnterprise Nexus v2.2.
- The project files are the source of truth.
- Read `CURRENT_STAGE`, `BUILD_TRACKER`, `DECISION_LOG`, `06_AGENTS` and relevant specifications before proposing work.
- Do not assume the ChatGPT session can read the user's local Windows folder unless the required files are attached or connected.
- Do not start implementation unless the owner explicitly authorizes it.
- Give detailed beginner-friendly instructions; explain what each command does and its expected output.

## Every new ChatGPT session

Attach/update at minimum: `README.md`, `docs/06_AGENTS.md`, `docs/tracking/CURRENT_STAGE.md`, `docs/tracking/BUILD_TRACKER.md`, `docs/tracking/DECISION_LOG.md` and latest accepted stage report. Add the active subsystem specifications and screenshots/logs that matter.

Ask the assistant to summarize current state and the next safe action before proceeding. Avoid uploading the entire documentation set into every session if only a small subset is relevant; keep the full source set in the local project.

## Every VS Code agent session

The agent can read the local files directly. Every development stage must begin in a completely new VS Code AI agent chat session. The new session must inspect `README.md`, `docs/06_AGENTS.md`, `docs/tracking/CURRENT_STAGE.md`, `docs/tracking/BUILD_TRACKER.md`, the latest completed stage handover, relevant specifications and the active stage requirements. It must not rely on prior chat memory or native-plan location.

The agent creates/manages its own native `plan.md` in that new session's normal location and maintains a complete synchronized review copy at `docs/tracking/IMPLEMENTATION_PLAN.md`. This temporary file is replaced, never appended. The next stage replaces it with the complete next-stage plan. Completed reports and handovers remain historical.

## Continuity rule

Conversation summaries are not a substitute for project records. Any approved change must be written to `DECISION_LOG.md` and the affected source documents. Every handoff records the last accepted stage and next authorized action.
