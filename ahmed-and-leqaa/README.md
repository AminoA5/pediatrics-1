# Ahmed & Leqaa · أحمد ولقاء

A little love website: an opening screen with the song, a hero, a timeline, a photo gallery,
flip cards, small surprises, an envelope with a letter, and a finale.

Plain HTML + CSS + JavaScript. **No build step, no libraries, no external requests** (fonts and
music are inside the folder). It works by double-clicking `index.html`, and it can be hosted anywhere.

```
ahmed-and-leqaa/
├── index.html          page structure (you rarely need to touch it)
├── css/                style.css (design), fonts.css
├── js/
│   ├── data.js         ← ALL the words, photos, captions, letter. Edit this one.
│   ├── app.js          interactions
│   └── fx.js           butterflies, hearts, glow, click hearts
├── photos/             full-size images  ·  photos/thumbs/ = grid versions  ·  og.jpg = link preview
├── audio/sway.m4a      the song
├── fonts/              self-hosted fonts
└── tools/add-photos.py helper to add new photos
```

## Edit the words

Open **`js/data.js`**. Everything is plain text in clearly labelled blocks:

* `hero` – the title and Ahmed's message on the first screen
* `timeline` – the story moments. **Replace each `date: "Your date here"`** with real dates and
  tweak the text. Nothing in there is an invented fact; they're warm placeholders for you.
* `photos` – gallery captions
* `reasons` – the flip cards ("Things I love about you")
* `surprises` – replies for "Click if you love me" and the "Open My Heart" message
* `letter` – the English and Arabic letter. One string = one paragraph.
* `final` – the last message
* `startDate: ""` – put a date like `"2024-02-14"` and a live "days of loving you" counter appears
  in the finale. Leave it empty to hide it.

Type `♥` anywhere and it becomes a little heart. Wrap a word in `<em>…</em>` for the rose italic.

**Tip:** open `index.html?edit` to see every placeholder highlighted with a dotted outline.

## Add or replace photos

1. `pip install pillow` (once).
2. From this folder run:
   ```
   python3 tools/add-photos.py ~/Pictures/us/*.jpg
   ```
   It fixes phone rotation, makes a full-size and a small version of each photo, and prints
   one line per photo.
3. Paste those lines into `photos: [ … ]` in `js/data.js`, write a caption, and choose
   `shape: "round"`, `"arch"` or `"polaroid"`. `focus: "50% 30%"` decides what stays in view when
   the photo is cropped in the grid (x% y%; lower y = keep more of the top).
4. To remove a photo, delete its line. The order in the file is the order in the gallery and viewer.

To change which two photos appear on the first screen, set `hero.photoMain` / `hero.photoSecond`
to a photo `id`.

## Change the song

Replace `audio/sway.m4a` with another file of the same name (or change `song.src` in `data.js`).
`.m4a` / `.mp3` both work.

How the music behaves: the site tries to start it on arrival. Browsers (especially phones) usually
refuse until the first tap, so the opening screen then offers **Play Our Song ♥**; one tap starts
the song (with a gentle fade-in) and enters. There is also a small player (play/pause, volume,
mute) in the corner. On iPhones the volume slider is hidden because iOS doesn't allow websites to
change volume; mute still works.

## Put it online (so you can send Leqaa a link)

It's a static folder, so any static host works. Easiest options:

* **Netlify Drop** – go to app.netlify.com/drop and drag this whole folder in. You get a link in seconds.
* **GitHub Pages** – push the folder to a repository, then Settings → Pages.
* **Vercel / Cloudflare Pages** – import the folder, no build command, output directory = this folder.

After deploying, open `index.html` and change the `og:image` line to the full address of
`photos/og.jpg` (e.g. `https://your-site.netlify.app/photos/og.jpg`). That makes the link show a
photo preview in WhatsApp / iMessage. The page is marked `noindex` so search engines won't list it.

Run it locally: double-click `index.html`, or `python3 -m http.server` in this folder and open
http://localhost:8000.

## Good to know

* Respects "reduce motion" settings (calmer animation, fewer butterflies).
* Works with keyboard (Tab / Enter; ← → Esc in the photo viewer) and screen readers.
* Photos are optimized WebP (≈1.4 MB for 8 photos) and load lazily.
