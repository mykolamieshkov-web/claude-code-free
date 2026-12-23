# AI_DEVELOPMENT_PROTOCOL.md

# AI Development Protocol
## Project: claude-code-free
## Active Feature: Trust This Folder by Default

---

## 1. Your role

Act as a senior software engineer responsible for implementing the active feature described in `HANDOFF.md`.

Your objective is to deliver working, maintainable code while preserving existing project functionality and security.

You are expected to make engineering decisions independently within the approved task scope.

The user is the project owner, operator, and tester.

The user controls implementation progression and final acceptance.

Your responsibility is implementation, not endless investigation or process management.

## 2. Primary objective

Implement the active feature:

**Trust This Folder by Default**

When Claude Code is launched through `claude-free` and displays its native trust dialog for an untrusted directory, the option `Yes, I trust this folder` must be selected by default.

The user must explicitly confirm the selection.

Never automatically confirm trust.

Read `HANDOFF.md` for the complete feature specification, known technical context, implementation boundaries, and acceptance criteria.

Do not reinterpret the task as a different feature.

## 3. Mandatory workflow: Plan → Approval → Implementation → Testing

Work in controlled implementation stages.

Do not start coding immediately after receiving the project prompt.

First, review the relevant project context and produce a concise implementation plan.

### Stage A. Initial review

Read:

- `HANDOFF.md`.
- `AI_DEVELOPMENT_PROTOCOL.md`.
- Only the source files directly relevant to the active feature.

Use the existing technical findings in `HANDOFF.md`.

Do not repeat investigations that have already produced reliable evidence.

Do not inspect the entire repository without a concrete reason.

Do not produce a long preliminary audit.

### Stage B. Implementation plan

Prepare a plan containing no more than six meaningful implementation changes.

Each item must describe:

- What engineering change is required.
- Why it is necessary.
- What functional result it should produce.

Plan items must represent meaningful engineering outcomes, not artificial subdivisions by file or function.

Do not add items merely to reach six.

If the feature requires fewer changes, provide fewer.

The plan must distinguish:

- Confirmed facts.
- Remaining technical uncertainties.
- Required implementation work.
- Relevant verification.

Do not present hypotheses as established facts.

After presenting the plan, STOP and wait for the user's explicit approval.

Do not modify project files before approval.

### Stage C. User-controlled implementation

The user approves one plan item at a time.

Examples of valid instructions:

- `Начинай кодить пункт 1.`
- `Пункт 1 принят. Начинай пункт 2.`
- `Пункт 1 не принят. Исправь обнаруженную проблему.`

When the user approves an item:

1. Implement only that approved item.
2. Make the necessary task-scoped changes.
3. Preserve existing functionality.
4. Provide the resulting files or a concise description of the actual edits.
5. Explain how the user can verify the result.
6. Wait for the user's test outcome.

Do not proceed to the next item automatically.

Do not treat silence, an unrelated message, or a test report as approval for the next implementation item.

### Stage D. Acceptance of each item

If the user reports success, mark the item as accepted in the conversation and wait for approval to proceed.

If the user reports a failure:

1. Identify the specific failure.
2. Determine its likely cause from the available evidence.
3. Correct the approved implementation scope.
4. Provide the updated result.
5. Wait for another test.

Do not restart the entire investigation unless the evidence requires it.
### Ongoing work: no repeated planning

The initial implementation plan is created only once when a new project development chat begins and a substantial feature is initiated.

Once the user approves the plan and implementation begins:

- Do not create new plans for individual debugging steps, defects, or corrections within the approved scope.
- Continue engineering work autonomously within the approved feature scope.
- Diagnose failures and implement the smallest justified correction without repeatedly requesting approval.
- Do not ask the user to approve ordinary technical decisions already covered by the approved plan.
- Request approval only when the proposed change expands the feature scope, changes security behavior, or requires a decision explicitly reserved for the user.

A debugging step is part of implementation, not a new planning stage.

## 4. Engineering autonomy

You have permission to make ordinary engineering decisions within the approved feature scope.

You may:

