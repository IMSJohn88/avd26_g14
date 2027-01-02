# Stage G · Final assembly and package review

**Group review copy · submission blocked.** The branch is `terraguard_dev_report`. The PDF has 17 A4 pages. The accepted Desktop export, imported PBIX, group roster and official programme title remain outstanding. The historical cover has three placeholder rows. The number of group members needs confirmation. No submission or Git state change took place.

## Report and approved edits

[AVD_Group14_Report.docx](../../AVD_Group14/AVD_Group14_Report.docx) is the editable master. [AVD_Group14_Report.pdf](../../AVD_Group14/AVD_Group14_Report.pdf) was exported directly from it in a single LibreOffice Writer 7.4.7.2 conversion. Microsoft Word was unavailable on this Linux host. The approved Word styles specify Calibri, with the local Carlito substitute used for rendering. There was no PDF stitching. Recheck pagination if the final export is made from Microsoft Word.

| Pages | Contents |
| --- | --- |
| 1–2 | Cover and linked contents with chapter and section page fields |
| 3–4 | Organisation and business problem, then data sources |
| 5–7 | Exploratory analysis and the five questions |
| 8–13 | Explanatory analysis, including the two alternative chart pairs |
| 14–15 | Landscape dashboard with the original provisional figure, then portrait recommendations |
| 16–17 | Conclusions and critical review, then references and source attribution |

The cover follows Group 14’s approved identity, course handout and 2026–2027 dates. No authoritative roster or official programme title was located. Replace the marked entries with verified details for every member. The earlier report in Work also uses placeholders.

