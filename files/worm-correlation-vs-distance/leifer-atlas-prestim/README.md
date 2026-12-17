# Q-084d: pre-stimulus segments of the 113 wild-type Leifer atlas recordings — stopped by criterion

Q-084c could not separate data from method with the two Leifer-lab spontaneous recordings, because two recordings cannot be resampled. This task would have run the same pipeline on the activity recorded before the first optogenetic stimulation in each of the 113 wild-type recordings of the signal propagation atlas (Randi et al., *Nature* 2023), resampling animals. Protocol: `PROTOCOL.md` (commit `ba75c13`, before the full segment count; one recording had been opened to check the files can be read, as the protocol discloses).

**Outcome (9 December 2026): stopped by kill criterion (a).** The protocol required at least 120 s before the first stimulation in at least 20 recordings. In the archive, stimulation starts 19–107 s after the recording starts (median 21.5 s); no recording reaches 120 s, 5 reach 60 s. No label was counted and no correlation computed. None of the 113 wild-type atlas recordings provides 120 s before stimulation, so this archive supplies no additional qualifying animals; the data-versus-method question of Q-084c stays open.

| File | What |
|---|---|
| `PROTOCOL.md` | Segment rule, minimum length and number, pipeline, verdict rules, kill criteria; the dated stop note |
| `segments.py` | Reads only the stimulation times (`fconn.pickle`) of each recording with the authors' libraries (installed as in `../q-075-worm-spontaneous-vs-distance/authors_code/README.md`) |
| `results/segments.csv` | Per recording: Dt, first stimulation volume, seconds before it, number of stimulations, whether it qualifies |

Run: `MPLBACKEND=Agg python segments.py <exported_data_full> ../q-075-worm-spontaneous-vs-distance/authors_code/wild_type_recordings.txt results/segments.csv` (the archive: OSF doi:10.17605/OSF.IO/E2SYT, `exported_data_full.tar.gz`, 1,143,920,663 bytes, SHA-256 `f59e8f1f74cc468559a230a3b44832ebe394680be0b73ee871633510a4df9165`; not redistributed).

The path to the list of recordings is that of our working repository. From the published files, with this folder inside [`worm-correlation-vs-distance/`](https://secondsubstrate.org/files/worm-correlation-vs-distance/README.md) and [`worm-spontaneous-activity-distance/`](https://secondsubstrate.org/files/worm-spontaneous-activity-distance/README.md) downloaded beside it, the second argument is `../../worm-spontaneous-activity-distance/authors_code/wild_type_recordings.txt`.

## Note (16 December 2026)

Added a sentence under "Run" with the path to the list of recordings for a reader who downloads the published folders. No code, data or result changed.
