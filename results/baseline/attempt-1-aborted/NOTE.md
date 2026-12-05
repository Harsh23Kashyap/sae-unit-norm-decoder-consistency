# Attempt 1, aborted

Started 2026-12-01 22:26 with torch's default 10 intra-op threads while other heavy jobs shared the CPU. It ran at about 90 ms per step (TopK) and 72 ms per step (Standard), which projects to 45 and 36 minutes for 30,000 steps. Both arms were stopped at about step 1,000. A 200-step check with one thread gave 26 ms (TopK) and 9 ms (Standard) per step, so attempt 2 sets one thread. No setting other than the thread count changed. No receipt was written: the stop signal also ended the receipt wrapper. The progress files here are kept as the failed attempt.
