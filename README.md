# PDF accessibility checker benchmark

How well do open-source checkers find accessibility defects in PDF files, how often are they wrong, and how fast are they?
This benchmark runs six of them on the same files, in one container, without a network.

**Who made this:** the author of [uacheck](https://github.com/hajekt2/uacheck), one of the six. Read the results with that
in mind, check them with the steps below, and [open an issue](https://github.com/hajekt2/uacheck-bench/issues) if a tool is
used or counted wrongly.

## Results

Run on 27 December 2026.

![Documents that look fine but read wrong](results/charts/broken-for-readers.svg)

Most checkers test the rules of the standard. A document can follow almost all of them and still be read in the wrong order.
uacheck 0.2.0 was made to notice such documents, and notices 17 of 30 in the half of the blind set that was new to it.
Version 0.1.0 noticed 8. All checkers miss a wrong text alternative almost always.

![PDF/UA-1 rules](results/charts/conformance.svg)

For the plain rules of PDF/UA-1, veraPDF, page and Horn are the most exact on the public test corpus.

![Speed](results/charts/speed.svg)

page and pdfa11y are the fastest. uacheck is the slowest on one core.

### All numbers

|  | uacheck 0.2.0 | veraPDF 1.30.4 | page 0.14.1 | Horn 0.4.0 | pdfa11y 0.0.15 | outloud 0.2.1 |
|---|--:|--:|--:|--:|--:|--:|
| **Blind set, half B**: broken files noticed | 17 / 30 | 4 / 30 | 4 / 30 | 0 / 30 | 5 / 30 | 4 / 30 |
| Blind set, half B: healthy files with a false alarm | 3 / 30 | 3 / 30 | 0 / 30 | 0 / 30 | 3 / 30 | 1 / 30 |
| Blind set, half A: broken files noticed | 22 / 30 | 4 / 30 | 4 / 30 | 0 / 30 | 4 / 30 | 7 / 30 |
| Blind set, half A: healthy files with a false alarm | 1 / 30 | 1 / 30 | 0 / 30 | 0 / 30 | 2 / 30 | 0 / 30 |
| **PDFa11yMut**: files broken for readers noticed | 31 / 39 | 4 / 39 | 4 / 39 | 7 / 39 | 11 / 39 | 7 / 39 |
| PDFa11yMut: files with a rule defect noticed | 30 / 30 | 30 / 30 | 30 / 30 | 30 / 30 | 30 / 30 | 30 / 30 |
| **veraPDF corpus**: broken files failed | 148 / 156 | 156 / 156 | 155 / 156 | 154 / 156 | 130 / 156 | 102 / 156 |
| veraPDF corpus: good files failed | 4 / 141 | 0 / 141 | 0 / 141 | 0 / 141 | 26 / 141 | 33 / 141 |
| **Reference Suite**: good files failed | 0 / 10 | 0 / 10 | 4 / 10 | 0 / 10 | 3 / 10 | 2 / 10 |
| **uacheck's own set**: broken files failed | 152 / 154 | 147 / 154 | 148 / 154 | 128 / 154 | 108 / 154 | 93 / 154 |
| uacheck's own set: good files failed | 0 / 70 | 4 / 70 | 8 / 70 | 10 / 70 | 12 / 70 | 12 / 70 |

| Blind set, both halves, by kind of defect | uacheck 0.2.0 | veraPDF 1.30.4 | page 0.14.1 | Horn 0.4.0 | pdfa11y 0.0.15 | outloud 0.2.1 |
|---|--:|--:|--:|--:|--:|--:|
| Blocks in the wrong order | 7 / 10 | 0 / 10 | 0 / 10 | 0 / 10 | 0 / 10 | 5 / 10 |
| Visible content missing from the tags | 8 / 8 | 8 / 8 | 8 / 8 | 0 / 8 | 8 / 8 | 0 / 8 |
| Two tags point at each other's content | 4 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 0 / 8 |
| Parts of one paragraph in the wrong order | 4 / 10 | 0 / 10 | 0 / 10 | 0 / 10 | 0 / 10 | 2 / 10 |
| Same element read twice | 8 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 0 / 8 |
| Body text marked as decoration | 8 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 3 / 8 |
| False text alternative | 0 / 8 | 0 / 8 | 0 / 8 | 0 / 8 | 1 / 8 | 1 / 8 |

|  | uacheck 0.2.0 | veraPDF 1.30.4 | page 0.14.1 | Horn 0.4.0 | pdfa11y 0.0.15 | outloud 0.2.1 |
|---|--:|--:|--:|--:|--:|--:|
| 100 real files, 1 core | 76.8 s | 37.4 s | 5.4 s | 9.3 s | 7.4 s | 40.1 s |
| 100 real files, 8 cores | 16.2 s | 17.9 s | 1.9 s | 13.5 s | 6.6 s | 39.9 s |
| One real file, median | 0.38 s | 1.49 s | 0.04 s | 0.07 s | 0.04 s | 0.44 s |
| One real file, slowest | 13.0 s | 8.6 s | 1.9 s | 4.6 s | 2.3 s | 16.1 s |
| Memory for one real file, median | 116 MB | 343 MB | 53 MB | 53 MB | 53 MB | 88 MB |

Every answer for each public file is in [results](results), with the rules that spoke.

## The files

| Set | Files | What it is | Bias to know about |
|---|--:|---|---|
| Blind set | 120 | Two halves, each with 30 files with one defect that a reader notices, and 30 unusual but healthy files | Ordered by the author of uacheck and made by an AI model without access to any checker. Its kinds of defect are the kinds uacheck wants to find. The totals of half A were known while uacheck 0.2.0 was made. **Half B was first run on the finished code**, so it is the one in the chart. |
| [PDFa11yMut](https://github.com/gaurijain21/pdfa11ymut) | 69 | Files of the Reference Suite with one defect each | Published. The totals per kind of defect were known while uacheck 0.2.0 was made. The files were not used. |
| [veraPDF corpus](https://github.com/veraPDF/veraPDF-corpus) | 297 | One rule of PDF/UA-1 per file, broken or kept | Made by the authors of veraPDF, and also used to develop uacheck. |
| [PDF/UA Reference Suite](https://pdfa.org/resource/pdfua-reference-suite/) | 10 | Good example documents of the PDF Association | Used to develop uacheck. |
| [uacheck's own set](https://github.com/hajekt2/uacheck/tree/v0.1.0/scripts/conformance/defectset) | 224 | Generated files, one defect or one unusual but allowed case each | **Made to develop uacheck.** It is no fair comparison, so it is in no chart. |
| [Card agreements](https://www.consumerfinance.gov/credit-cards/agreements/) | 100 | Real tagged documents of 100 issuers, chosen at random. Only for speed and memory. | One kind of document. |

The blind files stay private, because a public blind set is no longer blind. Only the totals are here.
[results/blind-commitment.txt](results/blind-commitment.txt) has the SHA-256 of the labels and of the list of all files, so
that they cannot be changed later without notice. Both halves have now been used, so the next version of uacheck needs new files.

## How it is counted

- **Noticed**: the checker says something about the broken file that it does not say about the healthy original, as a failure
  or as a warning. It does not have to name the real defect, so this number is an upper bound.
- **Failed**: the checker reports a failure. For the veraPDF corpus any failure counts. For uacheck's own set only a failure
  that the original does not have.
- **False alarm in the blind set**: a rule speaks on a healthy file, and the same rule spoke up for one of the defects. A tool
  that notices little can raise few false alarms, so read both numbers together.
- **Advice**: warnings do not count as failures. [bench/tools.py](bench/tools.py) says what is a failure for each tool. It is
  always the tool's own decision.
- **Speed**: the median of five runs, with each tool's own way to take many files. page takes one file at a time, so the
  benchmark starts one process per core. The host has an AMD Threadripper PRO 5965WX. uacheck 0.2.0 was measured a few
  hours after the others, on the same host with some other work on it.
- veraPDF tests only the rules of the standard and says so. It does not claim to judge reading order.

Not included yet: PAC, Adobe Acrobat and other commercial products.

## Run it yourself

Needs Docker, Python 3.12 or newer, 1 GB of disk space, and 8 cores for the speed test. The full run takes about an hour.

```sh
python3 fetch.py     # downloads the files from their sources and checks each SHA-256
./run.sh             # builds the image and runs the checkers
python3 score.py     # counts, and writes results/
python3 charts.py    # draws the charts and prints the tables
```

To test another build of uacheck: `UACHECK=/path/to/uacheck ./run.sh answers`.

**Add a checker**: add its download, version and SHA-256 to [docker/tools.json](docker/tools.json), and its command and a
reader for its report to [bench/tools.py](bench/tools.py). A pull request that improves how a tool is used is welcome, most of
all from its authors.

## Licence

The code is under the [Apache License 2.0](LICENSE). No test document and no checker is part of this repository. Each comes
from its own source under its own licence, named in [sets](sets) and [docker/tools.json](docker/tools.json).
