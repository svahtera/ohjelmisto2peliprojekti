## Hammarkin kilpailu
Peli koostuu kreivi Hammarkin mailla seikkailusta, ja sen tavoitteena on löytää aarteita joista hän on vakuuttunut.

Kun peli kysyy komentoa, se näkyy ruudulla joko numerona tai suilla korostetulla kirjaimella. Alueelle siirtyessä täytyy nimetä tekstisyötteellä mihin on menossa.

### Pelin päätös
Jos pelin sulkee, ohjelma jatkaa tallennukseen. Peli päättyy kun aarteet palauttaa kreivi Hammarkille.

### Tallennus
Peli kysyy haluaako pelaaja tallentaa lopettaessa. Tallennuksessa pidetään kirjaa pelaajan tilasta.

### Kestävä Kehitys
Peli ei edistä köyhyyttä tai nälänhätää, saastuta veistöjä, tai ole vahingollinen terveydelle tai koulutukselle.

Peli ei kerää tietä käyttäjän sukupuolesta, tai muuta tunnistettavaa informaatiota, jonka perusteella voisi syrjiä käyttäjää.

### Teknologiat
- Frontend: HTML, CSS, Javascript
- Backend: Flask

### Tiimin jäsenet
Samuli Vahtera: Backend
Nikolaos Gavras: Frontend, backend, JS, CSS, kaikki alueet
Alex Avdejev: Leaderboard
Jonatan: JS Integration backend ja frontend


### Frontend

Frontend (/static directory) is being served by Flask. To run it, create a venv in the root by doing "python -m venv .venv",
Then follow these instructions to create a virtual environment in python, activate it and install packages:

**macOS/Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

**Windows PowerShell:**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

After that you can start the flask server by just running the python file by doing "python app.py"

Go to http://127.0.0.1:3000/static/index.html and you should see the site

When working on frontend make sure to use absolute paths in any file imports like: 
```html
<link rel="stylesheet" href="/static/css/style.css">
```
instead of:
```html
<link rel="stylesheet" href="css/style.css">
```

This is because of the flask app routes allowing users to go to http://127.0.0.1:3000/peli.html as well as http://127.0.0.1:3000/static/peli.html


# Flask routes

POST /api/game/new


Here are some test requests and responses, using Postman to do them since the frontend is not finished yet.

Test request body:

```json
{
  "name": "Test",
  "age": 12,
  "bones": true
}
```

Response:
```json
{
    "message": "Kreivi Hammark järjestää läänissään kilpailun, jossa on tavoitteena löytää häneen maalleen kadoitettuja aarteita. Palkkioksi hän tarjoaa talojaan, jos löytösi ovat riittävän vakuuttavia. Tutki Hammarkin maita, käytä löytämiäsi esineitä välttämään vaaroja.\nTorin kupeessa on hänen kartanonsa, johon voit palauttaa mitä löydät, kun uskot olevasi valmis.",
    "state": {
        "bBones": true,
        "bGameOver": false,
        "bWin": false,
        "iAge": 12,
        "inventory": [],
        "location": "Tori",
        "remainItems": {},
        "sName": "Test",
        "usedItems": []
    },
    "view": {
        "can_return": false,
        "description": "Näet kauppiaan myymässä miekkaa, toisen myymässä lyhtyä. Tie johtaa kartanolle, jossa kreivi Hammark asuu. Torin rajalla sijaitsee alkemistin talo. Polut vievät suolle ja mäelle.",
        "hints": [],
        "points": 0,
        "room": "Tori"
    }
}
```

POST /api/game/action

Test request body:

```json
{
    "state": {
        "bBones": true,
        "bGameOver": false,
        "bWin": false,
        "iAge": 12,
        "inventory": [],
        "location": "Tori",
        "remainItems": {},
        "sName": "Test",
        "usedItems": []
    },
    "action": "take",
    "params": "Miekka"
}
```

Response:

```json
{
    "message": "Keräät esineen Miekka.",
    "state": {
        "bBones": true,
        "bGameOver": false,
        "bWin": false,
        "iAge": 12,
        "inventory": [
            "Miekka"
        ],
        "location": "Tori",
        "remainItems": {
            "Tori": [
                "Lyhty"
            ]
        },
        "sName": "Test",
        "usedItems": []
    },
    "view": {
        "can_return": false,
        "description": "Näet kauppiaan myymässä miekkaa, toisen myymässä lyhtyä. Tie johtaa kartanolle, jossa kreivi Hammark asuu. Torin rajalla sijaitsee alkemistin talo. Polut vievät suolle ja mäelle.",
        "hints": [],
        "points": 1,
        "room": "Tori"
    }
}
```