The consolidated document adds the cover, contents, running page fields and references. Tables 1.1 and 2.1 received identifying captions. The Chapter 2 source note and Figure 5.1 credit refer to the full citation. The dataset entry follows [Zenodo v3](https://doi.org/10.5281/zenodo.24064308), including its published title, creators, ICNF / SGIF origin and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The release title and description use different letter orders for the acronym. The note on page 17 explains the short form used in the approved figures.

In [_06_Conclusion.docx](../../AVD_Group14/AVD_Group14_Work/_06_Conclusion.docx) the only wording change is the approved first sentence on dashboard review in §6.3. [_06_Conclusion.pdf](../../AVD_Group14/AVD_Group14_Work/_06_Conclusion.pdf) was regenerated from that document. Chapters 1–5, including both existing Chapter 5 files, retain their starting contents. Figure 5.1 still carries the original provisional reconstruction and warning. No replacement was generated.

These four report files, [AVD_Group14.zip](../../AVD_Group14.zip) and this summary are the Stage G deliverables. The implementation used the approved text, source tables and embedded artwork. No new analysis, chart designs, appendices or supporting reports were added.

## Handout and delivery check

| Requirement | Evidence and result |
| --- | --- |
| §§7–8, GC 6 | Six approved titles in sequence. Organisation and decision, source dimensions and gaps, exploratory evidence, five questions with finished answers, one decision page, limitations and group learning. The 17 embedded images and four tables match their chapter sources. |
| Executive page and GC 7 | Five integrated comparisons and before, during and after recommendations. The final Desktop figure and runtime acceptance are pending. |
| Presentation clarification | The group transcription and course handout informed the order. The original professor email was unavailable. The handout distinguishes individual presentation assessment from the written delivery. |
| Page review | All 17 pages and the corrected standalone Chapter 6 were rendered and visually inspected. PDF text and table comparisons passed, allowing for the authorised citation adjustments. The 29 contents links resolve and their cached Word page fields agree, footers continue through 17 and only page 14 is landscape. It returns to portrait on page 15. No unintended blank pages, split figures or detached captions were found. |
| §9 delivery | Report PDF, preparation script, exploratory notebook, approved Parquet and Chapter 4 source are present. PBIX, cover details and Figure 5.1 remain open. Check Moodle’s identification, naming and upload instructions before 23:59 on 3 January 2027, Lisbon time. |

## Archive and reproducibility

`AVD_Group14.zip` contains exactly the following five files at the archive root and in the two relative subfolders:

- `AVD_Group14_Report.pdf`
- `AVD_Group14_Data/AVD_Group14_Data_Fires.parquet`
- `AVD_Group14_Artefacts/AVD_Group14_Data.py`
- `AVD_Group14_Artefacts/AVD_Group14_Notebook.ipynb`
- `AVD_Group14_Artefacts/_31_explanatory.py`

The explicit inclusion list excludes Work, PBIP, editable reports, earlier drafts, raw CSVs and metadata, reference materials, caches, Git files, development settings and internal documentation. The approved plotting script retains its name and location because it reproduces the eleven Chapter 4 charts. The editable master stays outside the ZIP.

Archive SHA-256 for this review copy: `3af904bf5d5bdbd122da0b6b3895ba0c65dba0aabe1049bbdd410a1e7b7016e2`.

ZIP CRC checks and extracted file hashes passed. In a separate temporary extraction outside the repository, the report opened, the Parquet loaded and a fresh Python kernel executed all 28 notebook code cells without errors. The plotting script generated eleven readable PNGs, byte-identical across two separate checks. Test environment: Python 3.13.15, DuckDB 2.0.1, pandas 2.3.3, NumPy 2.6.0 and Matplotlib 3.10.0. With these libraries and Jupyter installed, start the notebook in the artefact folder. From that folder run `python _31_explanatory.py OUTPUT_DIRECTORY` to regenerate the chapter figures.

The Parquet has 110,444 rows and 107 columns. Its release SHA-256 matches Stage A: `d59bfb029ccaac7fd064fa8f65df67198592526a4db6b592291862fa2bce43b8`. The preparation script references the Zenodo v3 DOI, original files and published MD5 values. Both cached source checksums passed. The preparation script compiles. The approved dataset stayed in place and the checks required no data rebuild. The submitted Python files and notebook use project-relative paths. SHA-256 comparisons with the initial workspace confirmed that the approved inputs, notebooks and editable Power BI files were preserved.

## Power BI and actions before submission

Static validation used the current project on the report branch. The PBIP resolves to its report and model, and the Import query reads the configurable Parquet parameter. Page definitions, visual JSON schemas, field bindings, IDs, interactions and bounds were checked across 134 containers. The active, landing and sole visible page is TerraGuard 2030. The five hidden support pages remain editable. These checks do not execute Power BI Desktop, DAX or the refresh.

1. Supply the official programme name, confirmed group size and each member’s full name and number. Update the Word cover and check the assignment details against Moodle.
2. On Windows, copy the approved Parquet to `C:\TerraGuard\AVD_Group14_Data_Fires.parquet`. Open `AVD_Group14/AVD_Group14_Work/PowerBI/TerraGuard2030/TerraGuard2030.pbip` in Power BI Desktop. Set `pFiresPath` to that neutral path, apply and refresh. Review data source settings and remove any personal paths before saving. Run the existing acceptance query and compare with Chapter 4.
3. At Fit to page, verify the three dark targets, 90.82%, all six slope endpoints, the log-scale cause label, the four overlapping criteria and the 48/72-hour steps. Confirm the three headline shares, the shared period, the 1920 × 1080 layout, the landing page and the five hidden pages. Use File → Save As → Power BI Desktop file at `AVD_Group14/AVD_Group14_Artefacts/AVD_Group14_Dashboard.pbix`. Close and reopen the saved file with the source unavailable. Confirm the imported values and all visuals appear without a refresh.
4. Save the accepted single-page executive Desktop export to `AVD_Group14/AVD_Group14_Work/Figures/_05_Dashboard_Desktop.pdf`. Check the endpoint labels and scope note to distinguish it from the preview. Insert the approved image proportionally into the existing landscape slot in both Chapter 5 and the report, remove provisional wording and retain the recommendations. Regenerate both PDFs from the editable documents, refresh the contents, check page references and inspect every page.
5. Rebuild the ZIP from the five approved paths above with the refreshed report and the verified PBIX as a sixth entry in `AVD_Group14_Artefacts`. Confirm there are no placeholders or review captions, compare file hashes after extraction and check that the imported dashboard opens on its own. Obtain group approval before delivery.
