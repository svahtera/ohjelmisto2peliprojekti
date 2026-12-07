from flask import Flask, request, jsonify, abort
import os, json, datetime

#Huonedata
dataPath = os.path.join(os.path.dirname(__file__), "roomdat.json")
with open(dataPath, "r", encoding='utf-8') as dataRead:
    roomData = json.load(dataRead)

#Näkymä
def view(state):
    location = state["location"]
    for room in roomData:
        if room["Name"] == location:
            if room["Name"] in state["remainItems"]:
                roomItems = state["remainItems"][room["Name"]]
            else:
                roomItems = list(room["Items"])

            description = room["Desc"]
            #eka katsotaan onko käyttäjä tappanut vihollisen syvässä luolassa, aseta description success description
            if room["Name"] == "Syvä luola":
                if "Miekka" in state["usedItems"]:
                    description = room["SuccDesc"]
            #muualla (suo) tarvitsee kattoo reqitem, mut syvän luolan logiikka on uniikki nii tätä ei voi käyttää sille myös, aseta description success description.
            elif room["ReqItem"] != "" and room["ReqItem"] in state["usedItems"]:
                    if "SuccDesc" in room:
                        description = room["SuccDesc"]

            view = {
                "room": room["Name"],
                "description": description,
                "hints": room.get("Hints", []), # Ei ikinä palauta mitään, koska ei ole tämmöistä roomdat.json:issa, mutta voidaan jättää tähän jos halutaan lisätä joskus
                "points": currentScore(state),
                "dest": room["Dest"],
                "roomItems": roomItems
            }

            if location == "Kartano":
                view["can_return"] = True
            else:
                view["can_return"] = False

            return view
    return None

#Pisteytys
def currentScore(state):
    score = 0
    for i in state["inventory"]:
        score += 1
        if i=="Kruunu" or i=="Valtikka":
            score += 19
    for i in state["usedItems"]:
        score += 10

    return score

#Päätös
def endGame(state):
    name = state["sName"]
    points = currentScore(state)
    message = ""
                        
    #määritellään voittaako vai häviääkö pelaaja
    if state["bWin"] == True:
        if points>=30:
            message = "Kreivi Hammark on vakuuttunut suorituksesi, ja palkitsee sinut ylellisellä kartanolla hovin kera!"
        elif points>=15:
            message = "Saaliisi saa kehut kreivi Hammarkilta, mutta palkkiosi on vaatimaton."
        else:
            message = "Ihmeellistä että edes suoriuduit näin alhaisesti! Yritähän uudelleen!"

    elif state["bBones"]  == False:
        message = "Sinulla ei ole luita. Olet kykenemätön liikkumana omin voimin."

    elif state["bGameOver"] == True:
        for room in roomData:
            if room["Name"] == state["location"]:
                message = room["FailDesc"]
                break

    else:
        message = "miten edes pääsit tänne?"
        

    return name, points, message

def validate_new_game(data):
    if isinstance(data, dict):
        if data["name"].strip() == "":
            return False
        
        if int(data["age"]) < 12:
            return False
        
        return True
    else:
        return False

