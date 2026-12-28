# Beirut daily weather, August 1921 to December 1961

DOI: [10.5281/zenodo.25721790](https://doi.org/10.5281/zenodo.25721790) (always the newest version)

Read automatically from Internet Archive scans of the monthly bulletins of the Observatory, American University of Beirut (NOAA Central Library copies). 460 months, 25 measures, 308,656 lines. Made 28 December 2026 by Omkar Palika with Claude.

No public daily copy of this full series was found before publishing (see below). That is not a claim to be the first.

`beirut-1921-1961.csv`: one line per day and measure: `date, measure, value_as_printed, status, rule`.

| status | meaning |
|---|---|
| ok | passed the checks |
| check | read clearly, but the row's printed average does not match its three readings; a printer's slip or a reading error |
| blank | nothing printed (for rain: no amount printed that day) |
| undecided | printed, but failed the checks; needs a person |
| not_found | no print detected where a number was expected |

| measure | what it is |
|---|---|
| pressure_obs1, 2, 3, _mean | air pressure, mm of mercury, leading digits often dropped |
| temp_max, temp_min | highest and lowest temperature, °C |
| dry_bulb_obs1, 2, 3, _mean | air temperature at the three observations, °C |
| wet_bulb_obs1, 2, 3 | wet bulb temperature, °C (1921-08 to 1937-12) |
| grass_min | lowest temperature at grass level, °C (1922-12 to 1928-04) |
| vapour_obs1, 2, 3, _mean | vapour pressure (unit changes in 1948, see below) |
| humidity_obs1, 2, 3, _mean | relative humidity, % |
| rain | mm |
| sunshine_hours | hours |
| wind_km | km of wind per day (1938-01 to 1961-12) |

Some measures were not printed for the whole period; the dates in brackets are the first and last months with a value. The `rule` letters are explained at the top of `work/decide3.py`.

## How right it is
A person read 100 random numbers from pictures without seeing the computer's answers: 100 of 100 agreed, none unreadable (at least 97.0% with 95% confidence). The sample had 99 `ok` numbers and 1 `check` number, and no `undecided` ones; only 3 were rain and 1 was daily wind.

Larger random answer keys, drawn after the results were frozen and read by eye by Claude, not by a person:
- all measures: 477 of 478 accepted numbers right (99.8%; at least 99.0% with 95% confidence). 2 of the 480 sampled were undecided.
- extra samples: rain 76 of 76, wind 70 of 70, wet bulb 77 of 77 accepted numbers right.
- `check` numbers alone: 116 of 120 right (96.7%). They were included in the 477 of 478. The separate label was added after scoring.
- 120 of 120 sampled empty rain days were really empty.
After scoring, one month was relabelled from November to December 1922 and its 31st day added. No other value changed.

## Things to know before using it
- Values are as printed. Pressure often drops leading digits: 56.7 means 756.7 mm, and 1.3 under 760.9 means 761.3.
- Vapour pressure is in mm of mercury up to December 1947 and in millibars from January 1948.
- Observation hours are 8:30, 14:30 and 20:30 (obs1 to obs3). The clock used changes: notes on the pages say GMT plus 2 or plus 3 hours.
- Missing months: November 1922, April 1940 to December 1941, December 1945 (tables not scanned), July 1958, February 1960.
- The archive item labelled 1922-11 is really December 1922. January and February 1946 are misprinted "1945"; the second pages of July 1948 and July 1957 are misprinted "JUNE".
- Wind was measured about 35 m up on the college clock tower, so it is higher than near the ground.
- Monthly averages of (max+min)/2 were compared with the Beirut series already in GHCN-monthly (LEXLT566783). For 293 months before 1951, 245 agree within 0.1 degree and 282 within 0.5. From 1951 they differ by about 1 to 2.5 degrees in summer; the reason is not established.
- July 1926: GHCN-monthly's unadjusted file gives 31.0 degrees. NOAA's own quality check already flags that value, and the adjusted file leaves the month missing. The bulletin prints an average maximum of 30.7 and minimum of 23.3, so about 27.0, which could fill the gap.

## Do these daily values already exist? (checked 28 December 2026)
No public daily copy of the full series was found. That is not proof that none exists.
- Copernicus: its data rescue portal's project list has no match for Lebanon or Beirut. Its global land dataset was not queried by station (needs an account) and its source inventory page refused access.
- Rescued Lebanese data from the EU project UERRA (PANGAEA 887078) covers Ksara, 1930 to 1939, not Beirut.
- American University of Beirut: its archive holds the original logs (1874 to 1983) and the printed bulletin (1912 to 1975), listed as physical boxes. No scan or dataset turned up in its public digital collections.
- Two AUB theses studied Beirut rain (Haddad 2005) and temperature extremes (Mhanna 2007, supplied with a CD-ROM). Files need an AUB login, so a private digital daily copy is possible.
- Partial overlap: NOAA's hourly archive has some Beirut airport readings for 1932 to 1939 and from 1949. That is a different site.
- The archive's own list says vapour was recorded in millibars from 1948, which matches the change found in this table.

`work/` holds the scripts, answer keys and the frozen readings. The scans (610 MB) are not included; scripts need them. The person's answers are in `work/human-answers.txt`; score them with `python work/score_check.py work/human-answers.txt`.

## Rights (checked 28 December 2026; not legal advice)
- The numbers: United States and Lebanese law both exclude facts and data from copyright (US Copyright Office FAQ; Feist v. Rural, 1991; Lebanese Law 75 of 1999, article 4). Other countries were not checked.
- The page images: no rights or licence field on any of the 461 scans, and no copyright notice found in 12 issues spread over 1921 to 1961. US copyright has ended for issues before 1931. Later issues may still be protected there for 95 years. In Lebanon, protection for works published by an institution ends 50 years after publication, which has passed for every issue here. Do not republish the page images; link to them.
- Internet Archive terms: access is "for scholarship and research purposes only", at the user's own risk, and it asks to be listed as a source.

## Credits and licence
Observations: the Observatory, American University of Beirut. Printed copies: NOAA Central Library. Scans: [Internet Archive](https://archive.org/details/pub_monthly-bulletin-meteorological-section). None of them made, checked or endorses this table.

The table, notes and scripts are under [CC BY 4.0](LICENSE). Please credit the observatory and cite:

> Palika, O. (2026). *Beirut daily weather, August 1921 to December 1961* (v1.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25721791

Found a wrong number? Open an issue with the date and measure.
