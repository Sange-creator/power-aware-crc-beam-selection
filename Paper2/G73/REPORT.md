# G73 · Boston FLASH compatibility audit

**Decision — exclude from direct validation of the frozen 64-beam search and G68.** Boston is a separate real location. It cannot supply the complete reference sweep required to determine whether a served beam is within 1 recorded dB of the best of 64. No model was evaluated. The new-location validation question remains open.

## What was downloaded

Following [protocol](PROTOCOL.md) commit ea6aacb, fetched selected ZIP members by byte range from Northeastern's [processed release](https://repository.library.northeastern.edu/files/neu%3Ak930bx06g) and [raw release](https://repository.library.northeastern.edu/files/neu%3Ak930bx12m). All 210 RF and 210 GPS arrays, the one synchronization spreadsheet, and 179 available raw RF CSVs passed ZIP CRC checks. The raw ZIP includes 31 RF error placeholders. No camera or point-cloud files were needed. Data stay in ignored data/flash_boston. The dir.sparse files are partial ZIP caches with large logical sizes. Do not copy them as full archives.

## Measurements

- The [lab description](https://genesys-lab.org/multimodal-fusion-nextg-v2x-communications) lists 34 sectors numbered 1–31 and 61–63. The [authors' preprocessing](https://github.com/Batool-Salehi/FL-based-Sector-Selection/blob/main/preprocessing/preprocessing_us.py) starts with 64 zeros and assigns RSSI by sector ID. Repeated IDs overwrite earlier entries. In the raw logs zeros are also explicit values. A zero in a processed file cannot reliably identify a measured weak beam.
- All 31,923 rows have 64 RF slots and two position coordinates. The median row has 20 nonzero slots, the maximum 36 and 411 rows have none. 11,171 rows include nonzero values outside the published ID list. 738 have nonzero values at all 34 nominal positions, but every one also contains extra IDs. The exact sector mapping needs clarification.
- The 179 available raw logs contain 4,511 sweep records. None lists all 64 IDs. 4,161 contain repeated sector IDs, 2,606 include zero RSSI and 117 include all nominal IDs. These raw counts and the processed rows have different denominators. No validated RSSI-to-dB conversion was established.
- Within episodes, 29,393 of 31,713 adjacent RF vectors are identical (92.7%). The [synchronizer](https://github.com/Batool-Salehi/FL-based-Sector-Selection/blob/main/preprocessing/synchornization.py) attaches one RF record to multiple sensor frames. Counting every frame as an independent sweep would overstate evidence. The RF logs span four UTC dates, which need not be four independent collection days.
- The [position code](https://github.com/Batool-Salehi/FL-based-Sector-Selection/blob/main/preprocessing/csv_gps.py) documents a Boston origin and base station. Processed local coordinates include excursions of several kilometres. Confirm time alignment, units, valid route bounds and independent runs before any adaptation.

## Reproduction

From the project root, run `python3 Paper2/G73/fetch.py`, then `python3 Paper2/G73/fetch.py --raw`, then `python3 Paper2/G73/check.py` using requests and NumPy. Compare with [check.txt](check.txt). Requests use fixed archive lengths and stop if the range response changes. The audit reads stored arrays without unpickling and checks structural counts only.

A future study could test an explicitly adapted sector-search method after the authors clarify sector order, repeated IDs, zero semantics, RSSI calibration and missing logs. Keep this separate from the unchanged-model claim. Do not interpolate missing beams or count the 210 episodes as 210 independent drives without provenance.
