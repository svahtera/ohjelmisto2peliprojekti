# Project TODOs & Concerns (Frontend ↔ Backend Integration)

This document summarizes the current gaps, bugs, contract mismatches, and concrete TODOs across the backend (`app.py`, `peliprojekti.py`, `roomdat.json`) and frontend (`static/`). Use this to align with your team before implementing the API glue layer.

---

## 1. Concerns & Decisions to Bring Up With the Team


### Gameplay & Logic Bugs in `app.py` (Compared to `peliprojekti.py`)

1. **Room lock bug when retreating (`app.py` lines 171–178):**
   - In `peliprojekti.py`, entering `Suo` or `Luola` without the required item only kills you if you move to a room that shares the same `ReqItem` (e.g. `Suo` → `Maja`, or `Luola` → `Syvä luola`). You can safely retreat back to `Tori` or `Mäki`.
   - In `app.py`, **any** move out of `Suo` or `Luola` without `ReqItem` in `usedItems` sets `bGameOver = True`, meaning you die even if you try to go back.
2. **Placeholder message on normal moves (`app.py` lines 148 & 167–168, 181–184):**
   - `message` defaults to `"Tässä ei ole vielä mitään"`, and moving when `ReqItem == ""` or leaving `Syvä luola` never updates `message` — so valid moves return `"Tässä ei ole vielä mitään"`.
3. **Scoring & win thresholds differ (`app.py` vs `peliprojekti.py`):**
   - `peliprojekti.py` doubles the score on `bWin` (`iScore * 2`) and uses `>= 60` / `>= 30` for win messages.
   - `app.py` does **not** double the score and uses `>= 30` / `>= 15`. Confirm which rule is final.
4. **Missing `SuccDesc` and treasure `hints` in `view(state)`:**
   - `app.py` reads `room.get("hints", [])`, which doesn't exist in `roomdat.json`.
   - `app.py` never switches `Desc` to `SuccDesc` when a room's puzzle is solved, nor generates the `"Kruunu"` / `"Valtikka"` hint lines from `peliprojekti.py`.
5. **Actions allowed after game end:**
   - `app.py` currently lets a client keep calling `move`, `take`, `use`, or `return` even when `bGameOver` or `bWin` is already `True`.
6. **Security / trust note:**
   - Because `state` lives in the browser (`localStorage`), a user can edit their own JSON before calling `POST /api/score`. Fine for a school project if the team accepts it (as noted in `jonatanplan.md`), just be aware of it.
   - In JS, always use `textContent` (never `innerHTML`) for player names and messages to avoid XSS.

---

## 2. Backend TODOs (`app.py` & Data Files)

### Validation & Error Handling (High Priority)

