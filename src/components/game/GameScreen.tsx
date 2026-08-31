import { useState } from "react";

export default function GameScreen() {
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <div className="game-screen">
      <header className="game-header">
        <div className="game-score">
          <span className="game-score-label">SCORE</span>
          <strong className="game-score-value">0</strong>
        </div>

        <button
          className="game-menu-button"
          onClick={() => setMenuOpen(true)}
          aria-label="Open menu"
        >
          ☰
        </button>
      </header>

      <main className="game-stage">
        <div className="game-board-placeholder">
          GAME BOARD
        </div>
      </main>

      {menuOpen && (
        <div className="game-menu-overlay">
          <div className="game-menu-panel">
            <button
              className="game-menu-close"
              onClick={() => setMenuOpen(false)}
            >
              ×
            </button>

            <div className="game-menu-title">MENU</div>
          </div>
        </div>
      )}
    </div>
  );
}
