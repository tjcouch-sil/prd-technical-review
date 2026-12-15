# Investigation agents

Two read-only agents, dispatched in one message so they run in parallel. Fill in the `<…>` parts.
Both read code at the remote default branch, never the working tree (checkouts are often on
unrelated feature branches). Fetch every repo first.

Every prompt starts with the same guard, because review agents have edited files despite
read-only instructions:

> READ-ONLY task. Do not modify, check out, stash, commit, build, or run apps in any repo. Read
> code with `git -C <repo> show <ref>:<path>` and `git -C <repo> grep <pattern> <ref>`. Cite every
> claim as file:line at the ref you read. Mark anything you could not verify as Unknown or
> Inferred. Never quote a password, key, token or other credential you find; say where it is.

Snapshot `git status --short` in each repo before and after the run; if anything changed, tell
the user.

## Agent 1: How Paratext 9 does it (subagent type `pt9-archaeologist` if available, else general-purpose)

> Context: I'm reviewing the technical feasibility of a PRD that ports these Paratext 9 features
> to Paratext 10: <features, with the PRD's Paratext 9 names>. Paratext 10 consumes the
> ParatextData NuGet <version from paranext-core c-sharp/ParanextDataProvider.csproj,
> `ParatextPackageVersion`>, built from the Paratext 9 source at <Paratext checkout>. Read ref
> <the release branch matching that version, e.g. origin/9.5_Release>. The PRD text is at
> <path>.
>
> The one thing I need most: for each behavior, is the logic in ParatextData (reusable by
> Paratext 10 through the NuGet; give the public class and method) or in another assembly (must
> be ported)? For logic outside ParatextData, name the assembly, its target framework, whether
> it's published where Paratext 10 restores packages, what ties it to Paratext 9 (WinForms, HTML
> output, other UI code), and how many lines of non-UI logic Paratext 10 would need.
>
> Investigate: <the behaviors each must-have depends on: what data exists, how it is computed,
> permission checks, what gets written, error handling, anything localized or stored>. Note the
> cost of anything expensive (per-item process calls, whole-file reads) and any comments in the
> code about performance or known defects. For every operation that changes or removes project
> data (books, notes, settings, other project files), report what it does when that data was
> created, removed or changed since the point the operation refers to, or changed by someone else
> through sync. Cite any tests that pin that behavior.
>
> Then check each of these PRD claims about Paratext 9 against the code, with a verdict
> (Confirmed / Partly / Refuted) and evidence: <claims>.
>
> Return a report per behavior, a summary table (Behavior | ParatextData public / internal /
> Paratext 9 UI | Key symbol | Port notes), and a list of open points. Do not propose Paratext 10
> designs.

## Agent 2: What Paratext 10 already has (general-purpose)

> Context: I'm reviewing the technical feasibility of a PRD for Paratext 10: <one-paragraph
> summary of the must-haves>. The PRD text is at <path>. Repos and refs:
> - paranext-core @ origin/main (open-source core: c-sharp/, extensions/src/, lib/, src/)
> - paratext-10-studio @ origin/main: its `repo-patches/paranext-core.patch` carries the
>   closed-source C# backend for several features (history, sync, and more); read the patch
>   itself, because the code does not exist in paranext-core
> - paratext-bible-internal-extensions @ origin/main
> - paratext-bible-extensions @ origin/main
>
> For each need below, report exists / partial / missing with file:line (patch:line for the
> patch), what data it returns, where it is registered, and tests that cover it: <needs, one per
> must-have plus the UI building blocks the mockup relies on>. Also report: permissions available
> to the UI, Simple vs Power mode differences, anything that writes project data (it must go
> through the Send/Receive write gate), and how open editors learn about changed files.
>
> End with a table: Capability the PRD needs | Status | Where | Gap to close.
