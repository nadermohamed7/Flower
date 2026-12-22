# For Hana — Glowing Diamond-Art Lily Gift 🌸

A single-file, static web page (`index.html`) that opens like a gift: tap to open,
music fades in (optional), and a luminous 3D stargazer lily bouquet blooms out of
ethereal pink smoke — all rendered as thousands of sparkling diamond-art particles
with Three.js. No build step, no backend.

## The finale: the big faded “H”

At the end of the bloom animation, a **giant letter made of the same glowing
diamond-art particles** forms in the background behind the bouquet — deeply faded,
like a watermark of light. It is timed to the exact same reveal window as the
recipient's name (one shared finale clock in the code), so the finished flower,
the name **Hana**, and the big faded **H** all arrive together for the final frame.

The letter is personalised automatically: it uses the first letter of
`recipientName` (H for Hana), sampled from an elegant serif glyph and filled with
the same diamond points, rim glow, and colour gradient as the petals.

## Personalise it (10 seconds)

Everything lives in the `GIFT_CONFIG` object at the top of the script in
`index.html`:

```js
const GIFT_CONFIG = {
  recipientName: "Hana",
  subtitle: "A little gift, just for you",
  audioUrl: "./music.mp3",   // optional — silently ignored if the file is missing
  audioVolume: 0.55,
  rtl: false,                // true for Arabic names/messages

  showBigInitial: true,        // the big faded background letter
  bigInitialLetter: "",        // "" = first letter of recipientName
  bigInitialOpacity: 0.15,     // how faded it is (0.0–1.0)
  bigInitialHeight: 9.8,       // its size in the scene
  bigInitialZ: -4.2            // how far behind the bouquet it floats
};
```

Drop a `music.mp3` next to `index.html` if you'd like background music with the
perfect gift vibe (e.g. your favourite piano piece, royalty-free).

## Run / deploy

- **Preview locally:** serve the folder with any static server, e.g.
  `python3 -m http.server` or `npx serve`, then open the page and tap to open.
- **Share it:** drag the folder (`index.html` + optional `music.mp3`) onto
  Cloudflare Pages, Vercel, or Netlify — it's a plain static site.

## Experience & controls

- **Intro overlay** — a simple “Open” card (browsers require a tap before audio).
- **Bloom sequence** — smoke rushes in, five lilies fill and unfold in stagger
  (procedural recurved petals with midrib, throat glow, white rims, veins, speckles,
  caustic shimmer, and golden stamens), plus two closed buds and swaying greenery.
- **Finale (≈5s)** — the name fades in while the big faded “H” forms behind the flower.
- **Bottom-right buttons** — mute/unmute music and replay the whole animation.
- **Drag / pinch / scroll** to orbit and zoom around the bouquet.

## Python (Pygame) version

`gift_python.py` is a lightweight 2D version of the same gift — one front-facing
diamond-point lily with a bud, smoke and sparkles:

```bash
pip install pygame
python gift_python.py
```

Click **Open** to bloom, press `R` to replay, `M` for the mute label, `Esc` to quit.

Built with vanilla HTML/CSS/JS + Three.js (CDN import map). Works on phones and laptops.
