# Project TODOs (Frontend ↔ Backend Integration)

Only work that is still left. Done items are removed.
JS work happens on the `integration` branch (`static/js/app.js`).

---

## 1. Backend TODOs (`app.py` & `roomdat.json`)
- [ ] **`validate_state(state)`:** check the state from the browser (keys, types, real room name) and return `400` instead of crashing with `500`. Use it in `/api/game/action` and `/api/game/score`.
- [ ] **Remove hints:** `hints` in `view()` is always `[]`; remove it if hints are dropped.
- [ ] **Clean up `VANHAprojekti.py`** (old terminal version) once all rules are verified in `app.py`.
- [ ] **Reset `leaderboard.json` to `[]`** before hand-in (it has test rows).

---

## 2. HTML TODOs (`static/`)

- [ ] **`static/index.html`:**
  - Add `<p id="errorMessage"></p>` under the form (JS shows validation / save-file errors there; without it the error handler crashes).
  - Link to `leaderboard.html`.
- [ ] **`static/peli.html`** (JS needs these ids, otherwise the buttons crash):
  - `id="destButtons"` on the box for place buttons (now `.room-buttons`), empty inside (JS makes the buttons).
  - `id="roomItems"` on the box for `Kerää` buttons, empty inside.
  - `id="inventory"` on the bag box (now `.items`), empty inside.
  - `<button id="returnButton">Palauta</button>`, `<button id="saveButton">Tallenna</button>`, `<div id="endPanel"></div>`.
  - `lang="en"` → `lang="fi"`.
- [ ] **`static/leaderboard.html`:**
  - Replace the hardcoded `<tr>` rows with an empty `<tbody id="leaderboardBody">`.
  - Headers: `Nimi`, `Pisteet`, `Päivämäärä`.

---

## 3. JavaScript TODOs (`static/js/app.js`, branch `integration`)

- [ ] **Buttons off while waiting** for the server (in progress).
- [ ] **Game end:** on `gameEndInfo`, remove play buttons, show the end message in `#endPanel`, `Lähetä pisteet` on win (→ `submitScore` → leaderboard), `Pelaa uudelleen` → start page.
- [ ] **Save / Load file:**
  - **Save:** `Tallenna` downloads `state` as a `.json` file.
  - **Load (`#fileSelector`):** parse the file, check basic keys, store in `localStorage`, go to `/peli.html`.
  - On `look` returning `400`: clear `localStorage` and go to `/?error=invalid-save` (keep the save on network/500 errors). Start page shows the error.
- [ ] **`leaderboard.html`:** fill rows from `GET /api/leaderboard` (empty list → "Ei vielä tuloksia").

---

## 4. Order of Work

1. HTML ids in `peli.html` + `#errorMessage` (blocks testing the JS in the real pages).
2. JS: buttons off while waiting → game end → save/load → leaderboard page.
3. Backend: `validate_state`, remove hints.
4. End-to-end test (win, loss, save/load, leaderboard), reset `leaderboard.json`, PR `integration` → `master`.
