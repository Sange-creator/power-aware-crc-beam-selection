# Before submission

**Only the owner can do**
- [x] Authors, in order: Saange Tamang (main author), Sulav Kandel (given by the owner, 2026-12-25)
- [ ] Confirm the affiliation: the owner gave "Paschimanchal Campus"; institute, university, city, and its use for both authors were added by the assistant. Check the official spelling and add the department
- [ ] E-mail of the corresponding author (assumed: Saange Tamang), funding, final title
- [ ] Sulav Kandel has read the paper and agrees to be an author and to the submission
- [ ] Read the paper in full; the authors answer for every sentence
- [ ] AI-use disclosure and code decision (`STATEMENTS.md`)
- [x] Journal: IEEE OJ-COMS (chosen by the owner, 2026-12-25). Rules read that day on comsoc.org: PDF in the IEEE Open Journals template; ORCID for all authors; graphical abstract at submission (`graphical_abstract.png`); AI use named in the acknowledgments; fee US$2,160 for 2026 and US$2,245 for articles submitted in 2027; from 1 February 2027 at most 14 pages
- [x] Text moved into the official OJ-COMS template (`IEEEoj.cls`, version 202401, from template-selector.ieee.org, 2026-12-25). Abstract 240 words (limit 150 to 250), 7 pages
- [ ] ORCID of all authors and the publication fee. Biographies: the template says authors may include them
- Reason for the journal: The evidence is six used sites and one fresh site with 12 drives. That fits a journal that takes careful measurement studies (for example IEEE Open Journal of the Communications Society or IEEE Access) better than TWC or TCCN, where a referee is likely to ask for more fresh sites
- [ ] Overlap: `paper/label` and `paper/wcl` use the same data. Do not submit them in parallel without telling both editors

**Done**
- [x] All quoted results recomputed by script from result files
- [x] Main method rebuilt from the text alone; same results on the same splits (`Paper2/G25`)
- [x] Theorem proved and simulated; the bound of Barber et al. checked against the text
- [x] New references checked in Crossref or OpenAlex
- [x] Results with and without the lag repair shown
- [x] Failures in abstract and limits

**Known weak points a referee will raise**
1. One fresh site only, with 12 similar drives, and tested with leave-one-out calibration, not with the split calibration of the main tables
2. The repair of Site 2 favors our method; the saving there is 11%
3. The networks of SCAN-BEST and Deng et al. were not run
4. Site 4 has four test drives
5. No new method or theory is claimed
6. Against the fixed search the modeled rate gain is about 3% at most on average, and Lookup needs 3.3 feedback rounds against 2.0, so its time advantage is gone if a round costs more than about 2.4 readings (`Paper2/G27`)
