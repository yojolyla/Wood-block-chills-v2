WoodClearBurst — FINAL VISUAL REFERENCE

Purpose
- Final approved WBC line-clear effect.
- This is the canonical visual reference to preserve when integrating or tuning later.
- Internal prototype number V32 should NOT be used in production code names.

Core behavior
1. Blocks never overlap.
2. Pressure rises as spacing becomes extremely tight, but edges do not cross.
3. Independent rough micro-rattle / collision tension near peak pressure.
4. Final pressure break feels explosive: strong, abrupt "뿌악!/빡!" release.
5. Blocks launch in multiple directions with a hard initial spring impulse.
6. After release, flight stays smooth and inertial; no mid-flight pulling or abrupt direction changes.
7. Warm premium gold/wood trail and fine dust follow the blocks.
8. Dust lags, detaches, and fades later than the blocks.
9. No stars, no cartoon smoke, no jelly deformation, no block overlap.
10. Preserve original wood texture and block shape.

Production naming
- Component: WoodClearBurst
- Styles: WoodClearBurst.css
- Config: woodClearBurstConfig.ts

Integration principle
- Keep game logic independent.
- WoodBlockGame should only pass cleared-cell coordinates / block information to WoodClearBurst.
- Do not alter board layout, drag logic, tray, score logic, background, block placement, or clear detection.
- Tuning should happen in the effect config/module, not in core game code.

Files
- WoodClearBurst_FINAL_REFERENCE.gif : exact approved visual reference
- WoodClearBurst_REFERENCE.html       : self-contained reference viewer
- wood_block_brown_original_clean_alpha.png
- wood_block_red_game_source.png
