# 守夜燈塔 Night Watch — PVT Game

A gamified **Psychomotor Vigilance Test (PVT)** for iPhone, built as a single mobile web page.
HCI Assignment 3 · Task 2 (NTHU, Autumn 2026).

玩家是燈塔守夜人：船燈在海面上的隨機位置、隨機時間亮起，看到就點擊螢幕任何地方。遊戲記錄每次的反應時間，3 分鐘後顯示 7 項 PVT 指標與認知負荷分析。

## Run

- **Online**: https://skychen1009.github.io/HCI-Vigilance-PVT/NightWatch_PVT/ (open on iPhone Safari)
- **Local**: open `index.html` in any modern browser. No build step, no dependencies.
- **iPhone full-screen**: Safari → Share → *Add to Home Screen*.

Demo videos and the design rationale are in the [repository README](../README.md).

### Deploy with GitHub Pages

1. In [SkyChen1009/HCI-Vigilance-PVT](https://github.com/SkyChen1009/HCI-Vigilance-PVT), go to **Settings → Pages**.
2. Set Source to *Deploy from a branch*, and Branch to `main` / `(root)`.
3. After a minute or two the game is served at `https://skychen1009.github.io/HCI-Vigilance-PVT/NightWatch_PVT/`.

## Features

| | |
|---|---|
| Interface conditions (IV) | **精簡 HUD**（main design）· **高負荷 HUD**（cognitive-load control）· **經典 PVT**（PsyToolkit-style baseline） |
| Session | 3 minutes (official) or 30-second practice |
| ISI | Uniform random 1–3 s (default), 1–4 s, or 2–10 s |
| Results | 7 PVT metrics (Lecture Topic 6), trial statistics, CV, cognitive-load analysis, NASA-TLX, engagement rating, SDT (d′), RT-over-time chart |
| Data | Per-session CSV, and all saved 3-minute sessions in one long-format CSV |

## PVT validity

- **Random ISI** after every response or false start, so stimulus onset cannot be anticipated.
- **Instant onset**: the ship lantern appears within a single frame, with no fade and no sound (visual only).
- **Whole screen is the response target**: no aiming is required.
- **Millisecond timing**: stimulus onset uses the `requestAnimationFrame` frame timestamp (frame after the draw ≈ display time); the response uses the touch event's high-resolution `timeStamp` (same clock as `performance.now()`).
- **Error definitions**: tap before the stimulus, or RT < 100 ms → *false start*; RT ≥ 500 ms → *lapse*; no response in 30 s → *timeout* (counted as a lapse).

### The 7 PVT metrics (Lecture Topic 6)

1. **1/RT**: mean reciprocal RT of all valid trials (1/s)
2. **1/RT500**: mean 1/RT excluding lapses (RT < 500 ms)
3. **1/RT variability**: 10th–90th percentile range of 1/RT
4. **False RT**: false starts ÷ valid stimuli (%)
5. **Lapses**: RT ≥ 500 ms, including timeouts
6. **Fastest 10%**: mean 1/RT of the fastest 10% of responses
7. **Slowest 10%**: mean 1/RT of the slowest 10% of responses

## Design rationale: Cognitive Load

- **Problem.** Gamification adds things to the screen. If they compete for attention and working memory, a slower RT may reflect *interface interference* rather than *low vigilance*, and the PVT loses validity.
- **Main design (精簡 HUD).**
  - The task stays **0-back**: see it, tap it, with nothing to remember or compare.
  - The HUD shows only **three chunks**: time/progress, score, rescues/streak.
  - Feedback appears for 0.7 s inside the next ISI, so it never overlaps a stimulus.
  - There is one rule, and a tap anywhere counts.
- **Control (高負荷 HUD).** It has the same stimulus, rules and timing, plus task-irrelevant, constantly changing information in the sky area: a radio ticker, live stats, fuel and wind. Slower RT, more lapses and a higher NASA-TLX in this condition would show that on-screen information load does interfere with the PVT, which justifies keeping the main design lean.
- **Why not n-back?** n-back turns detection into memory + choice. RT would then include working-memory and decision time (Midterm Q5 model: RT = a + b·log₂(m+1) + k·n, about +80 ms per level of n), so it would no longer measure vigilance. The model is shown on the results page only as a reference, with the PVT as the n = 0 baseline.
- **Measures.**
  - Objective: PVT metrics, lapses, first- vs second-half change (time-on-task).
  - Subjective: Raw NASA-TLX.
  - Satisfaction: engagement 1–5 (ISO 9241-11).
- **Experiment.** IV = interface condition; DVs = PVT metrics, NASA-TLX, engagement. Within-subjects with counterbalanced order.
- **Supporting concepts.**
  - Signal Detection Theory (hit, false alarm, d′)
  - Model Human Processor (simple RT ≈ 240 ms)
  - Negative-polarity night display and peripheral detection
  - Universal Design: error tolerance, low physical effort, a reduced-motion option

## CSV format

**Per session** (`nightwatch_<participant>_<condition>_<date>.csv`):

`trial, type, condition, isi_ms, stim_onset_ms, rt_ms, response_ms, draw_ts_ms, present_ts_ms, stim_x, stim_y, stim_scale, participant, engagement, nasa_tlx_raw`

**All sessions** (`nightwatch_all_sessions_<date>.csv`) adds `session, session_start, participant, isi_range_s` in front and `score, engagement, nasa_tlx_raw` at the end. It has one row per trial, oldest session first.

- `type` is one of `valid`, `lapse`, `false_start`, `timeout`.
- Times are milliseconds from session start.
- `stim_x` and `stim_y` are the lantern position normalized to screen width and height.

Saved sessions live in the browser's `localStorage` on the device that played them (up to 20 three-minute sessions). Export them before clearing site data or switching devices.

## Files

```
index.html   the whole app: HTML, CSS and JavaScript (Canvas 2D, no libraries)
README.md
```
