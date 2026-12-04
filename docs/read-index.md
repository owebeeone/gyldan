# Read index

GyldanDB speeds up repeated reads of committed data by caching results in
memory. The read index runs automatically in the published Python package
and requires no configuration. Indexed reads return the same results as reads
from storage.

## Multiple processes and memory

Multiple processes can open the same database. Each open session has its own
read index, which starts empty and fills as the session reads. For workloads
that access the database repeatedly, prefer reusing an open session in a
long-lived process so later requests can reuse cached results. A short-lived
session can still benefit from repeated reads or schema lookups during that
session.

The index can use a significant amount of memory. It limits the number of
entries it keeps, and memory use depends on their size. Budget for a separate
cache for each open session.

## Testing and troubleshooting

Leave the read index enabled in production. The
[Python reference](python-reference.md#catalog-and-sessions) lists the counters
and the per-session switch for testing and troubleshooting.
