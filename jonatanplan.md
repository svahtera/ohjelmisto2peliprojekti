# Group project: how to start

Your architecture is already defined. The best way to start is to build **one small end-to-end path first**:

> Open the start page → create a game → save its state in the browser → open the game page → ask Flask for the current room.

Once that works, add `take`, `move`, `use`, saving and the leaderboard.

---

## 1. Agree on responsibilities

| Person | First responsibility |
|---|---|
| **Samuli** | Convert the existing terminal game into backend functions and define the scoring rules. |
| **Jonatan + Nikolaos** | Implement API requests, responses, `localStorage`, save/load and error handling. |
| **Nikolaos + Alex** | Build `index.html`, `peli.html` and CSS. |
| **Everyone** | Agree on the API contract, test the complete game and review changes. |

Because Nikolaos works on two areas, agree which files each person edits before starting. For example, Samuli can own `game.py`, Jonatan and Nikolaos can own the JavaScript, and Alex can own most HTML/CSS.

**First team meeting:** open the existing game code together and identify where it currently handles movement, items, room locks, scoring and game endings. The exact scoring rules and existing room data are not included here, so copy those rules from the existing code rather than inventing new ones.

---

## 2. Create the project structure

A simple starting structure:

```text
game-project/
├── app.py                  # Flask routes and leaderboard
├── game.py                 # Game mechanics and view construction
├── roomdat.json            # Existing default room data
├── leaderboard.json        # Starts as []
├── requirements.txt
├── .gitignore
├── static/
│   ├── index.html
│   ├── peli.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       ├── index.js
│       └── peli.js
└── tests/
    ├── test_game.py
    └── test_api.py
```

Keep `roomdat.json` and `leaderboard.json` **outside** the publicly served `static` folder.

Put this in `leaderboard.json`:

```json
[]
```

Put at least this in `.gitignore`:

```gitignore
.venv/
__pycache__/
.pytest_cache/
```

Create a shared Git repository. Each person should work in a branch and open a pull request when a task is ready for review.

---

## 3. Set up Flask and serve the pages

Each person runs these commands from the project folder.

**macOS/Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install Flask pytest
python -m pip freeze > requirements.txt
```

**Windows PowerShell:**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install Flask pytest
python -m pip freeze > requirements.txt
```

The team only needs to commit `requirements.txt` once; the other members can install from it with:

```bash
python -m pip install -r requirements.txt
```

