import json
import os
from flask import Flask, request

#Muuttujien alustus
playerInput=""
bRunning=True
bWin=False

#Huonedata
dataPath = os.path.join(os.path.dirname(__file__), "roomdat.json")
with open(dataPath, "r", encoding='utf-8') as dataRead:
    roomData = json.load(dataRead)
        
##Asetukset ja pelaaja
class Player:
    def __init__(self, sName, iAge, bBones, location, inventory=[], usedItems=[]):
        self.sName=sName
        self.iAge=iAge
        self.bBones=bBones
        self.location=location
        self.inventory=inventory
        self.usedItems=usedItems

    def move(destination):
        #Jos pelaajalla on luut, kysytään mihin mennään. Jos ei ole, pelaaja ei voi liikkua

        #Jos on, tarkastetaan pääseekö nykysijainnista kohteeseen, ja annetaan pelaajalle uusi sijainti

        if pelaaja.bBones==True:
            if not destination:
                print("No parameter specified. Try again.") # EI TARVITA MYÖHEMMIN KUN TULEE API SILLÄ LIIKKUMINEN TAPAHTUU PAINIKKEILLA SIVULTA
                return
            #Minne mennään?
            sTarget=str.capitalize(destination)
            if sTarget in pelaaja.location["Dest"]:
                    for i in roomData:
                        if i["Name"]==sTarget:

                            #Ei avainta, suorita liike
                            if pelaaja.location["ReqItem"]=="":
                                pelaaja.location=i

                            #Nykyisen sijainnin ja seuraavan huoneen avain sama, testaa onko käytetty.
                            elif pelaaja.location["ReqItem"] == i["ReqItem"]:
                                #Jos on käytetty, suorita liike. Jos pelaaja on peikon huoneessa, varmista että peikko on voitettu
                                if pelaaja.location["ReqItem"] in pelaaja.usedItems:
                                    if pelaaja.location["Name"]=="Syvä luola" and "Miekka" not in pelaaja.usedItems:
                                        #Jos ei, pelaaja häviää
                                        print(pelaaja.location["FailDesc"])
                                        endGame()
                                    else:
                                        pelaaja.location=i
                                else:
                                    #Jos ei, pelaaja häviää
                                    print(pelaaja.location["FailDesc"])
                                    endGame()
                            else:
                                pelaaja.location=i
            else:
                print(f"Et löydä paikkaa {sTarget}.")
        else:
            print("\nSinulla ei ole luita. Olet kykenemätön liikkumana omin voimin.")
            endGame()
        

##Esineet
class Item():
    #Listaus ja käyttö
    def show(item):
        print("\nKannat:")
        if pelaaja.inventory!=[]:
            num=0
            for i in pelaaja.inventory:
                num=num+1
                print(f"{num}. {i}")
            itemUsed=input(f"Käytä esinettä? (1-{num})\n")
            
            try:
                itemUsed=int(itemUsed)-1
            except:
                #Ohita jos syöte ei ole numero
                pass
            else:
                #Tarkista onko numero inventaarion kantamassa ja käytä
                if 0<=itemUsed<=len(pelaaja.inventory)-1:
                    itemUsed=pelaaja.inventory[itemUsed]
                    #Onko esine huoneen vaatimuksissa
                    if pelaaja.location["ReqItem"]==itemUsed:
                        print(f"Käytät: {itemUsed}.")
                        pelaaja.inventory.remove(itemUsed)
                        pelaaja.usedItems.append(itemUsed)
                    #Käyttääkö pelaaja miekkaa peikkoa vastaan?
                    elif pelaaja.location["Name"]=="Syvä luola" and itemUsed=="Miekka":
                        pelaaja.inventory.remove(itemUsed)
                        pelaaja.usedItems.append(itemUsed)

                    else:
                        print(f"Tämä ei ole oikea paikka esineelle {itemUsed}.")

        else:
            print("Ei mitään")

    #Keräys
    def take(item):
        sItemTaken=str.capitalize(item)

        #Jos esine on olemassa, se lisätään pelaajalle
        #Jos ei, kerrotaan ettei sitä ole
        if not item:
            print("No parameter specified. Try again.") # EI TARVITA MYÖHEMMIN KUN TULEE API SILLÄ LIIKKUMINEN TAPAHTUU PAINIKKEILLA SIVULTA
            return

        if sItemTaken in pelaaja.location["Items"]:
            pelaaja.inventory.append(sItemTaken)
            pelaaja.location["Items"].remove(sItemTaken)
            print(f"Keräät esineen {sItemTaken}.")
        else:
            print(f"Et löydä esinettä {sItemTaken}.")

#Tallennus
def save():

    #Rakenna päivitetty lista huoneiden esineistä
    with open("roomdat.json", "r") as dataRead:
        dataRaw = json.load(dataRead)
    remainItems = []

    for room in roomData:
        for roomRaw in dataRaw:
            if (room["Name"] == roomRaw["Name"]) and (room["Items"] != roomRaw["Items"]):
                remainItems.append(
                    {
                        "Name":room["Name"],
                        "Items":room["Items"]
                    }
                    )

    saveData={
        "sName":pelaaja.sName,
        "iAge":pelaaja.iAge,
        "bBones":pelaaja.bBones,
        "location":pelaaja.location["Name"],
        "inventory":pelaaja.inventory,
        "usedItems":pelaaja.usedItems,
        "remainItems":remainItems
    }
    
    saveFolder = "./save"
    if not os.path.exists(saveFolder):
        os.makedirs(saveFolder)

    with open(sSavePath, "w") as saveFile:
        json.dump(saveData, saveFile)

    print("\nTallennettu!")

