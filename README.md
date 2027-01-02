# PDF accessibility checker benchmark

How well do open-source checkers find accessibility defects in PDF files, how often are they wrong, and how fast are they?
This benchmark runs six of them on the same files, in one container, without a network.

**Who made this:** the author of [uacheck](https://github.com/hajekt2/uacheck), one of the six. Read the results with that
in mind, check them with the steps below, and [open an issue](https://github.com/hajekt2/uacheck-bench/issues) if a tool is
used or counted wrongly.

To try uacheck on a public PDF, use the [free PDF/UA-1 validator at UA1.dev](https://ua1.dev/).
For confidential files, [run uacheck locally](https://ua1.dev/uacheck). To reproduce the comparison, use the pinned versions below.

## Results

Run on 29 December 2026.

![Documents that look fine but read wrong](results/charts/broken-for-readers.svg)

Most checkers test the rules of the standard. A document can follow almost all of them and still be read in the wrong order,
with the wrong voice, or without the headings that a reader needs. uacheck was made to notice such documents: version 0.4.0
notices 22 of 40 in the half of the newest blind set that was first used after the last change to its rules. Version 0.3.1
notices 13 of them. No checker notices the false or misleading text alternatives and replacement texts of this set, and all
miss most of the wrong heading structures.

![PDF/UA-1 rules](results/charts/conformance.svg)

For the plain rules of PDF/UA-1, veraPDF, page and Horn are the most exact on the public test corpus.

![Speed](results/charts/speed.svg)

page, pdfa11y and Horn are the fastest. On one core uacheck needs a bit more than half the time of veraPDF, and four times that
of page.

### All numbers

|  | uacheck 0.4.0 | veraPDF 1.30.4 | page 0.14.1 | Horn 0.4.0 | pdfa11y 0.0.15 | outloud 0.2.1 |
|---|--:|--:|--:|--:|--:|--:|
| **Blind set 3, half B**: broken files noticed | 22 / 40 | 3 / 40 | 3 / 40 | 0 / 40 | 4 / 40 | 3 / 40 |
| Blind set 3, half B: healthy files with an alarm | 5 / 30 | 5 / 30 | 5 / 30 | 0 / 30 | 22 / 30 | 1 / 30 |
| Blind set 3, half A: broken files noticed | 22 / 40 | 3 / 40 | 3 / 40 | 0 / 40 | 2 / 40 | 2 / 40 |
| Blind set 3, half A: healthy files with an alarm | 8 / 30 | 7 / 30 | 7 / 30 | 0 / 30 | 10 / 30 | 4 / 30 |
| Blind set 2: broken files noticed | 41 / 50 | 7 / 50 | 7 / 50 | 1 / 50 | 7 / 50 | 1 / 50 |
| Blind set 2: healthy files with a new warning | 0 / 30 | 0 / 30 | 0 / 30 | 0 / 30 | 0 / 30 | 0 / 30 |
| Blind set 1: broken files noticed | 41 / 60 | 8 / 60 | 8 / 60 | 0 / 60 | 9 / 60 | 11 / 60 |
| Blind set 1: healthy files with an alarm | 4 / 60 | 4 / 60 | 4 / 60 | 0 / 60 | 5 / 60 | 1 / 60 |
| **PDFa11yMut**: files broken for readers noticed | 34 / 39 | 4 / 39 | 4 / 39 | 7 / 39 | 11 / 39 | 7 / 39 |
| PDFa11yMut: files with a rule defect noticed | 30 / 30 | 30 / 30 | 30 / 30 | 30 / 30 | 30 / 30 | 30 / 30 |
| **veraPDF corpus**: broken files failed | 148 / 156 | 156 / 156 | 155 / 156 | 154 / 156 | 130 / 156 | 102 / 156 |
| veraPDF corpus: good files failed | 4 / 141 | 0 / 141 | 0 / 141 | 0 / 141 | 26 / 141 | 33 / 141 |
| **Reference Suite**: good files failed | 0 / 10 | 0 / 10 | 4 / 10 | 0 / 10 | 3 / 10 | 2 / 10 |
| **uacheck's own set**: broken files failed | 152 / 154 | 147 / 154 | 148 / 154 | 128 / 154 | 108 / 154 | 93 / 154 |
| uacheck's own set: good files failed | 0 / 70 | 4 / 70 | 8 / 70 | 10 / 70 | 12 / 70 | 12 / 70 |

|  | uacheck 0.4.0 | veraPDF 1.30.4 | page 0.14.1 | Horn 0.4.0 | pdfa11y 0.0.15 | outloud 0.2.1 |
|---|--:|--:|--:|--:|--:|--:|
| 100 real files, 1 core | 27.4 s | 47.6 s | 6.8 s | 11.1 s | 9.5 s | 52.5 s |
| 100 real files, 4 cores | 14.1 s | 28.5 s | 3.4 s | 9.6 s | 8.1 s | 52.3 s |
| One real file, median | 0.15 s | 2.56 s | 0.04 s | 0.06 s | 0.04 s | 0.54 s |
| One real file, slowest | 6.3 s | 12.7 s | 2.2 s | 4.8 s | 2.9 s | 20.9 s |
| Memory for one real file, median | 61 MB | 230 MB | 52 MB | 52 MB | 52 MB | 90 MB |

| Blind set 3, both halves, by kind of defect | uacheck 0.4.0 | veraPDF 1.30.4 | page 0.14.1 | Horn 0.4.0 | pdfa11y 0.0.15 | outloud 0.2.1 |
|---|--:|--:|--:|--:|--:|--:|
| Wrong language | 14 / 20 | 0 / 20 | 0 / 20 | 0 / 20 | 0 / 20 | 0 / 20 |
| Wrong heading structure | 8 / 20 | 0 / 20 | 0 / 20 | 0 / 20 | 0 / 20 | 2 / 20 |
| Blocks in the wrong order | 5 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 2 / 6 |
| Visible content missing from the tags | 6 / 6 | 6 / 6 | 6 / 6 | 0 / 6 | 5 / 6 | 0 / 6 |
| Two tags point at each other's content | 4 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 1 / 6 | 0 / 6 |
| Parts of one paragraph in the wrong order | 5 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 1 / 6 |
| Table cells in the wrong place | 2 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 6 |
| Replacement text that says something else | 0 / 5 | 0 / 5 | 0 / 5 | 0 / 5 | 0 / 5 | 0 / 5 |
| False text alternative | 0 / 5 | 0 / 5 | 0 / 5 | 0 / 5 | 0 / 5 | 0 / 5 |

| Blind set 2, both halves, by kind of defect | uacheck 0.4.0 | veraPDF 1.30.4 | page 0.14.1 | Horn 0.4.0 | pdfa11y 0.0.15 | outloud 0.2.1 |
|---|--:|--:|--:|--:|--:|--:|
| Wrong language | 6 / 6 | 0 / 6 | 0 / 6 | 1 / 6 | 0 / 6 | 0 / 6 |
| Wrong heading structure | 2 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 6 |
| Blocks in the wrong order | 6 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 6 |
| Visible content missing from the tags | 7 / 7 | 7 / 7 | 7 / 7 | 0 / 7 | 7 / 7 | 1 / 7 |
| Two tags point at each other's content | 5 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 6 |
| Parts of one paragraph in the wrong order | 6 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 6 |
| Table cells in the wrong place | 6 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 6 | 0 / 6 |
| Replacement text that says something else | 3 / 7 | 0 / 7 | 0 / 7 | 0 / 7 | 0 / 7 | 0 / 7 |

| Blind set 1, both halves, by kind of defect | uacheck 0.4.0 | veraPDF 1.30.4 | page 0.14.1 | Horn 0.4.0 | pdfa11y 0.0.15 | outloud 0.2.1 |
|---|--:|--:|--:|--:|--:|--:|
| Blocks in the wrong order | 7 / 10 | 0 / 10 | 0 / 10 | 0 / 10 | 0 / 10 | 5 / 10 |
| Visible content missing from the tags | 8 / 8 | 8 / 8 | 8 / 8 | 0 / 8 | 8 / 8 | 0 / 8 |
| Two tags point at each other's content | 4 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 0 / 8 |
| Parts of one paragraph in the wrong order | 4 / 10 | 0 / 10 | 0 / 10 | 0 / 10 | 0 / 10 | 2 / 10 |
| Same element read twice | 8 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 0 / 8 |
| Body text marked as decoration | 8 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 3 / 8 |
| False text alternative | 2 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 1 / 8 | 1 / 8 |

The program that measures memory needs 52 MB itself, so page, Horn and pdfa11y need that much or less.

Every answer for each public file is in [results](results), with the rules that spoke.

## The files

| Set | Files | What it is | Bias to know about |
|---|--:|---|---|
| Blind set 3 | 140 | Two halves, each with 40 real documents with one defect that a reader notices, half of them in the language or the headings, and 30 healthy ones | Ordered by the author of uacheck and made by an AI model without access to any checker. Its kinds of defect are the kinds uacheck wants to find. The totals of half A were known while the rules of uacheck 0.4.0 were made. **Half B was first run on the finished rules**, so it is the one in the chart. |
| Blind set 2 | 80 | Two halves, each with 25 real documents with one defect, and 15 healthy ones in an unusual form | Made in the same way. Half B was first run on uacheck 0.3.0, which noticed 18 of 25. All totals were known while uacheck 0.4.0 was made. |
| Blind set 1 | 120 | Two halves, each with 30 files with one defect, and 30 unusual but healthy files | Made in the same way. All totals were known while uacheck 0.3.0 was made. |
| [PDFa11yMut](https://github.com/gaurijain21/pdfa11ymut) | 69 | Files of the Reference Suite with one defect each | Published. The totals per kind of defect were known while uacheck was made. The files were not used. |
| [veraPDF corpus](https://github.com/veraPDF/veraPDF-corpus) | 297 | One rule of PDF/UA-1 per file, broken or kept | Made by the authors of veraPDF, and also used to develop uacheck. |
| [PDF/UA Reference Suite](https://pdfa.org/resource/pdfua-reference-suite/) | 10 | Good example documents of the PDF Association | Used to develop uacheck. |
| [uacheck's own set](https://github.com/hajekt2/uacheck/tree/v0.1.0/scripts/conformance/defectset) | 224 | Generated files, one defect or one unusual but allowed case each | **Made to develop uacheck.** It is no fair comparison, so it is in no chart. |
| [Card agreements](https://www.consumerfinance.gov/credit-cards/agreements/) | 100 | Real tagged documents of 100 issuers, chosen at random. Only for speed and memory. | One kind of document. |

The blind files stay private, because a public blind set is no longer blind. Only the totals are here.
[results/blind-commitment.txt](results/blind-commitment.txt) has the SHA-256 of the labels and of the list of all files, so
that they cannot be changed later without notice. All halves have now been used, so the next version of uacheck needs new files.
Blind sets 2 and 3 also have 60 unchanged real documents each. Every checker fails nearly all of them on formal rules, the good
ones too, so they say nothing about reading and are not in the tables.

## How it is counted

- **Noticed**: the checker says something about the broken file that it does not say about the healthy original, as a failure
  or as a warning. It does not have to name the real defect, so this number is an upper bound.
- **Failed**: the checker reports a failure. For the veraPDF corpus any failure counts. For uacheck's own set only a failure
  that the original does not have.
- **Alarm on a healthy file**, in blind sets 1 and 3: a rule speaks on a healthy file, and the same rule spoke up for one of
  the defects. A tool that notices little can raise few alarms, so read both numbers together. Not every alarm is false: in 5
  healthy files of set 3 half B, and in 7 of half A, uacheck, veraPDF and page all report content without a tag. In one more
  file of half A uacheck reports an English sentence that is marked as Swedish, which is true.
- **New warning in blind set 2**: a rule speaks more often on the healthy file than on the document it was made from.
- **Advice**: warnings do not count as failures. [bench/tools.py](bench/tools.py) says what is a failure for each tool. It is
  always the tool's own decision.
- **Speed**: the median of five runs, with each tool's own way to take many files. page takes one file at a time, so the
  benchmark starts one process per core. The times come from a [public run](https://github.com/hajekt2/uacheck-bench/actions/runs/52519291230)
  on a GitHub runner with 4 cores of an AMD EPYC 7763 and no other work. Compare times only within one run.
- veraPDF tests only the rules of the standard and says so. It does not claim to judge reading order.

Not included yet: PAC, Adobe Acrobat and other commercial products.

## Corrections

- 29 December 2026: the count of alarms on healthy files left out rules with a space in their name. page had 0 of 60 in blind
  set 1; the right number is 4 of 60. The numbers of the other tools were right.

## Run it yourself

Needs Docker, Python 3.12 or newer, 1 GB of disk space, and 4 cores for the speed test. The full run takes about an hour.

```sh
python3 fetch.py     # downloads the files from their sources and checks each SHA-256
./run.sh             # builds the image and runs the checkers
python3 score.py     # counts, and writes results/
python3 charts.py    # draws the charts and prints the tables
```

The [Speed workflow](.github/workflows/speed.yml) measures the times again on GitHub after every change of a tool.

To test another build of uacheck: `UACHECK=/path/to/uacheck ./run.sh answers`.

**Add a checker**: add its download, version and SHA-256 to [docker/tools.json](docker/tools.json), and its command and a
reader for its report to [bench/tools.py](bench/tools.py). A pull request that improves how a tool is used is welcome, most of
all from its authors.

## Licence

The code is under the [Apache License 2.0](LICENSE). No test document and no checker is part of this repository. Each comes
from its own source under its own licence, named in [sets](sets) and [docker/tools.json](docker/tools.json).
