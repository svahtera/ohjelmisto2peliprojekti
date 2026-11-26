
- HTML, CSS and **vanilla JavaScript**.
- Python / **Flask** backend, HTTP/API communication.
- **Server-side data storage** as JSON. (top 10 leaderboard.)
- At least one clear **game mechanic** where the player's actions change the state. Here: items, room locks, scoring.

#### Miten peli tulee toimiimaan siis lyhyesti ja simppelisti selitettynä:

- Frontendissä (HTML sivussa siis) käyttäjä aloittaa pelin kirjoittamalla nimen, iän ja valitsee onko pelaajalla luita vai ei (tämä on siis osa pelin huumoria, ilman luita pelaaja häviää heti kun yrittää kävellä)
- Sen jälkeen backendin puoli (python) saa nämä informaatiot frontendistä API:n kautta. Frontend siis lähettää POST requestin flask backendiin, flask backend luo uuden pelin niin, että Flask luo uuden pelin palauttamalla JSON-objektin, jossa on pelaajadata. Palvelin ei tallenna sitä mihinkään. Tätä voidaan myös kutsua sanalla **state**. Se näyttää tältä:

`{`
  `"sName": "Nikolaos", "iAge": 19, "bBones": true,`
  `"location": "Tori",`
  `"inventory": [], "usedItems": [],`
  `"remainItems": [],`
  `"bGameOver": false, "bWin": false`
`}`

Tästä selvennän että "remainItems" toimii siis näin:

- It lists **only the rooms whose items differ from the defaults** in `roomdat.json`.
- A new game starts with `"remainItems": []`, because nothing has changed.
- A room that isn't listed uses its default items from `roomdat.json`.
- Jos käyttäjä ottaa vaikka miekan torilta. remainItems näyttää tältä:
```
- "remainItems": [ { "Name": "Tori", "Items": ["Lyhty"] } ]
```

Se siis kertoo että mitkä tavarat on huoneessa miekan poiston jälkeen. eli tässä tilanteessa lyhty.


- Takaisin aiheeseen, eli siis kun aloittaa uuden pelin niin:
  
1. `index.html` lähettää `{name, age, bones}` tiedot `POST /api/game/new`.
2. Backend katsoo tiedot ja sitten rakentaa uuden tuoreen saven/staten (eli siis TYHJÄ inventory, usedItems ja remainItems, ja location on aina tori sillä peli alkaa sieltä, bwin on false ja bgameover on false myös)
3. Selain tallentaa saven/staten `localStorage`:en ja avaa `peli.html`.

Peliä pelaessa näin:
1. Selain/frontend lähettää `{state, action, params}` tiedot `POST /api/game/action`.
2. API pyynnön jälkeen backend ajaa toiminnon annetuilla tiedoilla (action ja sen parametrit) ja sitten palauttaa uuden staten/saven frontendille API vastauksena
3. Selain korvaa localStorageen nykyisen staten uudella statella jonka saa backendistä.

POST /api/game/action take esimerkki:

`{`
  `"state": {`
    `"sName": "Nikolaos", "iAge": 19, "bBones": true,`
    `"location": "Tori",`
    `"inventory": [],`
    `"usedItems": [],`
    `"remainItems": [],`
    `"bGameOver": false, "bWin": false`
  `},`
  `"action": "take",`
  `"params": { "item": "miekka" }`
`}`

Response from server:

`{`
  `"state": {`
    `"sName": "Nikolaos", "iAge": 19, "bBones": true,`
    `"location": "Tori",`
    `"inventory": ["Miekka"],`
    `"usedItems": [],`
    `"remainItems": [ { "Name": "Tori", "Items": ["Lyhty"] } ],`
    `"bGameOver": false, "bWin": false`
  `},`
  `"message": "Keräät esineen Miekka.",`
  `"view": {`
	`"room": "Tori",`
    `"description": "{Insert tori description here}",`
    `"hints": [{Insert room hint here if there is one}],`
    `"points": 1,`
    `"can_return": false`
	`}`
`}`

POST /api/game/action esimerkki look actionilla, tämä siis lähettää view:n eli esim. huoneen description etc., ei muuta mitään mut lähettää pelin tietoja selaimelle.

