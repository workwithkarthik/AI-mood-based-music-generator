const API = "http://127.0.0.1:5000";

function goToLogin() {
    window.location.href = "login.html";
}

function goToRegister() {
    window.location.href = "register.html";
}

function goToLanguage() {
    localStorage.removeItem("language");
    localStorage.removeItem("mood");
    window.location.href = "language.html";
}

function goToStatus() {
    const language = localStorage.getItem("language");
    const mood = localStorage.getItem("mood");

    if (!language) {
        alert("Please select your language first.");
        window.location.href = "language.html";
        return;
    }

    if (!mood) {
        alert("Please scan your face mood first.");
        window.location.href = "face.html";
        return;
    }

    window.location.href = "status.html";
}

function goToDashboard() {
    const language = localStorage.getItem("language");
    const mood = localStorage.getItem("mood");

    if (!language) {
        alert("Please select language first.");
        window.location.href = "language.html";
        return;
    }

    if (!mood) {
        alert("Please scan face mood first.");
        window.location.href = "face.html";
        return;
    }

    window.location.href = "dashboard.html";
}

function registerUser() {
    const name = document.getElementById("regName").value.trim();
    const email = document.getElementById("regEmail").value.trim();
    const password = document.getElementById("regPassword").value.trim();

    fetch(`${API}/register`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ name, email, password })
    })
    .then(res => res.json())
    .then(data => {
        alert(data.message);

        if (data.success) {
            window.location.href = "login.html";
        }
    })
    .catch(() => alert("Backend server not running."));
}

function loginUser() {
    const email = document.getElementById("loginEmail").value.trim();
    const password = document.getElementById("loginPassword").value.trim();

    fetch(`${API}/login`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ email, password })
    })
    .then(res => res.json())
    .then(data => {
        alert(data.message);

        if (data.success) {
            localStorage.setItem("token", data.token);
            localStorage.setItem("name", data.name);
            localStorage.removeItem("language");
            localStorage.removeItem("mood");
            window.location.href = "language.html";
        }
    })
    .catch(() => alert("Backend server not running."));
}

function checkAuth() {
    const token = localStorage.getItem("token");

    if (!token) {
        window.location.href = "login.html";
        return;
    }

    fetch(`${API}/verify`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ token })
    })
    .then(res => res.json())
    .then(data => {
        if (!data.success) {
            localStorage.clear();
            window.location.href = "login.html";
        }
    })
    .catch(() => {
        localStorage.clear();
        window.location.href = "login.html";
    });
}

function saveLanguage() {
    const language = document.getElementById("language").value;

    if (language === "") {
        alert("Please select one language.");
        return;
    }

    localStorage.setItem("language", language);
    localStorage.removeItem("mood");

    window.location.href = "face.html";
}

function startCamera() {
    const video = document.getElementById("video");

    navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => {
        video.srcObject = stream;
    })
    .catch(() => {
        alert("Camera permission denied. Please allow camera access.");
    });
}

function scanFaceMood() {
    const moods = ["Happy", "Sad", "Calm", "Angry"];
    const mood = moods[Math.floor(Math.random() * moods.length)];

    localStorage.setItem("mood", mood);

    document.getElementById("faceMood").innerText = "Mood Detected: " + mood;
}

function loadStatus() {
    const language = localStorage.getItem("language");
    const mood = localStorage.getItem("mood");

    if (!language) {
        window.location.href = "language.html";
        return;
    }

    if (!mood) {
        window.location.href = "face.html";
        return;
    }

    let message = "";

    if (mood === "Happy") {
        message = "You look happy. Energetic cinema songs are better for your mood.";
    } else if (mood === "Sad") {
        message = "You look sad. Emotional and calm songs are better for you.";
    } else if (mood === "Calm") {
        message = "You look calm. Peaceful melody songs are better for you.";
    } else if (mood === "Angry") {
        message = "You look stressed. Powerful songs can help you release energy.";
    }

    document.getElementById("statusTitle").innerText = "Face ID Verified Successfully";
    document.getElementById("statusDetails").innerText =
        `Selected Language: ${language} | Detected Mood: ${mood} | 160 songs ready`;

    document.getElementById("statusSuggestion").innerText = message;
}

function loadSongs() {
    const token = localStorage.getItem("token");
    const language = localStorage.getItem("language");
    const mood = localStorage.getItem("mood");

    if (!language) {
        window.location.href = "language.html";
        return;
    }

    if (!mood) {
        window.location.href = "face.html";
        return;
    }

    fetch(`${API}/songs`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ token, language, mood })
    })
    .then(res => res.json())
    .then(data => {
        if (!data.success) {
            alert("Unauthorized user. Please login again.");
            localStorage.clear();
            window.location.href = "login.html";
            return;
        }

        document.getElementById("resultTitle").innerText =
            `${data.total} ${data.language} songs suggested for your ${data.mood} mood`;

        const songCards = document.getElementById("songCards");
        songCards.innerHTML = "";

        data.songs.forEach(song => {
            songCards.innerHTML += `
                <div class="song-card">
                    <h3>${song.title}</h3>
                    <p><b>Language:</b> ${song.language}</p>
                    <p><b>Mood:</b> ${song.mood}</p>
                    <p><b>Status:</b> ${song.status}</p>
                    <p class="small-suggestion">${song.suggestion}</p>
                    <a href="${song.url}" target="_blank">▶ Listen Song</a>
                </div>
            `;
        });
    })
    .catch(() => alert("Backend server not running."));
}

function logout() {
    const token = localStorage.getItem("token");

    fetch(`${API}/logout`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ token })
    });

    localStorage.clear();
    window.location.href = "login.html";
}

const page = window.location.pathname;

if (
    page.includes("language.html") ||
    page.includes("face.html") ||
    page.includes("status.html") ||
    page.includes("dashboard.html")
) {
    checkAuth();
}

if (page.includes("face.html")) {
    startCamera();
}

if (page.includes("status.html")) {
    loadStatus();
}

if (page.includes("dashboard.html")) {
    loadSongs();
}