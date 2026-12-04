# Project TODOs (Frontend ↔ Backend Integration)

Current status compared directly against `app.py`, `roomdat.json`, `peliprojekti.py`, and `static/`.

---

## 1. Backend TODOs (`app.py` & `roomdat.json`)
### Remaining: Leaderboard & Cleanup
- [ ] **Create `leaderboard.json`** starting as `[]` outside `static/`.
- [ ] **Implement `GET /api/leaderboard`** to return the stored leaderboard list.
- [ ] **Implement `POST /api/score`:**
  - Validate `state`, require `bWin == True`, recompute score server-side, append entry, sort descending, keep top 10, write with a `threading.Lock`, and return the updated list.
- [ ] **Clean up `peliprojekti.py`** once all rules are verified in `app.py` (keep `requirements.txt` updated if adding `pytest`).

---

## 2. Frontend TODOs (`static/`)

*(Nothing in `static/index.html`, `static/peli.html`, `static/leaderboard.html`, or `static/js/app.js` is wired to the API yet — `static/js/app.js` is currently empty.)*

### HTML Updates
- [ ] **`static/index.html`:**
  - Replace `<a href="peli.html">Aloita peli</a>` (line 32) with `<button type="submit">Aloita peli</button>` handled via JS.
  - Change `#age` input from `type="text"` to `type="number"` (`min="12"` optional; still validate on server).
  - Add an error message container (e.g. `<p id="errorMessage"></p>`) for validation / `?error=invalid-save` errors.
  - Decide whether to link to `leaderboard.html` or embed the leaderboard on `index.html`.
- [ ] **`static/peli.html`:**
  - Add `<script src="/static/js/app.js"></script>` in `<head>` (currently missing).
  - Add IDs/hooks for JS: room title, room description, hints area, message area, points display, destination buttons container, room items / `Kerää` controls, inventory buttons container, `Palauta` button (hidden unless `view.can_return`), `Tallenna` button, and a Game Over / Win panel (`Lähetä pisteet` + play again link).
  - Fix `<html lang="en">` → `lang="fi"` to match `index.html`.
- [ ] **`static/leaderboard.html`:**
  - Replace the 25 hardcoded `<tr>` rows with `<tbody id="leaderboardBody">` populated dynamically by JS.
  - Align column headers with API fields (`Nimi`, `Pisteet`, `Päivämäärä` / `Completion date`).

### JavaScript Layer (`static/js/app.js`)
- [ ] **HTTP helper (`apiRequest`) & endpoint wrappers:**
  - Wrap `fetch()` with `Content-Type: application/json`, check `response.ok`, parse JSON, and distinguish `400` (`data.error`) from network/500 errors.
  - Wrappers: `newGame()`, `sendAction()`, `getLeaderboard()`, `submitScore()`.
- [ ] **`localStorage` state helpers:**
  - `saveState(state)`, `loadState()`, `clearState()` using key `"gameState"`.
- [ ] **Page controllers on `DOMContentLoaded`:**
  - **`index.html`:** Submit form → `POST /api/game/new` → `saveState(data.state)` → redirect to `/peli.html`. Render `?error=invalid-save` using `textContent` (never `innerHTML`).
  - **`peli.html`:** Read `state` from `localStorage` (redirect to `/` if missing) → send `"look"` → render view. Disable action buttons while a request is in flight.
  - **`leaderboard.html`:** Fetch `GET /api/leaderboard` and render rows with `document.createElement` + `textContent`.
- [ ] **Save / Load file helpers:**
  - **Save:** Export `state` as `.json` via `Blob` + `URL.createObjectURL` (and revoke URL after).
  - **Load (`#fileSelector`):** Parse JSON file, verify basic keys exist, store in `localStorage`, redirect to `/peli.html`. On `look` returning `400`, clear `localStorage` and redirect to `/?error=invalid-save` (do **not** wipe save on network/500 errors).
- [ ] **UI renderer (`renderGame(data)`):**
  - Update room name, description, hints, points, destination buttons, room item pickup controls, inventory `Käytä` buttons, `Palauta` visibility, and `message` on every response.
  - On `bGameOver` / `bWin`: disable gameplay buttons, show `gameEndInfo.message`, and show `Lähetä pisteet` button on win.

---

## 3. Suggested Order of Work

1. **Finish remaining `app.py` & `roomdat.json` fixes:**
   - Make `new_game()` call `view(state)` (fix missing `dest` and `roomItems` on start).
   - Fix `hints` + `Maja` / `Syvä luola` `SuccDesc` treasure text.
   - Add `validate_new_game` (and remove duplicate `request.get_json()` on line 105) + `validate_state`.
2. **First end-to-end JS connection (`app.js` + `index.html` + `peli.html`):**
   - Build `apiRequest` + `localStorage` helpers in `static/js/app.js`.
   - Hook up `index.html` start form → `/api/game/new` → `/peli.html` → `"look"` → render room & destination buttons.
3. **Actions (`move`, `take`, `use`, `return`) & Save/Load.**
4. **Leaderboard endpoints (`GET /api/leaderboard`, `POST /api/score`, `leaderboard.json`) + `leaderboard.html` wiring + end-to-end testing.**
