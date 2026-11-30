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

            view["points"] = score(state)

            if "hints" in location:
                view["hints"] = location["hints"]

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
        points = score(state)
        if points>=30:
            print("Kreivi Hammark on vakuuttunut suorituksesi, ja palkitsee sinut ylellisellä kartanolla hovin kera!")
        elif points>=15:
            print("Saaliisi saa kehut kreivi Hammarkilta, mutta palkkiosi on vaatimaton.")
        else:
            print("Ihmeellistä että edes suoriuduit näin alhaisesti! Yritähän uudelleen!")

    elif state["bBones"]  == False:
        message = "Sinulla ei ole luita. Olet kykenemätön liikkumana omin voimin."

    elif state["bGameOver"] == True:
        for room in roomData:
            if room["Name"] == state["location"]:
                message = room["failDesc"]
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
    #Pelaajan sijainti
    for room in roomData:
        if room["Name"] ==  state["location"]:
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
                    if room["Name"]==params:
                        destination = room
                        break

                    #Ei avainta, suorita liike
                    if location["ReqItem"] == "":
                        location = destination["Name"]

                    #Huoneella on avain, ei peikon huone
                    elif (location["Name"] != "Syvä luola"):
                    #Suorita liike jos huoneen avain on käytetty.
                        if (location["ReqItem"] in usedItems):
                            location = destination["Name"]
                        else:
                            message = location["FailDesc"]
                            endGame()

                    else:
                        #Syvästä luolasta ei voi poistua ennen kun on voittanut peikon
                        if "Miekka" not in usedItems:
                            state["bGameOver"] = True
                        else:
                            location = destination["Name"]

                state["location"] = location

            else:
                # Tälle ei ei ole tarvetta jos liike tehdään painikkeilla
                message = f"Et löydä paikkaa {params}."

    if action == "take":
        if params in location["Items"]:
            state.inventory.append(params)
            #Jos huoneesta on kerätty jo esineitä, poista esine huoneesta
            if location["name"] in state["remainItems"]:
                state.remainItems["Items"].pop(params)

            #Jos huoneesta ei ole kerätty esineitä, luo uusi key remainItemsiin ja poista params
            else:
                state.remainItems[location["Name"]] = location["Items"]
                state.remainItems["Items"].pop(params)
            message = f"Keräät esineen {params}."

        else:
            message = f"Et löydä esinettä {params}."

    if action == "use":

        #Onko esine huoneen vaatimuksissa
        if location["ReqItem"] == params:
            state["inventory"].remove(params)
            state["usedItems"].append(params)

        #Käyttääkö pelaaja miekkaa peikkoa vastaan?
        elif state["location"]["Name"] == "Syvä luola" and params == "Miekka":
            state["inventory"].remove(params)
            state["usedItems"].append(params)

        else:
            message = f"Tämä ei ole oikea paikka esineelle {params}."

    if action == "return":
        state["bWin"] = True
        endGame()

    if action == "look":
        pass

    response = {
        "state": state,
        "message": message,
        "view": view(state)
    }

    if (state["bGameOver"] == True) or state["bWin"] == True:
        endGame()
    else:
        return response


if __name__ == '__main__':
    app.run(use_reloader=True, host='127.0.0.1', port=3000)