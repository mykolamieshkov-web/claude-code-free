# Technical Task: Restore and Refine the Claude-Free Terminal Dashboard

**Project:** claude-free  
**Task type:** Terminal UI/UX improvement  
**Role:** Freelance Python / CLI engineer or autonomous AI coding agent  
**Priority:** Interface fidelity, usability, reliability  
**Platform:** macOS Terminal  
**Existing stack:** Claude Code CLI, Python dashboard, OpenRouter API

## 1. Job to Be Done (JTBD)

When I launch Claude Code through my `claude-free` launcher, I want to see a polished, informative terminal dashboard that communicates the current model, API connectivity, context consumption, request quota, and remaining usage limits.

I want to understand the state of my AI coding session at a glance, without having to execute additional commands or inspect API responses manually.

The interface should feel like a cohesive terminal application rather than a collection of unrelated status messages.

## 2. Reference Interface and Current Problem

Use the supplied terminal screenshots as visual references.

The intended interface includes:

- A compact pixel-art mascot.
    
- A clearly identified active model.
    
- A visible connection indicator.
    
- A framed context-usage panel.
    
- A graphical context progress bar.
    
- Context tokens used and remaining.
    
- A separate API request quota indicator.
    
- Remaining requests and reset countdown.
    
- Consistent terminal colors and typography.
    

The current implementation has some of these elements, but the visual hierarchy and behavior are inconsistent between the initial session state and an active session.

The desired result is a consistent interface across idle and active session states.

## 3. Functional Requirements

### A. Header and Model Identification

Display:

- Claude Code application identity.
    
- Current model identifier.
    
- API provider / billing information.
    
- Connection status.
    

The model identifier must remain dynamically sourced from the active configuration.

Connection states:

- Connected: green.
    
- Stale data: yellow.
    
- Disconnected: red.
    

Do not represent a successful API quota request as proof of successful model inference. Keep those states logically separate.

### B. Context Usage Panel

Create a visually distinct context panel with:

- Pixel-art mascot on the left.
    
- Framed panel labelled `CTX`.
    
- Context usage percentage.
    
- Horizontal graphical progress bar.
    
- Tokens consumed / tokens remaining.
    
- Total context-window capacity.
    

Example:

`1% | 13.5k / 986.5k | window 1.0M`

Requirements:

- Update from actual Claude Code session data.
    
- Do not display fabricated or hardcoded usage.
    
- Show a clear waiting state before context data becomes available.
    
- Handle missing or malformed context data gracefully.
    
- Update the display as the session progresses.
    

### C. API Request Quota

Display a separate request quota section:

- Requests used / total limit.
    
- Graphical progress bar.
    
- Requests remaining.
    
- Reset countdown.
    
- Usage status.
    

Example:

`REQ 46/50 | 4 left | resets 3h 47m | WARN`

Status behavior:

- GREEN: sufficient quota.
    
- YELLOW: approaching the limit.
    
- RED: limit reached or API usage unavailable.
    

Thresholds should be configurable rather than scattered throughout the rendering code.

### D. Visual Design System

Use the existing Atom One Dark Pro-inspired palette.

Maintain:

- Consistent spacing.
    
- Clear visual hierarchy.
    
- Readable contrast.
    
- Unicode box-drawing characters where supported.
    
- Pixel-art mascot.
    
- Distinct colors for status indicators.
    
- Minimal unnecessary decoration.
    

The mascot should be consistent across application states.

Do not replace the existing visual concept with a generic terminal dashboard.

## 4. Responsive Terminal Layout

The dashboard must adapt to different terminal widths.

Required behavior:

- Wide terminal: full dashboard with framed context panel.
    
- Medium terminal: compact context panel with readable quota information.
    
- Narrow terminal: simplified layout without broken borders, clipped labels, or overlapping elements.
    

Technical requirements:

- Detect terminal width dynamically.
    
