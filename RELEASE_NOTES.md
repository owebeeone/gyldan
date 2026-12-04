# GyldanDB alpha release notes

**Unversioned draft for `main`. Windows and Raspberry Pi Release qualification passed.**

## Handles with several parents

A handle can combine live overlay links and copy-on-write links in a single
ordered list. Its first parent owns the creation record and lists the child.
A copy-on-write link captures the parent’s complete view at creation. An
overlay can observe later parent publications.

```python
from gyldan_core import HandleEnum

joined = live.create_handle(links=[(live, HandleEnum.OVERLAY), (baseline, HandleEnum.COW)])
```

A `Version` now identifies an exact captured graph. Save it with
`version.to_text()` and reopen it with `handle.at(Version.from_text(token))`.
If the same ancestor appears in different captured views, `branches()`
lists the paths and `ancestor(path=[...])` selects one. An ambiguous UUID
raises `ambiguous_branch`. An absent UUID or path raises `unknown_branch`.

For each property or key, a write supersedes earlier writes it observed.
When surviving writes are unordered, precedence follows the child’s
depth-first link order. The rule also covers deletions and applies to direct
reads, keyed enumeration, queries and effective history. A merge into one
of several direct parents requires an explicit destination, for example
`joined.merge(parent=live)`.

## Schema changes and repairs

`require_repair` becomes the default for migration proposals. A complete
assessment identifies blocking records in the affected live receivers,
including those reached through secondary links. Commit the repairs and
run a fresh assessment before publishing. `retain_existing` remains
available as an explicit, deprecated option.

An ordinary schema edit or the creation of an overlay can now refuse with
`migration_conflict` when a live receiver would bind an inherited property
incompatibly. To inspect existing conflicts in a recovered catalog, run
`gyldan-shared --catalog PATH --database NAME audit-structure`. The report
identifies the checked captures and any missing receiver evidence.

A child with multiple direct parents refuses a cyclic effective concept schema
with `concept_cycle` before the owner records it, including when every link
is copy-on-write.

## Upgrading an existing catalog

The target uses journal framing 1 and logical records 4. Opening a catalog
with records 1, 2 or 3 reports `journal_upgrade_required`. Close the source
catalog and run the target build’s upgrade tool with a new destination.

```sh
gyldan-journal-upgrade ./old-catalog ./upgraded-catalog --rebuild-segments
```

Conversion preserves single-parent modes, recorded versions and both captures
of every old merge. A converted merge supplies no source ordering evidence,
so a root write that the old reader masked stays masked in an earlier fixed
view. A merge published after conversion supplies both observations. Stored
migration captures become graph tokens, and the original topology, scan and
assessment digests remain available. Normal recovery builds the destination’s
segments from the converted journals.
