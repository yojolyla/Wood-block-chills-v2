import { useEffect, useState } from "react";
import keyShopImage from "../assets/Key_shop.PNG";

type Props = {
  onBack: () => void;
};

const BLOSSOM_KEY = "wbc-wallet-blossom-keys";
const LUNA_KEY = "wbc-wallet-luna-keys";
const FRAGMENT_KEY = "wbc-wallet-fragments";

function readCount(key: string) {
  const n = Number(localStorage.getItem(key));
  return Number.isFinite(n) && n >= 0 ? Math.floor(n) : 0;
}

export default function KeyShop({ onBack }: Props) {
  const [blossomKeys, setBlossomKeys] = useState(() => readCount(BLOSSOM_KEY));
  const [lunaKeys, setLunaKeys] = useState(() => readCount(LUNA_KEY));
  const [fragments, setFragments] = useState(() => readCount(FRAGMENT_KEY));

  useEffect(() => localStorage.setItem(BLOSSOM_KEY, String(blossomKeys)), [blossomKeys]);
  useEffect(() => localStorage.setItem(LUNA_KEY, String(lunaKeys)), [lunaKeys]);
  useEffect(() => localStorage.setItem(FRAGMENT_KEY, String(fragments)), [fragments]);

  const testPurchase = (kind: "blossom" | "luna" | "fragments") => {
    if (!import.meta.env.DEV) return;
    if (kind === "blossom") setBlossomKeys((v) => v + 1);
    if (kind === "luna") setLunaKeys((v) => v + 3); // WBC_KEY_ECONOMY_V2: 1 Luna purchase = 3 unlock credits
    if (kind === "fragments") setFragments((v) => v + 3);
  };

  const forgeBlossomKey = () => {
    if (fragments < 5) return;
    setFragments((v) => v - 5);
    setBlossomKeys((v) => v + 1);
  };

  return (
    <div className="key-shop-screen">
      <div className="key-shop-wrap">
        <img src={keyShopImage} alt="Key Shop" className="key-shop-image" draggable={false} />

        <button type="button" className="key-shop-hotspot key-shop-back" aria-label="Back to Story Library" onClick={onBack} />
        <button type="button" className="key-shop-hotspot key-shop-buy-blossom" aria-label="Buy Blossom Key" onClick={() => testPurchase("blossom")} />
        <button type="button" className="key-shop-hotspot key-shop-buy-luna" aria-label="Buy Luna Key" onClick={() => testPurchase("luna")} />
        <button type="button" className="key-shop-hotspot key-shop-buy-fragments" aria-label="Buy 3 Key Fragments" onClick={() => testPurchase("fragments")} />

        <div className="key-shop-count key-shop-count-blossom">{blossomKeys}</div>
        <div className="key-shop-count key-shop-count-luna">{lunaKeys}</div>
        <div className="key-shop-count key-shop-count-fragments">{fragments}</div>
        <div className="key-shop-count key-shop-count-progress">{fragments} / 5</div>

        <button
          type="button"
          className="key-shop-forge-button"
          disabled={fragments < 5}
          onClick={forgeBlossomKey}
        >
          {fragments >= 5 ? "FORGE BLOSSOM KEY" : `${5 - fragments} MORE TO FORGE`}
        </button>

        {import.meta.env.DEV && <div className="key-shop-dev-note">DEV purchase simulation</div>}
      </div>
    </div>
  );
}