def get_leaderboard_path():
    path = os.path.join(os.path.dirname(__file__), "data", "leaderboard.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path

app = Flask(__name__)

@app.route("/")
def index():
    return app.send_static_file("index.html")

@app.get("/peli.html")
def game_page():
    return app.send_static_file("peli.html")

@app.get("/leaderboard.html")
def leaderboard_page():
    return app.send_static_file("leaderboard.html")

# Uusi peli
@app.post("/api/game/new") # Pitää muuttaa app.post kun otetaan dataa sitten myöhemmin. ja pitää ottaa samalla tavalla request.get_json kun api/game/action
def new_game():
    data = request.get_json()
    if validate_new_game(data) == False:
        return {"error": "Invalid data"}, 400
    name, age, bones = data["name"].strip(), int(data["age"]), data["bones"]
    #Pelaajan tila alussa
    state = {
        "sName": name,
        "iAge": age,
        "bBones": bones,
        "location": "Tori",
        "inventory": [],
        "usedItems": [],
        "remainItems": {},
        "bGameOver": False,
        "bWin": False
        #Vaihtoehtoisesti:
        #gameState = 0,1,2
        #Jossa 0 tarkoittaa että peli on käynnissä, 1 pelaaja häviää, 2 voittaa
        }

    #Introteksti
    message = "Kreivi Hammark järjestää läänissään kilpailun, jossa on tavoitteena löytää häneen maalleen kadoitettuja aarteita. Palkkioksi hän tarjoaa talojaan, jos löytösi ovat riittävän vakuuttavia. Tutki Hammarkin maita, käytä löytämiäsi esineitä välttämään vaaroja.\nTorin kupeessa on hänen kartanonsa, johon voit palauttaa mitä löydät, kun uskot olevasi valmis."

    

    response = {
        "state": state,
        "message": message,
        "view": view(state)
    }

    return response

@app.post("/api/game/action")
def action():
    data = request.get_json()
    state, action, params = data["state"], data["action"], data.get("params", None)

    # Varmista että peli ei ole ohi tai voitettu, jos on niin pelaaja ei voi tehdä mitään actioneita (muuta kun look) ja palvelin palauttaa http 400 virheilmoitusviestin kanssa
    if (state["bGameOver"] or state["bWin"]) and action != "look":
        return {"error": "Peli on jo päättynyt."}, 400

    #Pelaajan sijainti
    for room in roomData:
        if room["Name"] == state["location"]:
            location = room
            break

    message = "" # en tiedä miksi tämä on tässä tämän voisi ehkä poistaa? oli joskus joku placeholder?

    if action == "move":
        usedItems = state["usedItems"]

        #Pelaaja häviää jos ei ole luita
        if state["bBones"] == False:
            state["bGameOver"] = True

        else:
            #Minne mennään?
            if params in location["Dest"]:
                for room in roomData:
                    if room["Name"] == params:
                        destination = room
                        break

                #jos käyttäjä koittaa lähteä syvästä luolasta se kuolee jos ei ole käyttänyt miekkaa
                if location["Name"] == "Syvä luola" and "Miekka" not in usedItems:
                    state["bGameOver"] = True

                #muut tilanteet (suo)
                elif location["ReqItem"] != "" and location["ReqItem"] == destination["ReqItem"] and location["ReqItem"] not in usedItems:
                    state["bGameOver"] = True
                else:
                    # Aseta muuten location destinationiksi ja anna käyttäjälle viesti et siirtyi
                    state["location"] = destination["Name"]
                    message = f"Siirryit paikkaan {params}"
            else:
                message = f"Virhe, en tiedä miten sait tämän virheilmoituksen, paikkaa {params} ei ole olemassa."

    if action == "take":
        if location["Name"] in state["remainItems"]:
            #Jos huoneesta on kerätty, käytä remainItemsia
            availableItems = state["remainItems"][location["Name"]]
        else:
            #Muuten käytä oletus itemejä
            availableItems = list(location["Items"])

        if params in availableItems:
            state["inventory"].append(params)
            availableItems.remove(params)
            state["remainItems"][location["Name"]] = availableItems
            message = f"Keräät esineen {params}."
        else:
            message = f"Et löydä esinettä {params}."

    if action == "use":

        #Onko esine huoneen vaatimuksissa
        if location["ReqItem"] == params and params in state["inventory"]:
            state["inventory"].remove(params)
            state["usedItems"].append(params)
            message = f'Käytät esineen {params}'

        #Käyttääkö pelaaja miekkaa peikkoa vastaan?
        elif state["location"] == "Syvä luola" and params == "Miekka" and params in state["inventory"]:
            state["inventory"].remove(params)
            state["usedItems"].append(params)
            message = f"Käytät esineen {params}"

        else:
            message = f"Tämä ei ole oikea paikka esineelle {params}."

    if action == "return":
        if view(state)["can_return"]:
            state["bWin"] = True
        else:
            message = "Et voi palauttaa löytöjäsi täällä."

    if action == "look":
        message = ""

    response = {
        "state": state,
        "message": message,
        "view": view(state)
    }

    if (state["bGameOver"] == True) or state["bWin"] == True:

        name, points, message = endGame(state)
        response["message"] = message
        response["gameEndInfo"] = {"name": name, "points": points, "won": state["bWin"]}

    return response

@app.post("/api/game/score")
def score():
    data = request.get_json()
    state = data["state"]
    if state["bWin"] != True:
        return {"error": "Peli on vielä käynnissä, et voi lähettää pisteitäsi top 10 leaderboardiin."}, 400

    #Päiväys muodossa DD.MM.YYY
    date = datetime.datetime.now()
    date = str(date.strftime("%d") + "." + date.strftime("%m") + "." + date.strftime("%Y"))

    #Data uudelle riville
    newEntry = {
        "name": state["sName"],
        "score": currentScore(state),
        "date": date
    }

    #Leaderboard jsonista
    leaderboardPath = get_leaderboard_path()
    leaderboard = []
    if os.path.exists(leaderboardPath) and os.path.getsize(leaderboardPath) > 0:
        with open(leaderboardPath, "r", encoding='utf-8') as dataRead:
            leaderboard = json.load(dataRead)

    #Rakennetaan uusi leaderboard vanhasta yksi kerrallaan, uusi rivi lisätään jos pisteet ovat suurempia
    newLeaderboard = []
    entryAdded = False

    for entry in leaderboard:
        if len(newLeaderboard) < 10:
            #lisää uusi score taulukkoon jos isompi kun nykyisen taulukon yksi score
            if entryAdded == False and newEntry["score"] > entry["score"]:
                newLeaderboard.append(newEntry)
                entryAdded = True
            #tarkista mahtuuko vielä vanha score uuteen taulukkoon
            if len(newLeaderboard) < 10:
                newLeaderboard.append(entry)

    if entryAdded == False and len(newLeaderboard) < 10:
        newLeaderboard.append(newEntry)

    #Ylikirjoitetaan vanha leaderboard
    with open(leaderboardPath, "w", encoding='utf-8') as dataWrite:
        json.dump(newLeaderboard, dataWrite)

    return newLeaderboard

@app.get("/api/leaderboard")
def leaderboard():
    leaderboard_file_path = get_leaderboard_path()

    #katso jos tiedosto olemassa tai tyhjä
    if not os.path.exists(leaderboard_file_path) or os.path.getsize(leaderboard_file_path) == 0:
        return jsonify([])
    #lue leaderboard.json ja aseta response variableen sen data
    with open(leaderboard_file_path, "r", encoding="utf-8") as leaderboard:
        response = json.load(leaderboard)
    #palauta json response jsonifyn kautta, saa helposti mime type application json näin
    return jsonify(response)

if __name__ == '__main__':
    app.run(debug=False, host='127.0.0.1', port=3000)