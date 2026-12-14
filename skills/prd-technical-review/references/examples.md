# Examples

From the review of a version-history PRD ("Review and restore version history"), with personal
details removed. Use them for granularity and tone, not as content.

## Items from the APM message

**Technical concern: a missing platform capability.** States what the element is in PRD terms,
exactly which part the platform lacks, the cost, and the alternative:

> "Simple opens Version history as a blocking dialog inside the app" (Shaped solution; also What
> changes). That makes the whole Version history window blocking: its list, filters and buttons,
> with the Name and Restore dialogs on top. Paratext 10 can make its own simple dialogs blocking
> (alerts, confirmations, pickers), but not a window an extension defines. Building that is
> roughly 3–6 days of new platform work, with some risk around focus. Opening it as a floating
> window, as Manage books and Sync do in Simple today, costs nothing extra.
> **Anchor:** Shaped solution: "Simple opens Version history as a blocking dialog inside the app".

**Possible cut pointing at that concern.** Brief, because the concern explains it:

> **A blocking Version history in Simple** (simplification of the target design). Opening it as a
> floating window instead saves about 3–6 days of platform work. See the technical concern
> "A blocking Version history".
> **Anchor:** Shaped solution: "Simple opens Version history as a blocking dialog inside the app".

**Technical concern: a must-have that's infeasible as worded.** Quotes the PRD with its location,
states the technical fact and its consequence, and lays the mismatch with the mockup out without
judging it:

> "Anyone but an observer names the current version, once" (a must-have). Paratext can only save
> a new version that carries the name; renaming a version that already exists isn't feasible
> without costly workarounds. The P10 mockup shows "Name this version" on the latest version's
> row. Clicking it would add a new named version above that row rather than name the one you
> clicked.
> **Anchor:** must-have: "Anyone but an observer names the current version, once". The button:
> the P10 mockup, Version history window, "Name this version" on the latest version's row.

**Technical concern: design guidance that can't be done reliably:**

> "Automatic names ("Before doing Replace: …") show plain, recognised by their fixed wording"
> (Shaped solution). Paratext saves automatic names in the interface language of whoever made the
> version, and doesn't mark them as automatic. So we can't tell automatic names from typed ones
> with certainty, and can't reliably style them differently. Matching against English and the
> viewer's language would catch most of them, as a best guess.
> **Anchor:** Shaped solution: "Automatic names … show plain, recognised by their fixed wording".

**Technical concern: a design that would lose data.** Paratext 10 lacks something Paratext 9 does,
and a must-have depends on it:

> "Warning before a change history can't undo: Struck. Paratext 9 already saves a version before
> every risky change … deleting, importing, copying or restoring books…" (8 Dec decision log).
> That's true of Paratext 9, but Paratext 10's Manage books doesn't yet save a version before
> deleting, copying or importing books. So "Restore deleted book" (a must-have) can bring a book
> back only as of its last saved version, and later edits are lost. Either the warning stays, or
> saving a version before those operations joins this bet (about a day).
> **Anchor:** Human decision log, 8 Dec: "Warning before a change history can't undo: Struck."

**Unclear thing.** The P10 mockup and the must-haves say different things:

> Is "New filter" and saving and loading filters with the more detailed filtering options (change
> type, find text, etc.) in scope? It seemed like it wasn't in the must-haves but was in the menu
> in the P10 mockup. Not a huge feature, but just checking.
> **Anchor:** the P10 mockup, Version history window, its menu › "New filter".

## Implementer notes

| # | Rabbit hole | Why it's risky | Approach | Anchor |
| --- | --- | --- | --- | --- |
| 1 | Open editors during a restore | Active editors overwrite external changes, such as the book files a restore just replaced. | Lock editors and drop their claim on the chapter, as automatic Send/Receive does (`auto-sync-edit-block-driver.ts`; the ownership window in `use-editor-pdp-sync.hook.ts`). Save pending typing first, then reload editors with `SendFullProjectUpdateEvent`, as Manage books does. | What changes: "The restore dialog lists only the books that changed, already ticked" |
| 2 | Restore permissions | Nothing in commit or sync checks book permissions on a restored book (`hg revert` bypasses `ScrText.PutText`), and any extension can call a PAPI command. | Check the role and whole-book permission inside the restore command itself. | What changes: "A translator can restore the books assigned to them" |
| 3 | Added and deleted books per version | Checking each version separately costs one Mercurial call per row. | One `hg log` with `{file_adds}`/`{file_dels}` covers the whole history. | Shaped solution: "A version that deleted a book also has a “Restore deleted book” button on its row" |
| 4 | Chapter and verse details | `RevisionChangeInfo.GetChangesForBook` reads the whole book twice per changed book per version. | Fetch them only for the version being viewed, as `getBookChangeDetails` does. | Shaped solution: "Verses filter lists only books, chapters and verses." |
| 5 | Reusing `getRevisions` | It serves Compare Versions, so it skips unnamed versions that changed only notes or settings, and it returns an empty list on any error. | Add a version-history query, or options on the existing one, that lists every version and reports errors. | Shaped solution: "“All books” also shows versions that changed only notes or settings" |

## How the general principles applied here

- **Data that changed since:** restoring a book to a version from before that book existed
  deletes it (Paratext 9's own test pins this). The PRD's restore list ("only books changed
  since, ticked") would include and tick such books, so the review raised it with the APM.
- **The cheapest existing route:** flagging every version that deleted a book looked like one
  Mercurial call per row. Mercurial's `{file_adds}`/`{file_dels}` log template answers it for the
  whole history in one call.

## Left out, and why

**Not in the APM message:**

1. The PRD's open question "How should a restore look to teammates when it arrives by sync?"
   Easy to answer and not about the design: an ordinary version that merges like any other
   change. Answered in the notes.
2. Whether a translator assigned only some chapters can restore a book. Implied: restore is
   whole-book only and restoring part of a book is out of scope, so whole-book permission is
   required.
3. Whether the deleted-book link appears in Simple mode. It concerns a screen the bet doesn't
   otherwise change, so it's handled during implementation.
4. Pausing editors during a restore, the Send/Receive write gate, loading speed on long histories,
   the missing date picker. All are surmountable; the first became an implementer note.
5. Naming the back translation along with the project, as Paratext 9 does. A half-day port with
   no design impact.
6. Whether the "What changes" items are must-haves. Answered by how a PRD is read: the must-haves
   are the acceptance test, and "What changes" is the target design.

**Not in the implementer notes:**

1. Paratext 9 builds its restore list with `GetKnownBooks` (every book then or now). The PRD's
   change list already contrasts that list with the new one, and the added-book case went to the
   APM.
2. ParatextData's `Commit` discards an observer's uncommitted changes. Observers can't edit, and
   naming is hidden for them.
3. The Send/Receive write gate. CLAUDE.md already requires it for every new write, even though its
   coverage test doesn't see writes made through Mercurial.
4. Restoring the whole project, localized version names with `<vern>` markup, and the backend
   living in the private Studio patch. Moot once the APM cut the nice-to-have, or easy to discover.
