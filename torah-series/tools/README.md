# Tools
- `check.py <phase1-coverage-map dir>`: checks that every chapter is fully covered by coverage items, verse by verse.
- `assign.py <torah-series dir> tools/episodes.txt`: checks that the episodes are continuous, assigns every coverage item to an episode, writes the Ep column and regenerates the Phase 3 season files and episodes.json. Edit `episodes.txt` to change episode boundaries; for a clean re-run, first reset the Ep column to TBD.