view is built by the server for every response. room = the room's Name. description = the room's SuccDesc if it has one and its key item has been used (Miekka in Syvä luola, otherwise the room's ReqItem), else Desc. hints = the Kruunu and Valtikka lines while that item is still in the room (change this if you want them always shown). points = score so far, doubled after a win. can_return = true only in Kartano.

`{`
  `"state": {`
    `"sName": "Nikolaos", "iAge": 19, "bBones": true,`
    `"location": "Mäki",`
    `"inventory": ["Miekka"],`
    `"usedItems": ["Tulipommi"],`
    `"remainItems": [`
      `{ "Name": "Tori", "Items": ["Lyhty"] },`
      `{ "Name": "Alkemisti", "Items": [] }`
    `],`
    `"bGameOver": false, "bWin": false`
  `},`
  `"action": "look",`
  `"params": {}`
`}`

Response:

`{`
  `"state": {`
    `"sName": "Nikolaos", "iAge": 19, "bBones": true,`
    `"location": "Mäki",`
    `"inventory": ["Miekka"],`
    `"usedItems": ["Tulipommi"],`
    `"remainItems": [`
      `{ "Name": "Tori", "Items": ["Lyhty"] },`
      `{ "Name": "Alkemisti", "Items": [] }`
    `],`
    `"bGameOver": false, "bWin": false`
  `},`
  `"message": "",`
  `"view": {`
    `"room": "Mäki",`
    `"description": "Kuiva kivinen mäki torin tuntumassa. Kallionseinämässä on luola, johon paikalliset kertovat katoavan karjaa. Suo on lähellä.",`
    `"hints": [],`
    `"points": 11,`
    `"can_return": false`
  `}`
`}`

**Refresh or opening `peli.html`:** the browser reads `state` from `localStorage` and sends it with the `look` action, which changes nothing and just returns the view. If there's no stored state, go back to `index.html`.

**Save:** the browser turns the current `state` into a file and downloads it. No server call.

**Load:** the browser reads the chosen file and parses it. It checks that the main keys exist, stores the state in `localStorage`, and opens `peli.html` (after which the game immediatly POST /api/game/action to get room info etc.). If the file is broken, meaning if `look` returns 400, clear `localStorage`, go to `index.html` and show "Virheellinen tallennus".. 

**Game over:** when `bGameOver` is true, the page disables the controls and displays a message saying the game is over and to try again.
If `bWin` is true, "Lähetä pisteet" sends `{state}` to `POST /api/score`. Flask recomputes the score from that state, adds `{name, score, date}` to the leaderboard, keeps the top 10, and returns it.

### API routes:

| Route                   | Sends                     | Gets back                      |
| ----------------------- | ------------------------- | ------------------------------ |
| `POST /api/game/new`    | `{name, age, bones}`      | `{state, message, view}`       |
| `POST /api/game/action` | `{state, action, params}` | `{state, message, view}`       |
| `GET /api/leaderboard`  | nothing                   | list of `{name, score, date}`  |
| `POST /api/score`       | `{state}`                 | the updated top 10 (wins only) |

### Actions and parameters:

| Action   | `params`                 | Notes                                                                      |
| -------- | ------------------------ | -------------------------------------------------------------------------- |
| `move`   | `{"destination": "suo"}` | case insensitive, pelaaja etsii kohteet descriptioneista ja kirjoittaa ne  |
| `take`   | `{"item": "lyhty"}`      | case-insensitive,  pelaaja etsii tavarat descriptioneista ja kirjoittaa ne |
| `use`    | `{"item": "Lyhty"}`      | picked from the inventory buttons                                          |
| `return` | none                     | only works at Kartano, wins the game                                       |
| `look`   | none                     | changes nothing, returns the current view                                  |


### What has to be done

**Backend**

1.Turn the game code into functions of the form "state and parameter in, message out": `move`, `take`, `use`, `return`, plus `score` and `view`. They must have no `input()`, `print()` or `exit()`, no globals (`pelaaja`, `bWin`), and no shared default lists. `endGame()` becomes "set `bGameOver` and return the message plus the score line".

2.Write `use` by name. The numbered menu is gone, and using the Miekka now gets a message.

3.The state is the player. There is no Player class, Item class or global pelaaja any more. The functions read and change the state dict that the browser sends (state["inventory"], state["usedItems"], state["bBones"], state["location"] and so on).

state["location"] is only a room name, like "Tori". At the start of every action, find the room in rooms whose Name matches it, and use that room wherever the old code used pelaaja.location. When the player moves, set state["location"] to the new room's Name, not the whole room.

The problem: pelaaja.location["Items"].remove(sItemTaken) removes the item from roomData itself, because the player's location is the actual room inside roomData. On a server roomData is shared, so when one player takes the Kruunu it disappears for everyone.

The fix: never change roomData. For every request:

1. Make a copy of roomData with copy.deepcopy. Call it rooms.
2. For each entry in state["remainItems"], find the room with the same Name in rooms and replace its Items.
3. Run the action with (state, rooms, param). take can keep using .remove(), because it removes from the copy.
4. Set state["remainItems"] to the rooms whose Items differ from roomData, as {"Name": ..., "Items": ...}.
5. Return the state, message and view.

Only reuse the remainItems idea from save() and load(), not their file reading and writing. Saving is now the browser's job.

**Example function**

python

```python
def take(state, rooms, param):
    if not param:
        return "No parameter specified."
    sItemTaken = str.capitalize(param)

    # find the room the player is in
    room = None
    for r in rooms:
        if r["Name"] == state["location"]:
            room = r

    if sItemTaken in room["Items"]:
        state["inventory"].append(sItemTaken)
        room["Items"].remove(sItemTaken)
        return f"Keräät esineen {sItemTaken}."
    return f"Et löydä esinettä {sItemTaken}."
```

Other TODO:s in backend:

4. Load `roomdat.json` with `encoding="utf-8"` and a path based on the file's own location.
5. Write `app.py` with the four routes, the leaderboard file (starting as `[]`), the 12+ age check, and strict type checks in `/api/new` (`bones` must be a real boolean, `age` an integer).
6. Matching of places and items ignores case and extra spaces.
7. REMOVE CURRENT TERMINAL UI INTERFACE

**Frontend**

1. `index.html`: top 10 table.
2. `peli.html`: description, hints, message, inputs for Liiku and Kerää, inventory with a "Käytä" button per item, Palauta (shown only when `can_return` is true), Tallenna, and the game-over panel with Submit score.
3. Keep `state` in a JS variable and in `localStorage`, and use `textContent` (never `innerHTML` and when I say never innerHTML I REALLY MEAN NEVER INNERHTML!!!, security risk and its stupid) for names and messages.
4. After every response, clear or replace the message area, because a successful move has an empty message.
5. Open the pages through Flask at `http://localhost:5000`, not by double-clicking the HTML files. (serving the frontend through flask)
