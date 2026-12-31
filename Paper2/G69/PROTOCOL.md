# G69 · SIMULATED frozen check, 2026-12-31

Use G68/frozen.json verbatim for all four policies. G33 dev cities
only in sorted order, towers 0–2 each. Use data64.task defaults with
new seeds [69, tower index 0–14, draw 0–11]. Same underlying maps and
positions, fresh task samples and noise. G36 search 64 beams, batch four,
48 then complete, 25 context sweeps, no extra sweeps, 1 dB misses.
Use G67 metrics and gates unchanged. Require every draw averaged over
three networks at most 10% misses, fewer readings overall and savings
in at least four cities versus fixed 2%. Report individual breaches,
full scans and paired city results. Only one check, no reselection
or seed retries. Preserve failures. No measured or locked data.
