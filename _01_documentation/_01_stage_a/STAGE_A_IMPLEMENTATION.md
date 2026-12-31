# Final restructuring · Stage A

The working branch is `terraguard_dev_report`. Git checks were read-only. No Git state changes were made. The integration branch and course directory were left intact.

## Build and verification

- [Data preparation](../../AVD_Group14/AVD_Group14_Artefacts/AVD_Group14_Data.py) uses standard Python and DuckDB 2.0.1. It builds a single analytical table from verified v3 originals. The full-release lookup precedes the UTC alert-year filter. The cause, size, area and seven-day definitions are unchanged.
- Ran the script from outside the repository against both original cached CSVs. Both release checksums passed. An empty-cache metadata download matched the approved file. Both file endpoints returned the expected initial bytes. The main CSV was reused locally.
- [Result](../../AVD_Group14/AVD_Group14_Data/AVD_Group14_Data_Fires.parquet) has **110,444 distinct keys and 107 columns**. Reference 2016–2020 has 69,834 events and the 2021–2025 cycle has 40,610. All ordered column names and types matched. Bidirectional EXCEPT ALL found zero differing rows. The files are also byte-identical. SHA-256 `d59bfb029ccaac7fd064fa8f65df67198592526a4db6b592291862fa2bce43b8`.
- Replayed [exploration](../../AVD_Group14/AVD_Group14_Artefacts/AVD_Group14_Notebook.ipynb) in a fresh kernel with just Artefacts and Data. Seven figures and 19 displayed tables reproduced. [Explanation](../../AVD_Group14/AVD_Group14_Work/Chapters/_04_explanatory.ipynb) replayed independently with 11 figures. Both retain all approved saved outputs. 
- The [Power BI source](../../AVD_Group14/AVD_Group14_Work/PowerBI/TerraGuard2030/TerraGuard2030.pbip) retained all 72 project files, including local user edits. Only the sample value of `pFiresPath` changed. The PBIP and PBIR resolve the adjacent Import model. Every bound source column exists in the Parquet. Windows Desktop refresh, DAX execution and rendering await local acceptance.

## Preservation and scope

Approved chapters, the working PDF, provisional page, 24 analytical PNGs, field register, editable project and Chapter 4 support are in [Work](../../AVD_Group14/AVD_Group14_Work). The executable notebook and script require no review documents. The prior assembly archive remains under `_07_stage_g/`. Earlier reviews previously retired were unavailable in the active handover.

Automatic review declined bulk deletion of legacy sources. The local, excluded `Work/Previous/` holds the earlier preparation and exploration notebooks, five superseded modules and the original identical Parquet for recovery. These files are obsolete for the current build. The optional existing Docker setup and the original environment pins remain available. Automatic review declined a broad environment rewrite. The approved analytical questions, visuals and dashboard design remain intact. No final documents, PBIX or submission package were generated. Stage B awaits approval.

## Stage A adjustment · One data folder

All inputs and the approved Parquet now share `AVD_Group14/AVD_Group14_Data/`. Both files were moved and renamed on the same filesystem. Their original published MD5 values matched before and after the move. The empty former source folder was removed.

| Local cache name | Original Zenodo v3 key |
| --- | --- |
| `AVD_Group14_Data_Fires_Raw.csv` | `FOGOS.csv` |
| `AVD_Group14_Data_Fires_Raw_Metadata.csv` | `FOGOS-metadata.csv` |

Ran the script from `/tmp` using the migrated cache. No files were downloaded. Both cache hits passed offline verification, and invalid test downloads were rejected for both original URLs. The new Parquet matched the approved file byte for byte with the SHA-256 above. The 107 fields, 110,444 distinct keys and both period counts were unchanged. The notebook and Power BI already point to the same output filename. Stage B remains pending.

## Final Stage A cleanup

- Renamed the project to [AVD_Group14](../../AVD_Group14/) and the stage records to [the documentation area](../). Verified 133 project files and both documentation files against their original hashes with only the intended path substitutions. All 344 regular files under the course references matched their original SHA-256 values.
- Updated both notebook launch paths, the Import parameter, README, repository instructions, field dictionary, stage links and ignore rules. The Python entry point and Chapter 4 helper already use paths relative to their own files. Working chapter links still resolve. Docker Compose mounts the repository at `/workspace` and the Dev Container uses that mount, so their configuration required no edits.
- Removed the inspected local scratch tree of 708 files (1,996,910,706 bytes). It contained discarded notebook runs, old presentation and model snapshots, preparation trials, audit tools, logs and superseded handovers. The story PDF matched the permanent copy. All four trial tables matched the approved file. No active dependency or required final material was found. The earlier Stage G archive remains intact.
- Reran the [standalone script](../../AVD_Group14/AVD_Group14_Artefacts/AVD_Group14_Data.py) from outside the repository after cleanup. The Parquet is byte-identical to the approved table with the SHA-256 above. Counts, years and definitions remain unchanged. The exploratory notebook resolved the exact new Parquet from the repository root. Fresh kernels reproduced its seven figures and 19 tables and all eleven explanatory figures. The saved notebook outputs were preserved.
- Verified the PBIP → PBIR → Import model path, the single page, all 107 source fields and the editable `pFiresPath` suffix `AVD_Group14/AVD_Group14_Data/AVD_Group14_Data_Fires.parquet`. Power BI Desktop refresh, DAX execution and rendering still need Windows acceptance. The branch remained `terraguard_dev_report` with no Git state-changing operations. Stage B awaits approval.
