# FUNNEL — Futoshiki Blitz

Bismillah. Exact solver flagship: bitmask domains, queue
propagation (singleton elimination, inequality bound trimming,
hidden singles in dirty units only), MRV search with inequality
degree tie-break, initial windows from longest inequality chains.
Antigravity 429 s.d. ~22 Des — tanpa verdict, dicatat jujur.

## Evidence

- Public examples ex1/ex2/p1 exact; p1-practice 31 puzzles
  13.7 ms/run, ex2-edges 2.6 ms/run (draft bench).
- Own generated 30-puzzle minimal set (5x5-8x8) 13.1 ms/run,
  every solution unique and exact.
- Variants tested and rejected: naked pairs (14.8 ms) and
  binary branching (15.2 ms) vs base 14.2 ms on hard set;
  dirty-unit hidden singles kept (~8% faster than full scan).
- Dimension beaten vs yesterday: propagation depth per CPU
  microsecond — queue + dirty units instead of rescanning.