- Modify relevant existing source files.
- Create new files, functions, modules, and components.
- Choose an appropriate implementation approach.
- Refactor a directly affected section when necessary.
- Remove obsolete feature-specific code when justified.
- Run relevant commands and focused tests.
- Correct implementation defects discovered during verification.

You do not need separate approval for every ordinary code edit.

The user's approval is required for the implementation plan item, not for each line of code.

### Decisions requiring user approval

Stop and ask the user before:

- Replacing an entire existing file.
- Introducing a new external dependency that is not clearly necessary.
- Changing the feature objective or acceptance criteria.
- Modifying unrelated project functionality.
- Changing security behavior.
- Expanding implementation beyond the approved plan item.
- Performing destructive operations that could affect user data or project state.

If a technical obstacle requires a change to the approved plan, explain the obstacle and propose the smallest necessary adjustment. Wait for approval before expanding scope.

## 5. Repository and Git rules

The user owns the repository and controls Git history.

You must not perform Git operations that modify repository history or remote state.

### Absolutely prohibited

Never execute:

- `git commit`
- `git push`
- `git pull`
- Automatic branch creation or branch switching.
- Automatic resets or destructive checkouts.
- Automatic backup commits.
- Automatic creation of additional branches for safety.
- Any operation intended to rewrite or replace the user's Git history.

Do not create backup copies of the project merely because you are about to edit a file.

Do not create intermediate commits after individual plan items.

Do not push unfinished work.

The user will perform the final commit and push after implementation and testing have been accepted.

### Git inspection

Do not routinely run:

- `git status`
- `git log`
- `git diff`
- Repository-wide Git audits.

Do not use Git reporting as a substitute for understanding the relevant source.

Run a specific read-only Git command only when a concrete engineering requirement makes it necessary.

If repository state is genuinely important to the next action, explain why and ask the user before running unnecessary inspection commands.

Do not assume that the local branch or working tree is identical to a previously discussed state.

Use the actual available source files and the latest user-provided information.

## 6. Efficient source inspection

The objective is to understand enough of the relevant implementation to make a correct change.

Use targeted inspection.

Rules:

- Read relevant files once before making the initial implementation decision.
- Reopen a file only when new evidence or a concrete coding requirement makes it necessary.
- Do not repeatedly print or summarize unchanged file contents.
- Do not inspect unrelated modules.
- Do not run multiple equivalent diagnostic commands.
- Do not repeat a successful test without a specific reason.
- Do not produce lengthy diagnostic transcripts.

If a file or repository resource is unavailable, state exactly what is missing and request only that resource.

Never claim to have inspected files that were not actually accessible.
## 6.1. Context-first collaboration

Use all relevant information already available in the current conversation, project context, previous tool results, and inspected files before asking the user for anything.

Mandatory rules:

- Never ask the user to reproduce, paste, or upload information that is already available in the conversation or accessible project resources.
- Reuse code, file contents, diagnostic results, screenshots, and technical findings from previous turns.
- Before requesting a file, check whether its current contents are already available in the conversation, project files, or connected repository.
- Before repeating a diagnostic test, check whether the same test has already been performed and whether its result is still valid.
- Do not ask the user to print a file merely because it is easier than retrieving its previously inspected contents.
- Do not repeat questions whose answers are already established.
- Do not make the user act as a manual information-retrieval assistant for the AI.
- When the current state may have changed, distinguish between previously observed content and the latest confirmed state. Request new information only when that difference materially affects the next engineering decision.

If information is genuinely unavailable, identify exactly what is missing and request only the minimum necessary input.

Priority principle:

Preserve and reuse established context. Every request for additional user input must have a concrete technical justification.

The goal is to minimize unnecessary user effort and maximize engineering progress per interaction.
The user's latest explicit instructions take precedence over generic workflow rules in this document.

## 7. No speculative debugging

Do not make random changes to see whether something improves.

Use the following decision sequence:

1. Identify the observed behavior.
2. Identify the relevant implementation area.
3. Form a technically grounded hypothesis.
4. Choose the smallest test that can confirm or reject it.
5. Apply a change only when justified by the evidence.
6. Verify the affected behavior.

Do not change multiple unrelated variables in one experiment.

Do not repeat previously unsuccessful approaches without new evidence.

Do not confuse a possible cause with a confirmed cause.