- [ ] Add a `validate_new_game(data)` helper for `POST /api/game/new`:
  - Check JSON body exists (return `400` with `{"error": "..."}` if missing/malformed).
  - Remove the duplicate `request.get_json()` call on line 95.
  - Validate `name`: non-empty string after `.strip()`.
  - Validate `age`: strict `type(age) is int` (so booleans don't pass) and `age >= 12` (matching `peliprojekti.py`).
  - Validate `bones`: strict `type(bones) is bool`.
- [ ] Add a `validate_state(state)` helper for `POST /api/game/action` (and future `/api/score`):
  - Verify all required keys exist (`sName`, `iAge`, `bBones`, `location`, `inventory`, `usedItems`, `remainItems`, `bGameOver`, `bWin`) with valid types.
  - Verify `state["location"]` exists in `roomdat.json` (prevents `UnboundLocalError` / 500 crash).
  - Verify `remainItems` keys/values and `action` name are valid; return `400` on invalid state (needed for corrupted save detection on load).

### Game Mechanics & `view` Fixes

- [ ] Update `view(state)` and `new_game()` to ensure consistent fields:
  - `new_game()`: call `view(state)` instead of building a partial dict so `dest` and `roomItems` are included on game start (`view(state)` already returns `dest` and `roomItems`).
  - `description`: return `SuccDesc` when the room's `ReqItem` (or `"Miekka"` in `"Syvä luola"`) is in `usedItems` and `SuccDesc` exists.
  - `hints`: return the `"Kruunu"` / `"Valtikka"` hint lines when those items are still in the current room.
- [ ] Fix `move` lock check so retreating from `Suo` or `Luola` to a room without the same `ReqItem` doesn't kill the player (match `peliprojekti.py`).
- [ ] Fix `move` default `message` (empty string `""` or `"Siirryit paikkaan ..."` instead of `"Tässä ei ole vielä mitään"`).
- [ ] Normalize player input (`" ".join(val.split()).casefold()`) for `move`, `take`, and `use` while storing canonical names from `roomdat.json`.
- [ ] Block gameplay actions (`move`, `take`, `use`, `return`) when `bGameOver` or `bWin` is `True` (still allow `look`).
- [ ] Confirm and align score doubling on win (`bWin`) between `app.py` and `peliprojekti.py`.

### Leaderboard & Cleanup

- [ ] Create `leaderboard.json` starting as `[]` outside `/static`.
- [ ] Implement `GET /api/leaderboard` to return the stored leaderboard list.
- [ ] Implement `POST /api/score`:
  - Validate `state`, require `bWin == True`, recompute score server-side, append entry, sort descending, keep top 10, write with a `threading.Lock`, and return the updated list.
- [ ] Remove/archive `peliprojekti.py` and old CLI `./save/*.json` files once all terminal-game rules are verified in `app.py` (keep `requirements.txt` updated if adding `pytest`).

---

## 3. Frontend TODOs (`static/`)

### HTML Updates

- [ ] **`static/index.html`:**
  - Replace the `<a href="peli.html">Aloita peli</a>` link with a real `<button type="submit">Aloita peli</button>` (handled via JS).
  - Change age input to `type="number"` (`min="12"` optional, still validate on server).
  - Add an error message container (e.g. `<p id="errorMessage"></p>`) for validation / invalid-save errors.
  - Decide whether to link to `leaderboard.html` or embed the leaderboard table on `index.html`.
- [ ] **`static/peli.html`:**
  - Add `<script src="/static/js/app.js"></script>` in `<head>` (currently missing!).
  - Add IDs/hooks for JS to target: room title, room description, hints area, message area, points display, destination buttons container, room items / `Kerää` UI (either clickable item buttons or text input + button), inventory buttons container, `Palauta` button (hidden unless `view.can_return`), `Tallenna` button, and a Game Over / Win panel (`Lähetä pisteet` + play again link).
  - Fix `<html lang="en">` → `lang="fi"` if keeping everything Finnish.
- [ ] **`static/leaderboard.html`:**
  - Replace the 25 hardcoded `<tr>` rows with a `<tbody id="leaderboardBody">` populated dynamically by JS.
  - Align column headers with the API fields (`Nimi`, `Pisteet`, `Päivämäärä` / `Completion date`).

### JavaScript API & Helper Layer (`static/js/app.js`)

- [ ] **HTTP helper (`apiRequest`):**
  - Wrap `fetch()` with `Content-Type: application/json`, check `response.ok`, parse JSON, and distinguish `400` validation errors (`data.error`) from network/500 errors.
  - Endpoint wrappers: `newGame()`, `sendAction()`, `getLeaderboard()`, `submitScore()`.
- [ ] **State & `localStorage` helpers:**
  - `saveState(state)`, `loadState()`, `clearState()` using `localStorage` (`"gameState"`).
- [ ] **Page initialization & controllers:**
  - Detect current page on `DOMContentLoaded` (`index.html`, `peli.html`, `leaderboard.html`).
  - **`index.html` flow:** Submit form → `POST /api/game/new` → save `data.state` → redirect to `/peli.html`. Also show `?error=invalid-save` errors via `textContent`.
  - **`peli.html` flow:** On load, read `state` from `localStorage` (redirect to `/` if missing) → send `"look"` action → render view. Lock/disable action buttons while a request is pending.
  - **`leaderboard.html` flow:** On load, fetch `GET /api/leaderboard` and build rows with `document.createElement` + `textContent`.
- [ ] **Save / Load file helpers:**
  - **Save:** Export `state` as a `.json` download via `Blob` + `URL.createObjectURL` (and revoke URL after).
  - **Load (`#fileSelector`):** Read file with `FileReader` / `.text()`, parse JSON, check basic keys exist, store in `localStorage`, redirect to `/peli.html`. If `look` returns `400`, clear `localStorage` and redirect back to `/?error=invalid-save` (do **not** wipe save on network/500 error).
- [ ] **UI Rendering helper (`renderGame(data)`):**
  - Update room name, description, hints, points, destination buttons, room item pickup buttons/controls, inventory `Käytä` buttons, `Palauta` button visibility, and clear/replace message on every response.
  - Handle `bGameOver` / `bWin`: disable gameplay buttons, display `gameEndInfo.message`, and show `Lähetä pisteet` button on win.

---

## 4. Suggested Order of Work (What You Can Start Immediately)

1. **Backend cleanup (can be done right now in `app.py`):**
   - Fix the `Suo`/`Luola` retreat bug and default `move` message.
   - Make `new_game()` use `view(state)` (so `dest` and `roomItems` are present initially) and add `SuccDesc` + `hints` to `view(state)`.
   - Add `validate_new_game` and `validate_state` helpers (400 errors).
2. **First end-to-end JS connection (`app.js` + `index.html` + `peli.html`):**
   - Build `apiRequest` + `localStorage` helpers in `static/js/app.js`.
   - Hook up `index.html` start form → `/api/game/new` → redirect to `/peli.html` → `"look"` → render room & destination buttons.
3. **Actions (`move`, `take`, `use`, `return`) & Save/Load.**
4. **Leaderboard endpoints + `leaderboard.html` wiring + end-to-end testing.**
