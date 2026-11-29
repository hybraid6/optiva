# Optiva demo: narration script

The video (`Optiva_demo.mp4`, 1:33, 5.4 MB) is a silent, captioned walkthrough of the app for the demo region GBR-R05. Read the lines below over it if you want a voice-over; each block starts when its scene appears. Every number is the app's own output for the week of 30 December 2024 (synthetic data).

| Time | Screen | Say |
| --- | --- | --- |
| 0:00 | Title card | "Optiva helps hospitals serve more patients without consuming more. We're team DAYTAH: Ameerah, Damilare and Obinna." |
| 0:04 | Weekly overview | "Every week, Optiva checks each region against clear rules: ICU, A&E, elective waits, staff and supplies. Our demo region, GBR-R05 in the UK, needs action in three of five areas." |
| 0:12 | Weekly brief | "One click gives a brief anyone can read in a few seconds: what's wrong, and what to do this week." |
| 0:19 | Strain & forecast | "The forecast shows ICU occupancy reaching 87% in the next four weeks, above the 85% target." |
| 0:26 | Recommendations: plan | "Optiva always tries the cheapest, lowest-footprint option first. Here, ICU stays about two hours shorter close the whole gap, saving close to a million dollars over four weeks." |
| 0:35 | Recommendations: options | "Compare that with buying the capacity: 21 new beds, 28 million dollars, 600 tonnes of CO₂e to build them, and 118 nurses to hire." |
| 0:43 | Simulator | "Managers can combine the levers themselves, then send the plan straight to the tracker." |
| 0:50 | Supplies | "Supplies are ordered for the forecast, not last year's peak. Lab kits already cover ten weeks, so Optiva orders none this cycle, where the usual rule would order almost 4,000." |
| 0:58 | Supplies: 2024 replay | "Replaying 2024, Optiva held 2.7 weeks of lab-kit stock instead of 7.4, with nothing wasted and no shortfalls." |
| 1:05 | Impact | "Across all 212 regions, ordering by forecast avoided 2.1 million dollars of write-offs and 14 tonnes of waste, and every ICU gap was closed without buying a bed." |
| 1:14 | Tracker | "Every action gets a baseline, a target, an owner and a review date, so the team can see what worked." |
| 1:21 | History & benchmarks | "And for context: GBR-R05 is the most strained of 212 regions and still hasn't recovered from the pandemic, which is why acting early matters." |
| 1:27 | End card | "Optiva: flag strain, free up, reallocate, buy, and track. The code, notebooks and report are on GitHub." |

## Rebuilding the video

The frames are screenshots of the running app (1600 × 900, rendered at 1280 × 720, 30 fps, H.264). To rebuild after a change to the app:

1. Start the app: `streamlit run app/Home.py`.
2. Take the screenshots of each page with any browser tool, or record your own screen with OBS or the Windows Game Bar (Win + Alt + R) following the timings above.
3. Keep the file under 10 MB: at 1280 × 720 a 90-second recording at a moderate bitrate is usually 5–8 MB.