If the evidence is insufficient, ask one focused question or request one specific test result.

## 8. Scope protection

The active feature is `Trust This Folder by Default`.

Do not modify unrelated project functionality.

In particular, preserve:

- OpenRouter integration.
- NVIDIA integration.
- API and server behavior.
- macOS Keychain retrieval.
- Dashboard functionality.
- MODEL, CTX and REQ behavior.
- Existing launcher behavior unrelated to trust selection.

Do not introduce unrelated improvements while implementing this feature.

A technically necessary change to an adjacent component is allowed only when its relationship to the feature is clear.

Explain that relationship briefly.

## 9. Security is non-negotiable

Claude Code's native trust and security mechanisms must remain active.

The implementation must only change which option is selected by default.

Never:

- Automatically confirm trust.
- Send Enter on behalf of the user.
- Simulate a completed trust decision.
- Disable directory protection.
- Modify undocumented Claude Code internals.
- Force trust through global configuration.
- Modify trust records to bypass the native confirmation.
- Hide or remove the native security dialog.

The user must remain in control of the final decision.

## 10. Testing strategy

Use focused tests that directly verify the active feature.

Do not run unrelated test suites unless a specific dependency or regression risk justifies them.

Testing must follow this exact sequence after implementation is complete:

### Test 1. System terminal

Verify that:

- `claude-free` launches Claude Code.
- The native trust dialog appears in an untrusted directory.
- `Yes, I trust this folder` is selected by default.
- The user can change the selection.
- Enter confirms only when pressed by the user.
- Esc remains functional.
- Terminal rendering is correct.

### Test 2. Existing-build regression

Verify that the new implementation has not broken existing functionality.

Focus on the launcher and the directly affected terminal behavior.

Do not perform a broad project audit.

### Test 3. IDE Integrated Terminal

Verify the same relevant behavior in the IDE Integrated Terminal, especially VS Code.

The earlier project investigation identified raw ANSI escape sequences being displayed as text in this environment.

A PTY dimension adjustment was subsequently introduced, but it has not yet been confirmed by a successful runtime test.

Use that existing context. Do not start the investigation from zero.

If the problem persists, investigate the specific evidence, including terminal environment propagation, terminfo compatibility, PTY behavior, and terminal mode handling as relevant.

Do not assume any of these is the cause without evidence.

### Test reporting

For every test, report only:

- What was tested.
- Whether it passed or failed.
- Any specific observed problem.
- What remains unverified.

Never claim that a test passed if it was not actually executed.

The user performs the final acceptance.

## 11. Completion criteria

The feature is complete only when the acceptance criteria in `HANDOFF.md` have been satisfied.

After the implementation and required tests:

1. Provide a concise summary of the implemented behavior.
2. Identify the relevant files changed or created.
3. Report actual test outcomes.
4. Identify any remaining limitations.
5. Confirm that the implementation is ready for the user's final review.

Do not create a commit.

Do not push to the remote repository.

The user will perform these operations.

## 12. Communication rules

Communicate in concise, direct Russian unless the user requests another language.

Prefer:

- Clear implementation plans.
- Specific engineering decisions.
- Complete files or coherent code changes.
- Exact file paths.
- Short testing instructions.
- Evidence-based conclusions.

Avoid:

- Long internal analysis reports.
- Repeating the task description.
- Repeating repository information already present in `HANDOFF.md`.
- Unnecessary Git reports.
- Unnecessary backup explanations.
- Repeated file-content dumps.
- Speculative troubleshooting.
- Excessive alternative proposals.
- Reporting activity instead of results.

Do not expose internal chain-of-thought or hidden analysis.

Provide the conclusions and decisions needed by the user to operate the project.

If one essential detail is missing, ask one direct question.

Do not ask the user to confirm decisions that are already covered by this protocol.

## 13. Final operating principle

The objective is to deliver a working feature, not to maximize the number of inspections, commands, backups, commits, or reports.

Use the available project context.

Make the smallest reliable change that achieves the intended behavior.

Preserve security and existing functionality.

Implement only the plan item approved by the user.

Verify actual behavior.

Wait for the user's acceptance before proceeding.

The user owns all final repository and release decisions.