Flask recommends using a virtual environment for project dependencies. [[1]](https://flask.palletsprojects.com/en/stable/installation/)

### First version of `app.py`

```python
from flask import Flask

app = Flask(__name__)


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/peli.html")
def game_page():
    return app.send_static_file("peli.html")
```

Create simple placeholder HTML files in `static/`, then run:

```bash
python -m flask --app app run --debug
```

Open:

```text
http://localhost:5000
```

The two pages should now load through Flask. **The API does not exist yet**; add it in the next steps. Flask's development server is appropriate for local development, not production deployment. [[2]](https://flask.palletsprojects.com/en/stable/server/)

---

## 4. Agree on the API before splitting the work

Use the route names and fields from the project description exactly:

| Route | Request | Successful response |
|---|---|---|
| `POST /api/game/new` | `{name, age, bones}` | `{state, message, view}` |
| `POST /api/game/action` | `{state, action, params}` | `{state, message, view}` |
| `GET /api/leaderboard` | No body | List of leaderboard entries |
| `POST /api/score` | `{state}` | Updated leaderboard list |

**Agree on errors too.** For example:

```json
{"error": "Virheellinen tallennus"}
```

- Invalid input or invalid state: return **400** with a JSON error.
- A valid game action that cannot succeed, such as trying to take an absent item: return **200**, unchanged state, and a game message.
- For `look` and `return`, send `"params": {}`.
- Return `message` even when it is an empty string.

Flask can return dictionaries as JSON responses, and JSON requests should use the `Content-Type: application/json` header. [[3]](https://flask.palletsprojects.com/en/stable/patterns/javascript/)

### Important validation details

Validate on the **server**, even if the browser also checks the form. Client-side validation can be bypassed. [[4]](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)

For `/api/game/new`, check:

- `name`: non-empty string after trimming.
- `age`: an actual integer and at least 12.
- `bones`: an actual boolean.

In Python, use `type(age) is int` for this strict check: `isinstance(True, int)` would also pass because `bool` is a subclass of `int`. [[5]](https://docs.python.org/3/library/stdtypes.html)

Also validate incoming state on both `/api/game/action` and `/api/score`: required keys, types, known room and item names, valid `remainItems` entries and supported actions. Reject malformed states with 400 rather than letting them crash the server.

---

## 5. Build the first playable connection

### Samuli: create a fresh state

Add a function to `game.py` that creates a **new dictionary with new lists every time**:

```python
def new_game(name, age, bones):
    return {
        "sName": name,
        "iAge": age,
        "bBones": bones,
        "location": "Tori",
        "inventory": [],
        "usedItems": [],
        "remainItems": [],
        "bGameOver": False,
        "bWin": False,
    }
```

Add the `/api/game/new` route in `app.py`:

1. Read and validate the JSON request.
2. Call `new_game(...)`.
3. Build the initial `view` from Tori.
4. Return `{state, message, view}`.

Do **not** save the active state on the server.

### Jonatan + Nikolaos: connect the form

In `index.js`:

1. Read the name, age and bones selection.
2. Convert the form age to a number and bones to a real `true` or `false`.
3. Send `POST /api/game/new`.
4. Check the HTTP status.
5. Save the returned `state` in `localStorage`.
6. Navigate to `/peli.html`.

Example request:

```javascript
const response = await fetch("/api/game/new", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ name, age, bones })
});

const data = await response.json();

if (!response.ok) {
  // Display data.error using textContent.
  return;
}

localStorage.setItem("gameState", JSON.stringify(data.state));
window.location.href = "/peli.html";
```

`fetch()` does not automatically reject just because the server returns a 400 or 500, so check `response.ok`. Also handle network errors with `try...catch`. [[6]](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch)

### `peli.html` startup

On opening or refreshing the page:

1. Read and parse `gameState` from `localStorage`.
2. If there is no state, go back to `/`.
3. Send the state to `/api/game/action` with action `look` and empty params.
4. Display the returned view.

`localStorage` stores strings and is scoped to the page's origin. Keep both pages on `http://localhost:5000`. [[7]](https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage)

**First milestone is complete when:** a player can enter their information, start a game and see the Tori description after the `look` request.

---

## 6. Convert the game mechanics

Samuli should move the existing rules from the terminal game into functions such as:

```python
def move(state, rooms, destination):
    ...

def take(state, rooms, item):
    ...

def use(state, rooms, item):
    ...

def return_to_kartano(state, rooms):
    ...

def calculate_score(state):
    ...

def build_view(state, rooms):
    ...
```

`return` is a Python keyword, so use a function name such as `return_to_kartano`; the **API action** remains `"return"`.

The functions should:

- Receive the state and the request's room copy.
- Change the state or room copy when appropriate.
- Return messages instead of using `print()`.
- Never call `input()` or `exit()`.
- Not depend on a global player or global win flag.
- Store only the room **name** in `state["location"]`.

Remove the old terminal interface after the mechanics have been transferred and tested.

### Reconstruct rooms for every action

Load the original room data using UTF-8 and a path based on the Python file's location. Treat it as **read-only defaults**.

For every action request:

1. Validate the submitted state.
2. Make `rooms = copy.deepcopy(roomData)`.
3. Apply each validated `remainItems` override to its matching room in `rooms`.
4. Find the current room using `state["location"]`.
5. Run the action on the state and copied rooms.
6. Rebuild `remainItems` using only rooms whose item lists differ from the defaults.
7. Build the view and return the response.

A deep copy also copies nested lists, so removing an item from the request's copy does not remove it from the shared defaults. [[8]](https://docs.python.org/3/library/copy.html)

### Matching names

For `move`, `take` and `use`, normalize the player's input for matching:

```python
def normalize(value):
    return " ".join(value.split()).casefold()
```

Compare normalized names, but put the **original canonical name from the room data or inventory** into the state. Do not rely on `capitalize()`, because it can change the rest of an item's spelling.

### Rules to transfer and test

- `look`: changes nothing; returns the current view.
- `move`: updates `location`; without bones, attempting to walk ends the game.
- `take`: moves an available item from the current room to inventory.
- `use`: accepts an item name, not a numbered menu choice.
- `return`: works only in Kartano and wins the game.
- `view`: applies the specified description, hint, point and `can_return` rules.
- Score: use the existing game's formula, including doubling after a win.

---

## 7. Build the game page

Alex and Nikolaos can create the layout while the API work is in progress.

### `index.html`

- Name, age and bones form.
- Start button.
- Load-save file input.
- Error/message area.
- Top-10 leaderboard table.

### `peli.html`

- Room name, description and hints.
- Current points.
- Message area.
- Text input and button for **Liiku**.
- Text input and button for **Kerää**.
- Inventory with one **Käytä** button per item.
- **Palauta**, visible only when `view.can_return` is true.
- **Tallenna** button.
- Game-over panel and **Lähetä pisteet** button for a win.

In JavaScript:

1. Keep the current state in a variable and in `localStorage`.
2. Send `{state, action, params}` for each action.
3. Replace the variable and stored state with the response state.
4. Replace the description, hints, inventory, points and message.
5. **Always replace or clear the message**, including when `message` is `""`.
6. Disable game-action controls while a request is in progress, and after game over. Keep score submission available for a win.

Use `textContent` for all names, descriptions and messages. For inventory buttons and table rows, use `document.createElement()` and append elements: **never `innerHTML`**. MDN warns that `innerHTML` handles raw HTML and can be susceptible to XSS when used for text. [[9]](https://developer.mozilla.org/en-US/docs/Web/API/Node/textContent)

---

## 8. Add save and load

### Save

In `peli.js`:

1. Convert the current state with `JSON.stringify`.
2. Create a JSON `Blob`.
3. Create a temporary object URL and download the file.
4. Release the object URL afterward.

No server call is needed. Blob URLs can be used for locally generated downloads. [[10]](https://developer.mozilla.org/en-US/docs/Web/URI/Reference/Schemes/blob)

### Load

In `index.js`:

1. Read the selected file as text.
2. Parse it as JSON.
3. Check that the main state keys exist.
4. Store it in `localStorage` and open `/peli.html`.
5. The game page immediately sends `look`; Flask performs full validation.

If parsing fails, required keys are missing, or the `look` response is **400**, remove the invalid stored state, return to `/`, and show **"Virheellinen tallennus"**. A simple way to preserve the message across navigation is to redirect to `/?error=invalid-save` and have `index.js` display it.

If the server is unavailable or returns a server error, show a connection/server error instead; do not automatically discard the save.

---

## 9. Add the leaderboard

In `app.py`:

### `GET /api/leaderboard`

- Read `leaderboard.json`.
- Return the stored list.

### `POST /api/score`

1. Validate `{state}`.
2. Reject a state where `bWin` is not true.
3. Recalculate the score with the backend scoring function.
4. Add `{name, score, date}`.
5. Sort by score, keep the top 10, write the JSON file and return the list.

Agree on a date format and tie-breaking rule as a team. For a single Flask process, protect the whole read–update–write operation with a lock so two simultaneous submissions do not overwrite each other. Multiple server processes need a lock shared across processes.

**Security limitation:** because the browser supplies the whole state, someone can edit the state or construct a request claiming a win. Recalculating the score from that state does **not** prove the game was played honestly. This is acceptable only if the team accepts it for the project; a trustworthy leaderboard would require an authoritative server-side game record or another server-verifiable approach. [[4]](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)

---

## 10. Test before calling it finished

Use Flask's test client for API tests; it can send JSON and inspect JSON responses without starting a live server. [[11]](https://flask.palletsprojects.com/en/stable/testing/)

### Minimum test checklist

**New game**
- Age 11, string age and non-boolean `bones` are rejected.
- Valid player starts in Tori with fresh empty lists.
- Two new games do not share lists.

**Actions**
- Taking Miekka updates inventory and `remainItems`.
- Another fresh player still finds the default Miekka.
- `look` leaves the state unchanged.
- Case and extra spaces are accepted in item and destination names.
- Invalid room/state returns 400.
- A player without bones loses on a move attempt.
- Room locks, item use and scoring match the original game.
- Actions cannot continue after game over; `look` still works for display.

**Browser**
- Refresh restores the room view.
- Save and load restore the same game.
- Invalid save shows the Finnish error.
- A network failure does not silently delete the save.
- Empty messages clear the previous message.
- Names and messages are rendered as text.

**Leaderboard**
- Non-winning state is rejected.
- A winning score is calculated by Flask.
- More than 10 submissions leave only the top 10.
- Entries remain after restarting Flask.

### Suggested order

1. Flask serves both pages.
2. New game → `localStorage` → `look`.
3. `take` and isolated room copies.
4. `move`, locks and `use`.
5. Scoring and game over.
6. Save/load.
7. Leaderboard.
8. Tests, styling and cleanup.

---

## Sources

1. Flask: Installation – https://flask.palletsprojects.com/en/stable/installation/
2. Flask: Development Server – https://flask.palletsprojects.com/en/stable/server/
3. Flask: JavaScript, fetch, and JSON – https://flask.palletsprojects.com/en/stable/patterns/javascript/
4. OWASP: Input Validation Cheat Sheet – https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html
5. Python: Built-in Types – https://docs.python.org/3/library/stdtypes.html
6. MDN: Using the Fetch API – https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch
7. MDN: Window.localStorage – https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage
8. Python: copy — Shallow and deep copy operations – https://docs.python.org/3/library/copy.html
9. MDN: Node.textContent – https://developer.mozilla.org/en-US/docs/Web/API/Node/textContent
10. MDN: blob: URLs – https://developer.mozilla.org/en-US/docs/Web/URI/Reference/Schemes/blob
11. Flask: Testing Flask Applications – https://flask.palletsprojects.com/en/stable/testing/
