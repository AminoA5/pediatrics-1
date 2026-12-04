# Pediatrics 1 study portal

A static site: `index.html` is the lecture library, and each lecture is its own page.

## Add a lecture
1. Put the lecture data in `src/<name>.js` (same format as `src/gastroenteritis.js`).
2. Add an entry to `src/lectures.json` with `id`, `file`, `n`, `t`, `d`, `src`.
3. Run `python3 build.py`. It regenerates the lecture pages and `index.html`.
4. Put any audio in `audio/`.
5. Commit and push. GitHub Pages (if enabled) or the artifact republish updates the site.
