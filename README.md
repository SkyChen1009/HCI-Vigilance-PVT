# HCI Assignment 3 — Vigilance and PVT

**Szu-Kai Chen (115034580)** · Human-Computer Interaction, NTHU, Autumn 2026

| | |
|---|---|
| 🎮 Play the prototype | **https://skychen1009.github.io/HCI-Vigilance-PVT/NightWatch_PVT/** (open on iPhone Safari) |
| 📄 Report | [`HCI_Chen_SzuKai_Assignment3.pdf`](HCI_Chen_SzuKai_Assignment3.pdf) |
| 📊 Task 1 analysis | [`Task1_Analysis/`](Task1_Analysis/) |
| 🌊 Task 2 source code | [`NightWatch_PVT/`](NightWatch_PVT/) |

## Repository structure

```
├── README.md
├── HCI_Chen_SzuKai_Assignment3.pdf         report
├── pvtb.data.2026-115034580.xlsx           Task 1 raw PsyToolkit PVT-B data
├── Task1_Analysis/
│   ├── pvt_analysis.py                     analysis script (Task 1.2)
│   ├── pvt_summary.csv / pvt_summary.png   summary table
│   └── pvt_trials_classified.csv           every trial with its classification
├── NightWatch_PVT/                         Task 2 prototype (single-file web app)
│   ├── index.html
│   └── README.md                           full technical documentation
└── nightwatch_anon_*.csv                   sample sessions exported from the prototype
```

Demo videos are hosted on YouTube and are not stored in this repository.

---

## Task 1 — Baseline PVT-B

A participant completed the 3-minute PsyToolkit PVT-B. `Task1_Analysis/pvt_analysis.py` reads the raw export (`.txt` or `.xlsx`) and computes the trial statistics and the 7 PVT metrics from Lecture Topic 6.

```bash
pip install pandas numpy openpyxl matplotlib
python Task1_Analysis/pvt_analysis.py          # auto-detects pvtb.data*.txt / .xlsx in the repo root
```

| Basic trial statistics | Value |
|---|---:|
| Total trials | 64 |
| Valid trials (RT ≥ 100 ms, lapses included) | 64 |
| Error trials (false starts + lapses) | 7 |
| — False starts / anticipations (RT < 100 ms) | 0 |
| — Lapses (RT ≥ 500 ms) | 7 |
| Error-free trials (100 ≤ RT < 500 ms) | 57 |
| Mean / median RT | 366.17 / 312.50 ms |

| 7 PVT metrics (Lecture Topic 6) | Value |
|---|---:|
| 1. 1/RT | 3.11 s⁻¹ |
| 2. 1/RT500 | 3.33 s⁻¹ |
| 3. 1/RT variability (90th − 10th percentile) | 1.91 s⁻¹ |
| 4. False RT | 0 % |
| 5. Lapses | 7 (10.9 %) |
| 6. Fastest 10 % | 4.21 s⁻¹ |
| 7. Slowest 10 % | 1.14 s⁻¹ |

---

## Task 2 — Night Watch (守夜燈塔): a PVT-based game

### Demo videos

Click a thumbnail to watch on YouTube.

<table>
  <tr>
    <th>1. 30-second demo of the system in action</th>
    <th>2. Simple HUD with PVT cues (screen)</th>
    <th>3. HUD with PVT and Cognitive Load cues (screen)</th>
  </tr>
  <tr>
    <td align="center"><a href="https://youtube.com/shorts/5biPEsOJtqQ"><img src="https://img.youtube.com/vi/5biPEsOJtqQ/hqdefault.jpg" width="260" alt="30-second demo video"></a></td>
    <td align="center"><a href="https://youtube.com/shorts/--lMOxcWnnU"><img src="https://img.youtube.com/vi/--lMOxcWnnU/hqdefault.jpg" width="260" alt="Simple HUD screen recording"></a></td>
    <td align="center"><a href="https://youtube.com/shorts/7-D4FOQmEVU"><img src="https://img.youtube.com/vi/7-D4FOQmEVU/hqdefault.jpg" width="260" alt="Cognitive-load HUD screen recording"></a></td>
  </tr>
</table>

### Design rationale

Night Watch is a mobile PVT game set on a lighthouse night shift. The target context is sustained-attention work such as night watch, monitoring and late-night study, where reaction speed degrades as fatigue builds. The player is the keeper: ships switch on distress lanterns at random spots on a dark sea, and the keeper must tap as soon as a light appears.

To reduce the monotony of a traditional PVT, the game wraps the task in a story, a calm animated seascape, scores, combo streaks, a light-beam "rescue" animation and an end-of-watch grade. The scientific core is unchanged. Stimuli follow a uniform random 1–3 s ISI and appear instantly within one frame. RT is logged in milliseconds from the display frame to the touch timestamp. Taps before onset or under 100 ms are recorded as false starts, and RTs ≥ 500 ms as lapses. A tap anywhere on the screen counts, so no aiming time contaminates RT.

The design applies Cognitive Load theory. Working memory is limited, so every extra on-screen element can slow responses for reasons unrelated to vigilance. The task therefore stays 0-back (no memorizing or choosing), the HUD is chunked into three groups (time, score, rescues/streak), and feedback appears only during the ISI, never alongside a stimulus. A high-load HUD condition keeps identical stimuli but adds task-irrelevant, constantly changing information. Comparing the two within subjects, using RT and lapses, tests whether interface load affects PVT performance and justifies the lean main design.

### Interface conditions

| Condition | Role | What is on screen |
|---|---|---|
| **Simple HUD (精簡 HUD)** | Main design | Three chunks: time/progress, score, rescues/streak |
| **High-load HUD (高負荷 HUD)** | Cognitive-load control | Same stimuli and rules, plus a radio ticker, live stats, fuel and wind that keep changing |
| **Classic PVT (經典 PVT)** | Baseline | Black screen with a red millisecond counter, like PsyToolkit |

At the end of each session the app shows:
- the 7 PVT metrics and trial statistics
- a first- vs second-half (time-on-task) comparison
- NASA-TLX and engagement ratings
- signal-detection measures
- an RT-over-time chart

Data can be exported as CSV. See [`NightWatch_PVT/README.md`](NightWatch_PVT/README.md) for timing details, metric definitions and the CSV format.

### Run it

- **Online:** https://skychen1009.github.io/HCI-Vigilance-PVT/NightWatch_PVT/
- **Locally:** open `NightWatch_PVT/index.html` in any modern browser. There is no build step and there are no dependencies.
