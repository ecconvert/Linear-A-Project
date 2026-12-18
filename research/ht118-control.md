# HT 118: one face, two interleaved accounting series

[Inspect the tablet and its transcription in INSCRIBE](https://www.inscribercproject.com/Clay_tablet_HT_118.php), inventory 83734, GORILA I pp. 200–201. The [PA-I-TO tablet study](https://www.paitoproject.it/tavolette/) separates two series. This is a public, edition-based calibration case, not an independently collated reading or an unseen test.

| Series | Entry amounts | Calculated sum | Written value on line 5 |
| --- | --- | ---: | --- |
| Main | 15 + 6 + 4 + 10 | 35 | 30, after AB81–AB02 |
| AB67-tagged | 10 + 4 + 1 | 15 | Visible 15, with a following break |

Flattening the two streams yields 50, which matches neither written value. Separating the streams explains why 50 is the wrong comparison, but **does not explain away the main series' difference of five**. Preserve the written 30 and the break following the other value. PA-I-TO interprets the two series as pigs present/delivered and pigs missing; the fixture does not turn that interpretation into a universal gloss for AB67. In particular, this single sign in a parallel series is not the delimiter-bearing two-sign sequence in the HT 88 experiment.

Run `node research/check-ht118.mjs` to replay the arithmetic from [the annotated numeric fixture](ht118-calibration.json). The script tests grouping and preservation of edition flags, not sign recognition or restoration. The earlier section-rule screen and denominator are unchanged. No photographs, scans or 3D geometry are stored here.
