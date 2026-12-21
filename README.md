# <center>Multimedia Wireless Networks (ET5907701)</center>


  - [Introduction](#introduction)
  - [1. Profile](#1-profile)
  - [2. Assignments](#2-assignments)
    - [A1 — Background Study Notes](#a1--background-study-notes)
    - [A2 — ns-3 Setup \& First Scenario](#a2--ns-3-setup--first-scenario)
    - [A3 — Literature Review](#a3--literature-review)
    - [A4 — Baseline Reproduction](#a4--baseline-reproduction)
    - [Final Project — Your Modification](#final-project--your-modification)

## 1. Profile

1. Name: 謝秉祐 Hsieh,Pingyu(Karl)
2. Student ID: M11502203
3. Department:ECE
4. Student status: NTUST Student 
5. Path:  Advanced — own topic
6. Topic: Improving Spatial Generalization of Simulated Uplink Channel-Fingerprint Localization

## 2. Assignments

Every assignment is due **08:00 A.M. on the morning of its presentation** and is graded the
same way: **50% documents** (30% study note, 20% rehearsal presentation) + **50% presentation
& Q&A**. Record your rehearsal with
[PowerPoint Speaker Coach](https://support.microsoft.com/en-us/powerpoint/rehearse-your-slide-show-with-speaker-coach),
have an LLM review it, and commit the feedback.

| Assignment | Due & presented | Time |
| :--------- | :-------------- | :--- |
| [A1](#a1--background-study-notes) | Week 4 · 9/29 | 5 min |
| [A2](#a2--ns-3-setup--first-scenario) | Week 7 · 10/20 | 10 min |
| [A3](#a3--literature-review) | Week 11 · 11/17 | 10 min |
| [A4](#a4--baseline-reproduction) | Week 13 · 12/1 | 15 min |
| [Final Project](#final-project--your-modification) | Week 15 *(basic)* / Week 16 *(advanced)* | 20 min |

### A1 — Background Study Notes

- [Assignment Information](https://github.com/bmw-ece-ntust/multimedia-wireless-network?tab=readme-ov-file#a1--background-study-notes)
- Submissions:
  - [ ] [Study Note](https://github.com/Karlyoo/Multimedia_Wireless2026/tree/main/A1) — five-minute presentation, how to read a paper, and your project proposal
  - [ ] [Slides](https://docs.google.com/presentation/d/1ad6f84Sg2GO969FbYZmZrRM4GB2siC0ZCy5N41G06nA/edit?usp=sharing)
  - [ ] [Rehearsal Presentation](https://drive.google.com/drive/folders/1K7nD0jXtXTcHjZYyhzy7J6HCSpL75bed) — Speaker Coach recording and the LLM review
  - [ ] [Peer Review](https://forms.gle/eGE2JJgjXpCXwqfq7)

### A2 — ns-3 Setup & First Scenario

- [Assignment Information](https://github.com/bmw-ece-ntust/multimedia-wireless-network?tab=readme-ov-file#a2--ns-3-setup--first-scenario)
- Submissions:
  - [ ] [Study Note](https://github.com/Karlyoo/Multimedia_Wireless2026/blob/main/A2/study_note.md) — ns-3 version, platform, install steps, what broke
  - [ ] [Source code + run command](A2/study_note.md#4-source-code-and-reproduction) —
  [`scratch/xr-pose-uplink.cc`](A2/scratch/xr-pose-uplink.cc) and
  [`scratch/plot-xr-pose-results.py`](A2/scratch/plot-xr-pose-results.py).
  - [ ] [Result from your own run](A2/study_note.md#5-result-from-my-own-run) — 6,000
  packets sent and received, 0% loss, 1.0816 ms mean/max delay, 80 kbps,
  traces, plots, and PCAP captures.
  - [ ] [Rehearsal Presentation](https://drive.google.com/drive/u/0/folders/1T-f5xERyI-J50wVEzm1GRMWEarNDUEpG)
  - [ ] [Peer Review](https://forms.gle/eGE2JJgjXpCXwqfq7)

### A3 — Literature Review

- [Assignment Information](https://github.com/bmw-ece-ntust/multimedia-wireless-network?tab=readme-ov-file#a3--literature-review)
- Submissions:
  - [ ] [Study Note](https://github.com/Karlyoo/Multimedia_Wireless2026/blob/main/A3/study_note.md) — per paper: problem / importance / challenges, system model (environment, I/Ps, O/Ps, metrics), experimental settings for ns-3
  - [ ] [Revised project proposal](https://github.com/Karlyoo/Multimedia_Wireless2026/blob/main/A3/proposal.md) — what changed from A1 and why
  - [ ] [Rehearsal Presentation](https://drive.google.com/drive/u/0/folders/1mctjV1ysH1VY3vLCl3qrBKhlK7zRmoMi)
  - [ ] [Peer Review](https://forms.gle/eGE2JJgjXpCXwqfq7)


### A4 — Baseline Reproduction

- [Assignment Information](https://github.com/bmw-ece-ntust/multimedia-wireless-network?tab=readme-ov-file#a4--baseline-reproduction)
- Submissions:
  - [ ] [Study Note](A4/study_note.md)
  - [ ] [Flowchart + source code for simulation and analysis](A4/src/README.md)
  - [ ] [Numerical results](A4/study_note.md#5-numerical-results) — Figure 7 reference overlays, parameters, seeds and 10 runs per condition
  - [ ] [Noise sensitivity and Figure 5 geometry](A4/noise_study.md) — noiseless / 1 / 6 / 11 dB, paired runs and assumptions
  - [ ] [UE trajectory and direction controls](A4/geometry_study.md) — Figure-5-aligned approximation, matched +x/+y paths and reversal checks
  - [ ] [Small height/bearing tests](A4/sensitivity_study.md) — one-factor controls, five matched runs per setting
  - [ ] [Figure 6 channel-power heatmaps](A4/figure6_study.md) — PDP, transfer-function power and formal-paper comparison
  - [ ] [15-minute English slides](A4/A4-baseline-reproduction-en.pptx) — [PDF](A4/A4-baseline-reproduction-en.pdf) / [speaker notes and timings](A4/presentation.md)
  - [ ] [Rehearsal Presentation](https://drive.google.com/drive/u/0/folders/1XPkZg0MCzzgzRFJeV9J21QRRk2s_MEdA)
  - [ ] [Peer Review](https://forms.gle/eGE2JJgjXpCXwqfq7)

### Final Project — Your Modification

[Assignment Information](https://github.com/bmw-ece-ntust/multimedia-wireless-network?tab=readme-ov-file#final-project--your-modification)

**Final presentation:** [final_TimesNewRoman.pdf](Final/final_TimesNewRoman.pdf), 14 pages. Page 4 uses the corrected A4 ten-run mean-curve RMSE **0.1714**. Experiment code/evidence revision: [c8c1032](https://github.com/Karlyoo/Multimedia_Wireless2026/commit/c8c1032c26baff72a7c24aff0938d560d21360dd).

| Submission | File and status |
|---|---|
| Final report | [report.md](Final/report.md), including verified results, costs and limitations; actual reviewer responses remain pending |
| Presentation | [Final PDF](Final/final_TimesNewRoman.pdf) and [page index](Final/presentation_final.md); matching final PPTX not provided |
| One-page claim sheet | [PDF](Final/claim_sheet.pdf) / [Markdown](Final/claim_sheet.md); published experiment revision and final-PDF slide 6 |
| Flowchart and source code | [Source index](Final/src/README.md), [configuration/seeds](Final/config/simulation-seeds.json) and [version record](Final/config/submission-version.json) |
| Results vs. baseline | [Report results](Final/report.md#6-results-vs-baseline), [Edge supplement](Final/edge_report.md) and [sweep/TopEdge supplement](Final/sweep_report.md) |
| Rehearsal presentation | Actual recording and LLM feedback not yet provided |
| Peer review | [Review form](https://forms.gle/eGE2JJgjXpCXwqfq7); submission not confirmed |

Experiment figures:

- [Interior CDF](Final/results/models-interior-100-v2/error-cdf.png)
- [Edge CDF](Final/results/models-edge-100-v1/error-cdf.png)
- [Four-point training-budget sweep](Final/results/sweep-100-v1/training-fraction-sweep.png)
- [TopEdge geometry and CDF](Final/results/sweep-100-v1/topedge-result.png)

See [artifact scope and presentation versions](Final/SUBMISSION.md) for retained originals, verification and the distinction between published result files and local raw data/weights. Earlier generated PPTX/PDF and notes are superseded drafts, not the editable source of the final presentation.
