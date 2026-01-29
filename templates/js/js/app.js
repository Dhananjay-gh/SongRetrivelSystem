function login() {
    window.location.href = "/home";
}

function register() {
    alert("Registration successful!");
    window.location.href = "/login";
}

function searchSong() {
    document.getElementById("result").classList.remove("hidden");
}
