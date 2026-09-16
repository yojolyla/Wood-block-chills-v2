import StoryGameFlow from "../story/StoryGameFlow";
import WoodBlockGame from "./woodblock/WoodBlockGame";

export default function GameScreen() {
  return (
    <StoryGameFlow>
      {({ onAllClear, gameVisible }) => (
        <div
          style={{
            opacity: gameVisible ? 1 : 0,
            transition: "opacity 720ms cubic-bezier(.22,.61,.36,1)",
            pointerEvents: gameVisible ? "auto" : "none",
          }}
        >
          <WoodBlockGame onAllClear={onAllClear} />
        </div>
      )}
    </StoryGameFlow>
  );
}
