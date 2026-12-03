from flask import Flask, request
import os, json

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

            view = {
                "room": room["Name"],
                "description": room["Desc"],
                "hints": room.get("hints", []),
                "points": score(state),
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
def score(state):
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
    points = score(state)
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
    request.get_json()
    data = request.get_json()
    name, age, bones = data["name"], data["age"], data["bones"]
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

    #Näkymä
    for room in roomData:
        if room["Name"] == "Tori":
            view = {
                "room": room["Name"],
                "description": room["Desc"],
                "hints": [],
                "points": 0,
                "can_return": False
            }
            break

    response = {
        "state": state,
        "message": message,
        "view": view
    }

    return response

@app.post("/api/game/action")
def action():
    data = request.get_json()
    state, action, params = data["state"], data["action"], data.get("params", None)
    #Pelaajan sijainti
    for room in roomData:
        if room["Name"] == state["location"]:
            location = room
            break

    #Placeholder teksti
    message = "Tässä ei ole vielä mitään"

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

                #Ei avainta, suorita liike
                if location["ReqItem"] == "":
                    state["location"] = destination["Name"]

                #Huoneella on avain, ei peikon huone
                elif (location["Name"] != "Syvä luola"):
                #Suorita liike jos huoneen avain on käytetty.
                    if (location["ReqItem"] in usedItems):
                        state["location"] = destination["Name"]
                        message = f"Siirryit paikkaan {params}"
                    else:
                        state["bGameOver"] = True

                else:
                    #Syvästä luolasta ei voi poistua ennen kun on voittanut peikon
                    if "Miekka" not in usedItems:
                        state["bGameOver"] = True
                    else:
                        state["location"] = destination["Name"]

            else:
                # Tälle ei ei ole tarvetta jos liike tehdään painikkeilla
                message = f"Et löydä paikkaa {params}."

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


if __name__ == '__main__':
    app.run(use_reloader=True, host='127.0.0.1', port=3000)