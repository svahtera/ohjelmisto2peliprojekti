// lähettää requestin API:hin ja palauttaa sen JSON:nina
async function apiRequest(url, method, body) {
    const options = {
        method: method,
        headers: {
            "content-Type": 'application/json',
        },
    };
// jos on body nii se jsoniksi
if (body !== null) {
    options.body = JSON.stringify(body);
}
// lähettää requestin ja odottaa vastausta
const response = await fetch(url, options);
const data = await response.json();
if(!response.ok) {
    throw new Error(data.error)  // 400
}
return data; // datan palautus
}

// uusi peli

async function newGame(name, age, bones) {
    const data = await apiRequest("/api/game/new", "POST", {name: name, age: age, bones: bones});
    return data;
}
// lähettää actionin
async function sendAction(state, action, params) {
    const data = await apiRequest("/api/game/action", "POST", {state: state, action: action, params: params});
    return data;
}

// leaderboard
async function getLeaderboard() { 
    const data = await apiRequest("/api/leaderboard", "GET", null);
    return data;
}

// lähtettää pisteet
async function submitScore(state) {
    const data = await apiRequest("/api/game/score", "POST", {state: state});
    return data;
}

//tallentaa pelin localstorageen
function saveState(state) {
    localStorage.setItem("gameState", JSON.stringify(state));
}

// hakee pelin localstoragesta
function loadState() {
    const text = localStorage.getItem("gameState");
    if (text === null) {
        return null;
    }
    return JSON.parse(text);
}
// poistaa pelin localstoragesta
function clearState() {
    localStorage.removeItem("gameState");
}


