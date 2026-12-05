# Amendment 1: re-seal before any run

Date: 2026-12-01. Nothing had run under the first seal.

- First seal: written at 22:39:02 (+0530), kept unchanged as results/freeze-superseded-1.json.
- Problem: the Unrun section of PROTOCOL.md gave the extension command with absolute paths that contain the local login name, which the privacy scan flags in a public file.
- Change: that command now uses package-relative paths, and the Status section notes this amendment. No setting, threshold, cohort, arm, code file, test or lockfile changed; the other seven sealed files have the same sha256 as in the first seal.
- New seal: results/freeze.json.
