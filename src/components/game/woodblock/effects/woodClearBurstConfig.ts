// ===== WBC CLEAR EFFECT TIMING =====
// 900ms irregular wood movement -> immediate radial explosion.
// Block body disappears quickly; free gold dust continues independently.
// No current-pose preservation.
export const WOOD_CLEAR_WAGGLE_MS = 900;
export const WOOD_CLEAR_POP_MS = 380;
export const WOOD_CLEAR_BURST_MS =
  WOOD_CLEAR_WAGGLE_MS + WOOD_CLEAR_POP_MS;
