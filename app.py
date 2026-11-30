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
            view = {
                "room": room["Name"],
                "description": room["Desc"],
                "hints": [],
                "points": 0,
            }
            if location == "Kartano":
                view["can_return"] = True
            else:
                view["can_return"] = False

#Pisteytys
def score(state):
    score = 0
    for i in state["inventory"]:
        score=score+1
        if i=="Kruunu" or i=="Valtikka":
            score=score+19
    for i in state["usedItems"]:
        iScore=iScore+10

    return score

#Päätös
def endGame(state):
    name = state["sName"]
    #määritellään voittaako vai häviääkö pelaaja
    if state["bWin"] == True:
        message = "voitit pelin"
    elif state["bGameOver"] == True:
        message = "hävisit pelin"
    else:
        message = "miten edes pääsit tänne?"
    points= score(state)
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
@app.route("/api/game/new")
def new_game(name="PLACEHOLDER", age=12, bones=False):

    #Pelaajan tila alussa
    state = {
        "sName": name,
        "iAge": age,
        "bBones": bones,
        "location": "Tori",
        "inventory": [],
        "usedItems": [],
        "remainItems": [],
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

@app.route("/api/game/action")
def action(state, action, params):
    #Pelaajan tilan muuttujat
    usedItems = []
    for room in roomData:
        if room["Name"] ==  state["location"]:
            location = room
            break
    usedItems = state["usedItems"]

    #Placeholder teksti
    message = "Tässä ei ole vielä mitään"

    if action == "move":
        #Minne mennään?
        #Tappiotekstit parempi siirtää endGameen
        if params in location["Dest"]:
            for room in roomData:
                if room["Name"]==params:

                    #Ei avainta, suorita liike
                    if location["ReqItem"] == "":
                        location = room["Name"]

                    #Nykyisen sijainnin ja seuraavan huoneen avain sama, testaa onko käytetty.
                    elif location["ReqItem"] == room["ReqItem"]:
                        #Jos on käytetty, suorita liike.
                        if location["ReqItem"] in usedItems:
                            #Jos pelaaja on peikon huoneessa, varmista että peikko on voitettu
                            if location["Name"]=="Syvä luola" and "Miekka" not in usedItems:
                                message = location["FailDesc"]
                                endGame()
                            else:
                                location = room["Name"]
                        else:
                            #Takaisin normaalissa huoneessa
                            message = location["FailDesc"]
                            endGame()
                    else:
                        location = room["Name"]
        else:
            # Tälle ei pitäisi olla tarvetta
            message = f"Et löydä paikkaa {params}."
        state["location"] = room["Name"]
    else:
        message = "Sinulla ei luita. Olet kykenemätön liikkumana omin voimin."
        endGame()


    response = {
        "state": state,
        "message": message,
        "view": view(state)
    }
    return response


if __name__ == '__main__':
    app.run(use_reloader=True, host='127.0.0.1', port=3000)