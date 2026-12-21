# jobq

A small durable job queue. One process appends jobs to a log file; workers lease, finish or fail them.

- An acknowledged job survives a restart.
- A job is leased to one worker at a time. An expired lease returns the job to the queue.
- A failed job is retried up to `max_attempts`, then moved to the dead list.
