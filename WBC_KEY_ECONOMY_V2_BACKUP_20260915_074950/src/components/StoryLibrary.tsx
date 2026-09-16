import { useState } from "react";
import storyLibraryImage from "../assets/Story_library.PNG";

type StoryId = "pipa" | "samurai" | "dream";

type Props = {
  onPick: (story: StoryId) => void;
  onOpenShop: () => void;
};

export default function StoryLibrary({ onPick, onOpenShop }: Props) { // WBC_KEY_SHOP_V1
  const [showLockedMessage, setShowLockedMessage] = useState(false);

  const handleLockedStory = () => {
    setShowLockedMessage(true);
  };

  return (
    <div className="story-library-image-screen">
      <div className="story-library-image-wrap">
        <img
          src={storyLibraryImage}
          alt="Story Library"
          className="story-library-image"
          draggable={false}
        />

        <button
          type="button"
          className="story-library-shop-hotspot"
          aria-label="Open Key Shop"
          onClick={onOpenShop}
        />

        <button
          className="story-hotspot story-hotspot-pipa"
          aria-label="The Girl with the Pipa"
          onClick={() => onPick("pipa")}
        />

        <button
          className="story-hotspot story-hotspot-samurai"
          aria-label="The Lonely Samurai — locked"
          onClick={handleLockedStory}
        />

        <button
          className="story-hotspot story-hotspot-dream"
          aria-label="The Boy Who Walks in Dreams — locked"
          onClick={handleLockedStory}
        />

        {showLockedMessage && (
          <button
            type="button"
            className="story-lock-overlay"
            aria-label="Close locked story message"
            onClick={() => setShowLockedMessage(false)}
          >
            <span className="story-lock-box" role="dialog" aria-modal="true">
              <span className="story-lock-ornament">✦</span>

              <span className="story-lock-symbols" aria-hidden="true">
                <span className="story-lock-padlock">
                  <span className="story-lock-shackle" />
                  <span className="story-lock-body">
                    <span className="story-lock-keyhole" />
                  </span>
                </span>

                <span className="story-lock-key">
                  <span className="story-key-ring" />
                  <span className="story-key-shaft" />
                  <span className="story-key-teeth" />
                </span>
              </span>

              <span className="story-lock-message">
                You need to obtain a key
                <br />
                to unlock this story.
              </span>

              <span className="story-lock-hint">Tap to close</span>
            </span>
          </button>
        )}
      </div>
    </div>
  );
}
