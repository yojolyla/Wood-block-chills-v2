import StoryGameFlow from "../story/StoryGameFlow";
import WoodBlockGame from "./woodblock/WoodBlockGame";

type Props = {
  onReturnToLibrary: () => void;
};

export default function GameScreen({ onReturnToLibrary }: Props) {
  return (
    <StoryGameFlow onEndingExplore={onReturnToLibrary}>
      {({ onAllClear, gameVisible, storyThumbnailChapterId, onStoryThumbnailClick }) => (
        <>
          <button
            type="button"
            onClick={onAllClear}
            style={{
              position: "fixed",
              right: 12,
              top: 12,
              zIndex: 20000,
              padding: "8px 11px",
              borderRadius: 8,
              border: "1px solid rgba(255,255,255,.35)",
              background: "rgba(0,0,0,.72)",
              color: "#fff",
              fontSize: 11,
              fontWeight: 700,
              cursor: "pointer",
            }}
          >
            TEST ALL CLEAR
          </button>

        <div
          style={{
            opacity: gameVisible ? 1 : 0,
            transition: "opacity 720ms cubic-bezier(.22,.61,.36,1)",
            pointerEvents: gameVisible ? "auto" : "none",
          }}
        >
          <WoodBlockGame
            onAllClear={onAllClear}
            storyThumbnailChapterId={storyThumbnailChapterId}
            onStoryThumbnailClick={onStoryThumbnailClick}
            onResetToLibrary={onReturnToLibrary}
          />
        </div>
        </>
      )}
    </StoryGameFlow>
  );
}
