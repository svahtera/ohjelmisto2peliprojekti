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
