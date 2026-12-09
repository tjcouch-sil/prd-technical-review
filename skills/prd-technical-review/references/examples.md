# Examples

From a first review of a version-history PRD ("Review and restore version history"), with personal
details removed. Use them for granularity and tone, not as content.

## Items from the RST message

**Technical concern.** Quotes the PRD with its location, states the technical fact and its
consequence, and lays the mismatch with the mockup out without judging it:

> "Anyone but an observer names the current version, once" (a must-have). Paratext can only save
> a new version that carries the name; renaming a version that already exists isn't feasible
> without costly workarounds. The P10 mockup shows "Name this version" on the latest version's
> row. Clicking it would add a new named version above that row rather than name the one you
> clicked.

**Technical concern:**

> "Automatic names ("Before doing Replace: …") show plain, recognised by their fixed wording"
> (Shaped solution). Paratext saves automatic names in the interface language of whoever made the
> version, and doesn't mark them as automatic. So we can't tell automatic names from typed ones
> with certainty, and can't reliably style them differently. Matching against English and the
> viewer's language would catch most of them, as a best guess.

**Unclear thing.** Two parts of the PRD disagree (the mockup and the must-haves):

> Is "New filter" and saving and loading filters with the more detailed filtering options (change
> type, find text, etc.) in scope? It seemed like it wasn't in the must-haves but was in the menu
> in the P10 mockup. Not a huge feature, but just checking.

## Implementer notes

| # | Rabbit hole | Why it's risky | Approach |
| --- | --- | --- | --- |
| 1 | Open editors during a restore | Active editors overwrite external changes, such as the book files a restore just replaced. | Lock editors and drop their claim on the chapter, as automatic Send/Receive does (`auto-sync-edit-block-driver.ts`; the ownership window in `use-editor-pdp-sync.hook.ts`). Save pending typing first, then reload editors with `SendFullProjectUpdateEvent`, as Manage books does. |
| 2 | Restore permissions | Nothing in commit or sync checks book permissions on a restored book (`hg revert` bypasses `ScrText.PutText`), and any extension can call a PAPI command. | Check the role and whole-book permission inside the restore command itself. |
| 3 | Added and deleted books per version | Checking each version separately costs one Mercurial call per row. | One `hg log` with `{file_adds}`/`{file_dels}` covers the whole history. |
| 4 | Chapter and verse details | `RevisionChangeInfo.GetChangesForBook` reads the whole book twice per changed book per version. | Fetch them only for the version being viewed, as `getBookChangeDetails` does. |
| 5 | Reusing `getRevisions` | It serves Compare Versions, so it skips unnamed versions that changed only notes or settings, and it returns an empty list on any error. | Add a version-history query, or options on the existing one, that lists every version and reports errors. |

## Left out, and why

**Not in the RST message:**

1. The PRD's open question "How should a restore look to teammates when it arrives by sync?"
   It's technical, so it was answered in the notes: an ordinary version that merges like any
   other change.
2. Whether a translator assigned only some chapters can restore a book. Implied: restore is
   whole-book only and restoring part of a book is out of scope, so whole-book permission is
   required.
3. Whether the deleted-book link appears in Simple mode. It concerns a screen the bet doesn't
   otherwise change, so it's handled during implementation.
4. Pausing editors during a restore, the Send/Receive write gate, loading speed on long histories,
   the missing date picker. All are surmountable; the first became an implementer note.
5. Naming the back translation along with the project, as Paratext 9 does. A half-day port with
   no design impact.

**Not in the implementer notes:**

1. Paratext 9 builds its restore list with `GetKnownBooks` (every book then or now). The PRD's
   change list already contrasts that list with the new one, and the added-book case went to the
   RST.
2. ParatextData's `Commit` discards an observer's uncommitted changes. Observers can't edit, and
   naming is hidden for them.
3. The Send/Receive write gate. CLAUDE.md already requires it for every new write, even though its
   coverage test doesn't see writes made through Mercurial.
4. Restoring the whole project, localized version names with `<vern>` markup, and the backend
   living in the private Studio patch. Moot once the RST cut the nice-to-have, or easy to discover.
