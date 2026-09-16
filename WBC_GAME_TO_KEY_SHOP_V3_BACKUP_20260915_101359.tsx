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
          {import.meta.env.DEV && (
            <button onClick={onAllClear}>
              TEST ALL CLEAR
            </button>
          )}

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
