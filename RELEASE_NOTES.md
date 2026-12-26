# GyldanDB release notes

**0.1.0rc1. Release candidate for the first minor release.**

Changes since Alpha 15 are listed below. The candidate can still change
before 0.1.0. The compatibility policy starts with 0.1.0.

## Upgrade existing catalogs

This release writes logical records 5 in journal framing 1. Opening a catalog
with records 1 through 4 reports `journal_upgrade_required`. This includes
catalogs written by Alpha 15. Close the source catalog and convert it
to a new destination with this release's tool.

```sh
gyldan-journal-upgrade ./old-catalog ./upgraded-catalog --rebuild-segments
```

Conversion keeps committed history, versions, handles, merges and map
positions. Earlier releases cannot open the converted journals, so keep the
source until you have checked the destination.

## Child creation and merges need Main's writer

Creating a child or merging changes now records the operation in Main's
journal, including between two other children. While a transaction is open on
Main, in this session or another, both raise `WriterBusy` and `unit` is Main's
handle ID. Alpha 15 allowed these operations. Finish the transaction on Main
first, then retry. Transactions on existing children remain independent.

If Main's journal is removed or replaced while a catalog is open, reads
through its children now raise `DatabaseRefused` with `journal_missing` or
`files_replaced`. Starting a write also retires the session.

## Find and open handles

`handle.child_by_id(uuid)` opens one direct child without opening its
siblings. `database.handle_relationships()` lists every handle ID with its
parent IDs, so an application can show the tree before opening any of it.

## Delete handles

`database.delete_handle(uuid)` permanently deletes a child handle and frees its
disk space. The handle disappears at once, and its files go when the last
reader or writer closes it. Values already merged into other handles stay.
Main and handles with children are refused. `handle_state`,
`pending_deletions` and `unused_handles` report progress and candidates. The
command line has `handles`, `handles-unused`, `handle-status` and
`handle-delete`. See
[Delete a handle](docs/handles-and-overlays.md#delete-a-handle).

In C++ these calls replace the experimental `retire_handle`,
`retirement_markers` and `Options::enable_handle_retirement`.

## Live queries on macOS

Native writers on macOS signal each published commit, so a live query in the
same or another local process can wake promptly. The periodic check still
covers missed signals. Pass `notify=False` to `Catalog.open_changes` to use
the timer alone.

## Performance

- Journal replay streams its input, and private rebuilds reuse their writer
  and verified segment bindings.
- Repeated transactions on a direct overlay reuse its writer.
- Transactions reuse property definitions and validation rules.
- COWAR sizes archive pages for the input tree.
