# G67 · SIMULATED development, 2026-12-31

Protocol 757099e. All three attempts failed. See summary.txt for every
metric, picks.csv for levels, results.csv.gz for paired outcomes and
run.log for command and time. Original G37 seeds [50,tower,draw].
Full-data G66 controls matched. The final replay counts city savings
only beyond 1e-10 readings to exclude floating point ties.

The old rule picked 5% in all folds and breached 10% on 17/180 draws.
Fixed 2% used 7.114 readings with zero draw breaches and one individual
network breach. The common and split rules saved 1.56% and 1.12% but
only changed the baseline in one and two cities respectively. The
stricter rule removed the individual breach at 17.07% greater cost.
The next available step from 2 to 2.5% was often too large even after
round one. Test smaller steps and longer protection.