//index koodi
function startPage() {
// virhe viesti
const errorMessage = document.querySelector("#errorMessage");
// kun painetaan aloita peli
startForm.addEventListener("submit", async function (evt) {
    //ettei sivu lataudu uudestaan
    evt.preventDefault();
    // lomakkeen tiedot
    const name = document.querySelector("#name").value;
    const age = document.querySelector("#age").value;
    const bones = document.querySelector("#playerBonesCheckbox").checked;
    try {
        //uusi peli servult
        const data = await newGame(name, age, bones);
        //tallennetaa peli
        saveState(data.state);
        //alkutarina
        localStorage.setItem("introMessage", data.message);
        //pelisivulle
        location.href="/peli.html";
    } catch (error) {
     // virhe
     errorMessage.innerText = error.message;

    }

});
// tiedoston valinta (jatka tallennuksesta)
const fileSelector = document.querySelector("#fileSelector");
// kun tiedosto valitaan
fileSelector.addEventListener("change", async function (evt) {
    // valittu tiedosto
    const file = fileSelector.files[0];
    // luetaan tiedosto
    const text = await file.text();
    try {
        // tekstistä objektiksi
        const state = JSON.parse(text);
        // tarkistetaan että tallennuksessa on nämä
        if (state.sName === undefined || state.location === undefined || state.inventory === undefined) {
            throw new Error("puuttuu avaimia");
        }
        // tallennus ok
        saveState(state);
        location.href = "/peli.html";
    } catch (error) {
        // rikkinäinen tiedosto
        errorMessage.innerText = "Virheellinen tallennus";
    }
});
}
// plein state
let gameState = null;
//napit pois tai päälle
function setButtonsDisabled(value) {
    const buttons = document.querySelectorAll("main button");
    buttons.forEach(button => {
        button.disabled = value;
    });
}
// lähettää actionin tallentaa  ja päivittää sivun
async function doAction(action, params) {
    // napit pois päältä kun odotetaan
    setButtonsDisabled(true);
    try {
        //lähettää actionin
        const data = await sendAction(gameState, action, params);
        // uusi state
        gameState = data.state;
        saveState(gameState);
        // päivittää sivun
        renderGame(data);
    } catch (error) {
        // jos look ei toimi niin tallennus on rikki, poistetaan se
        if (action === "look") {
            alert("Virheellinen tallennus");
            clearState();
            location.href = "/";
            return;
        }
        //virhe näkyviin
        document.querySelector("#message").innerText = error.message;
    }
    // napit takaisin päälle
    setButtonsDisabled(false);
}
// tekee napin  joka lähettää  actionin
function makeButton(box,text,action,params) {
    const button = document.createElement("button");
    button.innerText = text;
    button.addEventListener("click", function(evt) {
        doAction(action, params);
    
    });
    box.appendChild(button);
}
// näyttää pelin sivulla
function renderGame(data) {
    const view = data.view;

    // huoneen tiedot
    document.querySelector("#roomName").innerText = view.room;
    document.querySelector("#roomDescription").innerText = view.description;
    document.querySelector("#points").innerText = "Pelaajan pisteet: " + view.points;

    // viesti (vanha pois)
    document.querySelector("#message").innerText = data.message;

    // paikat napeiksi
    const destButtons = document.querySelector("#destButtons");
    destButtons.innerText = "";
    view.dest.forEach(place => {
        makeButton(destButtons, place, "move", place);
    });

    // huoneen esineet  napeiksi
    const roomItems = document.querySelector("#roomItems");
    roomItems.innerText = "";
    view.roomItems.forEach(item => {
        makeButton(roomItems, "Kerää " + item, "take", item);
    });

    //repun esineet napeiksi
    const inventory = document.querySelector("#inventory");
    inventory.innerText = "";
    data.state.inventory.forEach(item => {
        makeButton(inventory, "Käytä " + item, "use", item);
    });

    // palauta nappi  vain kartanossa
    document.querySelector("#returnButton").hidden = !view.can_return;

    //jos peli loppu nii näytetään loppupaneeli
    if (data.gameEndInfo !== undefined) {
        showEnd(data);
    }
}
// pelin loppu
function showEnd(data) {
  // pelinapit pois
  document.querySelector("#destButtons").innerText = "";
  document.querySelector("#roomItems").innerText = "";
  document.querySelector("#inventory").innerText = "";
  document.querySelector("#returnButton").hidden = true;

  // loppupaneeli näkyviin
  const endPanel = document.querySelector("#endPanel");
  endPanel.innerText = "";
  endPanel.hidden = false;

  // loppuviesti
  const endText = document.createElement("p");
  endText.innerText = data.message;
  endPanel.appendChild(endText);

   // jos voitit niin lähetä pisteet nappi
  if (data.gameEndInfo.won === true) {
    const scoreButton = document.createElement("button");
    scoreButton.innerText = "Lähetä pisteet";
    scoreButton.addEventListener("click", async function (evt) {
      // ettei voi klikata kahdesti
      scoreButton.disabled = true;
      try {
        // lähetetään pisteet ja mennään leaderboardiin
        await submitScore(gameState);
        clearState();
        location.href = "/leaderboard.html";
      } catch (error) {
        // jos ei onnistunut
        endText.innerText = error.message;
        scoreButton.disabled = false;
      }
    });
    endPanel.appendChild(scoreButton);
  }

  // pelaa uudelleen nappi, poistaa pelin ja menee alkuun
  const againButton = document.createElement("button");
  againButton.innerText = "Pelaa uudelleen";
  againButton.addEventListener("click", function (evt) {
    clearState();
    location.href = "/";
  });
  endPanel.appendChild(againButton);
}
// tallentaa pelin tiedostoon
function saveToFile() {
    // peli tekstiksi
    const text = JSON.stringify(gameState);
    // tehdään tiedosto
    const file = new Blob([text], { type: "application/json" });
    // osoite tiedostolle
    const url = URL.createObjectURL(file);
    // linkki joka lataa tiedoston
    const link = document.createElement("a");
    link.href = url;
    link.download = "hammark-tallennus.json";
    link.click();
    // poistetaan osoite
    URL.revokeObjectURL(url);
}
// peli koodi
async function gamePage() {
gameState = loadState();
// jos ei oo pelii nii takas alkuu
if (gameState === null) {
    location.href ="/";
    return;
}
//loppupaneeli piilon alussa
document.querySelector("#endPanel").hidden = true;
//palauta napin klikkaus
document.querySelector("#returnButton").addEventListener("click", function(evt) {
    doAction("return", null);
});
// tallenna nappi
document.querySelector("#saveButton").addEventListener("click", function(evt) {
    saveToFile();
});
// hateaan huone servulta
await doAction("look", null);
// alku tarina näkyy vaan ekal kerral
const intro = localStorage.getItem("introMessage");
if (intro !== null) {
    document.querySelector("#message").innerText = intro;
    localStorage.removeItem("introMessage");
    
}
}
//  leaderboard koodi
async function leaderboardPage() {
    try {
        // haetaan lista
        const list = await getLeaderboard();

        // jos lista on tyhjä
        if (list.length === 0) {
            const row = document.createElement("tr");
            const cell = document.createElement("td");
            cell.innerText = "Ei vielä tuloksia";
            row.appendChild(cell);
            leaderboardBody.appendChild(row);
        }

        // rivi jokaiselle pelaajalle
        list.forEach(entry => {
            const row = document.createElement("tr");

            const nameCell = document.createElement("td");
            nameCell.innerText = entry.name;
            row.appendChild(nameCell);

            const scoreCell = document.createElement("td");
            scoreCell.innerText = entry.score;
            row.appendChild(scoreCell);

            const dateCell = document.createElement("td");
            dateCell.innerText = entry.date;
            row.appendChild(dateCell);

            leaderboardBody.appendChild(row);
        });
    } catch (error) {
        // jos serveri ei vastaa niin näytetään virhe taulukossa
        const row = document.createElement("tr");
        const cell = document.createElement("td");
        cell.innerText = error.message;
        row.appendChild(cell);
        leaderboardBody.appendChild(row);
    }
}

// katotaan millä sivulla ollaan (pidä lopussa)

// nämä löytyy vaan omalta sivulta, muuten null
const startForm = document.querySelector("#newGameForm form");
const roomName = document.querySelector("#roomName");
const leaderboardBody = document.querySelector("#leaderboardBody");

// ajetaan vaan sen sivun koodi
if (startForm !== null) {
  startPage();
}
if (roomName !== null) {
  gamePage();
}
if (leaderboardBody !== null) {
  leaderboardPage();
}