#Lataus
def load():
    with open(sSavePath, "r") as saveFile:
        saveData=json.load(saveFile)

    sName=saveData["sName"]
    iAge=saveData["iAge"]
    bBones=saveData["bBones"]
    location=saveData["location"]
    inventory=saveData["inventory"]
    usedItems=saveData["usedItems"]
    remainItems=saveData["remainItems"]

    for room in roomData:
        if room["Name"]==location:
            location=room


    #Päivitä huoneiden esineet
    for loadRoom in remainItems:
        for room in roomData:
            if loadRoom["Name"] == room["Name"]:
                room["Items"] = loadRoom["Items"]

    pelaaja=Player(sName, iAge, bBones, location, inventory, usedItems)
    print(f"Tervetuloa takaisin, {pelaaja.sName}!")
    return pelaaja

#Pelin päätös
def endGame():
    iScore=0
    for i in pelaaja.inventory:
        iScore=iScore+1
        if i=="Kruunu" or i=="Valtikka":
            iScore=iScore+19
    for i in pelaaja.usedItems:
        iScore=iScore+10
    if bWin==True:
        iScore=iScore*2
        if iScore>=60:
            print("Kreivi Hammark on vakuuttunut suorituksesi, ja palkitsee sinut ylellisellä kartanolla hovin kera!")
        elif iScore>=30:
            print("Saaliisi saa kehut kreivi Hammarkilta, mutta palkkiosi on vaatimaton.")
        else:
            print("Ihmeellistä että edes suoriuduit näin alhaisesti! Yritähän uudelleen!")
    exit(f"Ansaitsit suorituksellasi {iScore} pistettä.")

#Pelaajan alustus
intTest=False
bBones=False
bContinue=False

sName=input("Nimesi: ")
sSavePath=(f"./save/{sName}.json")

#Kysy tallennuksen jatkamista
if os.path.exists(sSavePath):
    playerInput=input("(J)atka tallennuksesta?\n")
    if str.upper(playerInput)=="J":
        bContinue=True
        pelaaja=load()

#Uusi pelaaja
if bContinue==False:
    #Kysy ikää kunnes pelaaja syöttää luvun 
    while intTest==False:
        iAge=input("Ikäsi: ")
        try:
            iAge=int(iAge)
        except:
            print("Syötä oikea luku")
        else:
            intTest=True
    playerInput=input("(L)uut?")
    if str.upper(playerInput)=="L":
        bBones=True

    

    location=roomData[0]
    pelaaja=Player(sName, iAge, bBones, location)

    #Ikäportti
    if pelaaja.iAge < 12:
        exit(f"Kiitos mielenkiinnostasi {pelaaja.sName}, mutta tämän ohjelman ikäraja on 12.")
    else:
        print(f"\nTerve {pelaaja.sName}! Ikäsi on {pelaaja.iAge}.\n")

        print("Kreivi Hammark järjestää läänissään kilpailun, jossa on tavoitteena löytää häneen maalleen kadoitettuja aarteita. Palkkioksi hän tarjoaa talojaan, jos löytösi ovat riittävän vakuuttavia.\n\nTorin kupeessa on hänen kartanonsa, johon voit palauttaa mitä löydät, kun uskot olevasi valmis.")

##Pääsilumukka
while bRunning == True:
    #Sijainnin nimi ja kuvaus. Jos huoneella on pulma ratkaistavana, testaa onko se suoritettu. Syvä luola on erityistapaus.
    print(f"\n{pelaaja.location["Name"]}")
    if pelaaja.location["ReqItem"]!="" and pelaaja.location["Name"]!="Syvä luola":
        if pelaaja.location["ReqItem"] in pelaaja.usedItems:
            try:
                print(pelaaja.location["SuccDesc"])
            except:
                print(pelaaja.location["Desc"])
        else:
            print(pelaaja.location["Desc"])
    elif pelaaja.location["Name"]=="Syvä luola":
        if "Miekka" in pelaaja.usedItems:
            print(pelaaja.location["SuccDesc"])
        else:
            print(pelaaja.location["Desc"])
    else:
        print(pelaaja.location["Desc"])

    #Aarteet näkyvät listattuna
    if "Kruunu" in pelaaja.location["Items"]:
        print("Ränsistyneen mökin lankkujen välistä kimaltaa kruunu.")
    if "Valtikka" in pelaaja.location["Items"]:
        print("Peikon edellisiltä uhreilta on jäänyt valtiaan valtikka.")

    print("\n1. Liiku\n2. Kerää\n3. Esineet")
    if pelaaja.location["Name"]=="Kartano":
        print("\n(P)alauta löytösi")
    print("tai (L)opeta")
        

    playerInput=input()

    #Jaetaan pelaajan komento muotoon komentoparametri
    #Neljä ensimmäistä merkkiä on komento, sen jälkeiset parametri

    command=playerInput[:4]
    param=playerInput[4:].strip()

    #Liike
    if command=="move":
        Player.move(param)

    #Inventaario-operaatiot
    if command=="take":
        Item.take(param)
    if command=="item":
        Item.show(param)
    if pelaaja.location["Name"]=="Kartano":
        if command=="endg":
            bWin=True
            endGame()

    #Lopetus
    if command=="quit":
        bRunning=False
        # TÄMÄ EI SAA SULKEA PALVELINTA KUN TÄMÄ TOIMII BACKENDINÄ TULEVAISUUDESSA

#Lopetus
playerInput=input("(T)allenna?\n")
if str.upper(playerInput)=="T":
    save()