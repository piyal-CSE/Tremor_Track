# Research protocol — proposed, not a completed paper

Question: can probabilistic count forecasts calibrated on chronological regional catalogues improve on transparent historical rate baselines? A second question is whether the benefit transfers to tectonically distinct regions.

Implemented: regional count catalogue collection and deduplication, daily bins including zero days, chronological evaluation, fixed-shape Omori posterior predictive prototype, Poisson regression and two rate baselines. The online prototype and offline daily-count experiment target different outcomes; do not compare their scores directly.

Next scientific steps: define mainshock sequence selection without future leakage; estimate completeness magnitude per region and time, distinguish triggered/background events, implement and validate ETAS and Reasenberg–Jones baselines on the same target, compare neural temporal point processes with calibrated uncertainty, use strictly held-out earthquake sequences and regional transfer experiments, assess forecast reliability under catalog revision and incompleteness, publish code/data query metadata and uncertainty intervals. Pre-register split and metric decisions. Include negative results; do not claim novelty before a systematic literature review. The present model's prior and Omori parameters are illustrative, not fitted to independent data. A publication-ready contribution requires independent scientific evaluation and literature verification.

Primary resources: https://earthquake.usgs.gov/fdsnws/event/1/ ; https://earthquake.usgs.gov/data/aftershocks/ ; https://www.isc.ac.uk/iscbulletin/ ; https://www.globalcmt.org/ .
