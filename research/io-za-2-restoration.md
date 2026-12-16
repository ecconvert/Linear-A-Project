# Iouktas: ruled positions are not surviving signs

Development only. No decipherment, semantic interpretation, fresh artifact collation, or blinded test.

In [Karetsou, Godart and Olivier, *Minos* 37–38, p. 446 §§5b–c and n. 27](https://revistas.usal.es/dos/index.php/0544-3733/es/article/download/16498/17135/56985#page=10), IO Za 2 has AB57–31–31–60 before the break and only the final sign of the next group survives. The 24 ruled positions are evidence for the reconstruction's length, not direct evidence of the missing identities. The [GORILA V p. 19 crosswalk](https://lineara.eu/documents/IO-Za-2/) identifies the final surviving SI as partial and places the lost ME and U–NA–KA–NA on the actual first inscribed line. The pinned JSON splits those reconstructed groups across two dataset lines. The two line labels are locators in the JSON only.

| Case | Target groups | Naive within-group sign pairs | Observed within-group sign pairs | Complete observed groups |
| --- | ---: | ---: | ---: | ---: |
| IO Za 2, damaged | 2 | 8 | 3 | 0 |
| IO Za 6, first group only | 1 | 4 | 4 | 1 |

The negative control keeps the editor's reconstruction but does not score it and never bridges RA to SI. The positive control is cited in §5b of the same publication; it tests that the gate does not reject the complete first group on a separate object at the same site. It does not assess IO Za 6's second group or independently establish a cross-site pattern.

In the pinned 53-record corpus, seven normalized first-group hits include two not fully observed in the cited readings (IO Za 2 and [PK Za 8](pk-za-8-restoration.md)), one positive control (IO Za 6), one edition-sensitive case ([TL Za 1](https://lineara.eu/documents/TL-Za-1/), Minos p. 446 vs uncertainty of final ME in the GORILA IV p. 59 crosswalk), and three not adjudicated here (AP Za 2, PK Za 15, PS Za 2). Thus at most five remain after removing the two confirmed cases; that is not a count of confirmed examples.

Run `node research/check-io-za-2.mjs PINNED_CORPUS.json` with [the pinned main dataset](https://github.com/ecconvert/Linear-A-Project/blob/c5a1c7e563b0a2c8f7ee03952683186560dd2bd2/data/linear_a_corpus.json). The synthetic tests catch promotion of a restored sign and an attempted bridge across a missing expected slot. The scoring unit here is a within-target adjacent pair, not an English word or reading of the entire inscription.