- Account for ANSI escape sequences when measuring visible text.
    
- Avoid horizontal overflow.
    
- Provide an ASCII fallback if Unicode rendering is unavailable.
    
- Keep the dashboard readable at 80 columns.
    

## 5. Session-State Handling

The interface must distinguish between:

1. Application launched, no prompt submitted.
    
2. Prompt submitted, context data available.
    
3. Active session with increasing context consumption.
    
4. Session completed.
    
5. API usage data unavailable.
    
6. Connection lost.
    

Do not display `CTX n/a` indefinitely if valid session data becomes available.

When context information is unavailable, show a deliberate waiting or unavailable state rather than misleading numbers.

## 6. Technical Constraints

The existing working architecture must be preserved:

`Claude Code → OpenRouter → NVIDIA Nemotron 3.5 Super VL (free)`

Current model:

`nvidia/nemotron-3.5-super-vl:free`

Existing implementation locations:

- Launcher: `~/.local/bin/claude-free`
    
- Active dashboard: `~/.claude/openrouter-dashboard.py`
    
- Project dashboard: `project-config/openrouter-dashboard.py`
    
- Configuration: `~/.claude/settings.json`
    

Do not:

- Change the model provider.
    
- Replace OpenRouter with direct NVIDIA NIM integration.
    
- Change API credentials or Keychain services.
    
- Rewrite the launcher.
    
- Remove existing functionality to simplify the interface.
    
- Introduce unnecessary dependencies.
    
- Modify Git history or push changes.
    

The dashboard should continue to use the existing Claude Code statusline integration.

## 7. AI Execution Protocol — Mandatory

This section is mandatory whenever the task is performed by an AI coding agent or LLM.

The AI must operate in an autonomous implementation and verification loop. Completing the first implementation is not considered task completion.

### A. Work Until Acceptance Criteria Pass

The AI must repeatedly execute the following cycle:

1. Inspect the existing implementation and relevant project files.
    
2. Identify the smallest change that moves the implementation toward the requested result.
    
3. Implement that change.
    
4. Run the relevant validation or test.
    
5. Inspect the actual output.
    
6. Compare the result against the requirements and visual references.
    
7. Identify any remaining discrepancy.
    
8. Correct the discrepancy.
    
9. Repeat verification.
    

Continue this cycle until all applicable acceptance criteria pass.

Do not stop merely because:

- The code compiles.
    
- A script executes without errors.
    
- A synthetic test passes.
    
- The first visual rendering looks acceptable.
    
- The implementation appears complete from source-code inspection.
    

The actual rendered terminal interface must be evaluated.

### B. Autonomous Self-Correction

The AI is responsible for detecting and correcting its own implementation mistakes.

When a test fails:

- Identify the actual cause.
    
- Make the smallest relevant correction.
    
- Rerun the failed test.
    
- Recheck any functionality potentially affected by the change.
    

When visual output differs from the reference:

- Identify the specific layout or styling discrepancy.
    
- Correct it in the implementation.
    
- Render and inspect the interface again.
    

Do not report a requirement as complete while its verification is failing.

### C. No Arbitrary Stopping After the First Attempt

Do not impose an arbitrary number of implementation-and-verification iterations.

The task remains active until:

- All applicable acceptance criteria pass; or
    
- A genuine external blocker makes further progress impossible without user input, permissions, credentials, unavailable services, or a change in scope.
    

Do not repeat an identical failed operation without changing the underlying cause.

If a blocker occurs:

1. Stop the affected operation.
    
2. Preserve the current working state.
    
3. Explain the exact blocker.
    
4. State what input or action is required.
    
5. Continue with independent parts of the task where possible.
    

Never claim success based on an unverified assumption.

### D. Efficiency and Minimal Resource Consumption

Use the shortest and most effective methods available.

The AI should behave like an experienced senior engineer optimizing for delivery rather than code volume.

Mandatory principles:

- Inspect before modifying.
    
- Reuse existing working functionality.
    
- Prefer surgical edits over rewrites.
    
- Prefer native Python and standard-library capabilities when sufficient.
    
- Avoid unnecessary dependencies and build systems.
    
- Avoid redundant diagnostics.
    
- Avoid repeatedly reading unchanged files.
    
- Avoid running broad test suites when a targeted test is sufficient.
    
- Reuse test results when the underlying code and environment have not changed.
    
- Do not generate unnecessary documentation or abstractions.
    
- Do not introduce features outside the requested scope.
    
- Minimize unnecessary LLM reasoning and token consumption.
    

Choose the smallest reliable implementation that satisfies the acceptance criteria.

Efficiency must never come at the expense of correctness or verification.

### E. Preserve Working Functionality

Before changing code, identify the existing working behavior that must remain intact.

After each relevant change, verify that it has not regressed.

Do not sacrifice:

- OpenRouter connectivity.
    
- NVIDIA Nemotron model configuration.
    
- Keychain credential retrieval.
    
- Existing quota retrieval.
    
- Claude Code statusline integration.
    
- Existing session-context parsing.
    

Do not change unrelated configuration to resolve a visual issue.

### F. Final Verification Report

Before declaring the task complete, provide a concise report containing:

- Acceptance criteria passed.
    
- Tests executed and their results.
    
- Visual verification status.
    
- Files changed.
    
- Existing functionality preserved.
    
- Known limitations or external blockers.
    

Clearly distinguish between:

- Verified working functionality.
    
- Functionality tested only with synthetic data.
    
- Functionality that could not be tested in the actual environment.
    

The AI must not claim that the task is complete while required acceptance criteria remain unverified.

## 8. Error Handling

The current environment reports:

`Model "nvidia/nemotron-3.5-super-vl:free" isn't recognized`

Model inference has nevertheless been confirmed to work through OpenRouter.

The environment also reports HTTP hook failures:

`ECONNREFUSED 127.0.0.1:19847`

These are separate integration issues and are not the primary scope of this UI task.

Do not attempt to resolve them by changing the model or provider.

Document these warnings separately if they affect the final user experience.

## 9. Acceptance Criteria

The task is complete when:

- The dashboard visually matches the supplied intended design.
    
- The mascot is consistent across interface states.
    
- The active model is displayed dynamically.
    
- Connection status is displayed correctly.
    
- Context usage is populated from actual session data.
    
- Context progress bar updates correctly.
    
- API quota and reset countdown are displayed correctly.
    
- Warning states are visually distinguishable.
    
- Idle sessions display a proper waiting state.
    
- Layout works at 80, 100, and 120+ terminal columns.
    
- No text overlaps or terminal-width overflow occurs.
    
- Existing OpenRouter inference remains functional.
    
- Existing Keychain credential handling remains unchanged.
    
- No unrelated configuration changes are introduced.
    
- Actual Claude Code session output has been inspected.
    
- Failed tests and visual discrepancies have been corrected and retested.
    
- Final verification report has been provided.
    

## 10. Delivery Requirements

Provide:

1. Updated `openrouter-dashboard.py`.
    
2. A concise summary of changed functionality.
    
3. Before/after terminal screenshots.
    
4. Verification results for idle and active sessions.
    
5. A list of known limitations and unresolved warnings.
    

The implementation must be tested against the actual Claude Code session, not only synthetic JSON input.

The goal is to refine and restore the existing dashboard, not redesign the entire application or rebuild its API architecture.

## 11. Definition of Done

A working, visually consistent terminal dashboard that provides an immediate overview of the Claude Code session and OpenRouter usage.

The final implementation must preserve the existing working model connection and require no additional manual commands to monitor session usage.

**Final execution principle: Do not stop at implementation. Inspect, test, compare, correct, and repeat until the requested result is achieved or a genuine external blocker is documented.**