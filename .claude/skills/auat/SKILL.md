---
name: auat
description: Select and perform Gherkin acceptance scenarios as a user on the project's remote Windows desktop. Inspect the live UI and document evidence. Also use for playbooks, UI coverage, protocol upgrades and explicitly requested CI checks.
---

# AUAT acceptance testing · protocol 1.5.1

You execute the scenarios. For an AUAT request, read Gherkin and use the actual application through the remote desktop skill. A scenario needs no JavaScript function, step registration or CI pass. Do not replace a desktop session with a browser preview, replay, script, DOM inspection or internal calls. Keep automated results separate.

## 1. Select the work

Work in the application repository. Read its instructions, `docs/guides/AUAT.md` or equivalent, `qa/auat/ui-map.md`, the playbook in `qa/auat/playbook/` and any additional playbook declared in `auat.json`. Check every additional suite listed by the project, even outside those folders. Follow references to the original procedures, fixtures and safety requirements. The project's ordering, stop rules, profile continuity, resumption, evidence storage and cleanup rules take precedence over the defaults below. Check for a compatible suspended session before starting a new one. A missing engine does not prevent reading a playbook.

1. Honor the requested scope. For a feature, find scenarios covering its entry points, changes, shared controls, dependent journeys, error recovery, cancel, keyboard paths and persistence. For smoke, follow the project's smoke list. For a full suite, account for every case. If the request is general, use the project's acceptance priorities and explain the selection. Start with critical paths and changed behavior.
2. List selected IDs, source files, relevant tags, prerequisites and expected outcomes before acting. Include applicable `@manual` cases. Read inherited backgrounds and rules. Expand each outline row with its actual values and retain its row ID. Preserve project identifiers and distinguish repeated legacy IDs by file and line.
3. Read the actual steps regardless of tags or runner status. `connected`, `missing step`, automation counts and `BLOCKED_MISSING_STEP` describe the optional runner alone. Never filter the agent's selection with them. A case requiring a particular device, service or protocol keeps that requirement. Do not silently drop it or claim a similar UI action proves it.
4. Derive controls and routes from the guide, the current UI and the task. Where wording is ambiguous, inspect the linked procedure and screen before deciding. Preserve the expected result. Identify the precise missing information if a reliable check remains impossible.

For execution, leave the playbook unchanged. Report any uncovered behavior as a coverage gap and continue with applicable scenarios. Write new Gherkin only when the user asks to extend coverage.

## 2. Prepare the environment and run each existing scenario

An AUAT request needs a remote desktop with mouse and keyboard for every selected case, including cases that also have automated steps. Before starting or using a VM, follow the selection procedure in `windows-vm`. Verify a VM the user named for this run. Otherwise present the compatible options in the harness's single-choice picker and wait for the user, even for one VM. Reuse that choice only within this run. An inventory request alone needs no selection.

Use the project's `windows-vm` skill (`.claude/skills/windows-vm/SKILL.md`) for machine selection, mouse, keyboard, screen capture and cleanup. Keep the desktop exclusive. Never operate the user's own computer as a fallback. Only start a paid VM, install software, use a live service, send data or take an irreversible action with the required authorization. Use isolated synthetic accounts, files and services. Never use production data or real mailboxes.

- Confirm the requested application, build, window, test profile and entry state on screen. For a desktop app, open the real executable. For a web case, use the site's authorized test instance in a visible remote browser. A device-specific claim needs the required device.
- **Background and Given** — for each case or example row, inspect the starting state. Use the app to create any missing synthetic records and reach the required state. Use the project's authorized setup for external prerequisites. Verify the result on screen before the first When. If a prerequisite remains unavailable, mark the case blocked and record the reason. Keep the action under test for the When step.
- Example — if the test requires an existing item to rename, create and save a test item, then find it in the list. Only then rename it and check the new name.
- Record how to reproduce and reset the state. Reset independent variants and preserve state within a linked journey.
- **When** — choose the next action from the current screen. Use one gesture and observe the changed screen before continuing. Follow menus, dialogs, shortcuts and navigation as a person would. Wait for visible readiness. Respect side effects and `@once`.
- **Then** — compare each expectation with the visible state. For saved data, reopen the record or use another view when the scenario calls for persistence. Check for obscured controls, clipped text, lost focus, misleading feedback and awkward interactions even on successful paths. Capture evidence as it occurs.
- Example — if asked to cancel a change, note the original value, edit through the visible form, choose Cancel, reopen it and read the value. Seeing a dialog close alone leaves persistence unverified.

## 3. Record and deliver

Use the project's prescribed session and evidence store. When none is prescribed, keep `report.md` and `images/` in a new ignored project folder such as `qa/auat/engine/runs/<timestamp>-interactive/`. Keep sensitive content out of screenshots and reports. Record start and end times, build, VM, fixture, selected scope and rationale. For each ID and row, record the starting state, actual gestures, expected and observed results, timestamps and relative evidence paths. Reference video only when a recording exists.

| Outcome | Evidence required |
|---|---|
| passed | All required steps performed and all expectations observed on the requested target. |
| failed | A concrete discrepancy in the correct environment. Include the failing step, reproduction and screenshot. |
| blocked | A missing prerequisite, permission, inaccessible target or unverifiable condition. Name the obstacle and last confirmed state. |
| not run | No attempt. Identify exclusions and remaining work. |

Keep a blocked or incomplete case out of the pass count. Record retries and uncertain side effects. Preserve both the original observation and any retest. Never weaken a scenario to make it pass. Stop and clean up according to `windows-vm`, including on a failed or interrupted run.

Deliver counts by environment, confirmed defects and visual findings with evidence, untested scope and reasons, the report location and final VM status. Report when no desktop was reached. Do not fix the application, publish or push without authorization.

## 4. Maintain the playbook when requested

Preserve existing scenarios and original references. Map screens, routes, controls, gestures, ready signals, prerequisites and full journeys to IDs in `qa/auat/ui-map.md`. Cover smoke, UI quality, navigation, controls and forms, and end-to-end journeys in the project's existing structure. Include error paths, back, cancel, interruptions, keyboard access and relevant layout variations. Record outdated labels or missing coverage.

Write in the project's language, with a unique ID, reproducible synthetic context, a concrete action per sentence and observable checks. Use backgrounds and examples for shared setup and variants. Follow the project's Gherkin syntax. New user procedures stand alone. Do not write code to translate each sentence into a function.

## 5. Separate automation and protocol maintenance

Only when the user explicitly requests automation or a GitHub Actions run, use the project's own CI instructions. `inventory`, `check`, `units`, `connected`, `steps.mjs`, `setup.mjs` and runner-specific tags belong to this path. Follow the project guide for technical assertions, counter-proofs and failure judgments. Review the actual report, video and images where available. Label plans, previews, simulated services and native technical checks accurately. None counts as an interactive pass.

For onboarding or an authorized upgrade, check the template changelog and run `node auat.mjs protocol <project>` from the template checkout. Use `init` for a new project or `upgrade` for a managed one. Check local changes first. Obtain approval for legacy adoption. Preserve project-owned files and private settings. Inspect reported template changes and missing scaffold against the project's own layout. Verify the installed version and project machine discovery. The application never calls the template repository during tests.
