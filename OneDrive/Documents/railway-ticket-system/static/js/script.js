// LOGIN
function login(){
    let user = document.getElementById("username").value;
    let pass = document.getElementById("password").value;

    if(user === "admin" && pass === "1234"){
        window.location.href = "/dashboard";
    } else {
        alert("Invalid login");
    }
}

// NAVIGATION
function goScan(){
    window.location.href = "/scan";
}

function logout(){
    window.location.href = "/";
}

// SEND TO BACKEND
function sendToBackend(ticketValue){
    fetch("/verify_ticket", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ ticket: ticketValue })
    })
    .then(res => res.json())
    .then(data => {
        localStorage.setItem("result", JSON.stringify(data));
        window.location.href = "/result";
    });
}
function verifyManual(){
    alert("Button clicked");   // 👈 add this line

    let ticket = document.getElementById("ticket").value;

    if(ticket === ""){
        alert("Enter ticket ID");
        return;
    }

    sendToBackend(ticket);
}
// MANUAL ENTRY
function verifyManual(){
    let ticket = document.getElementById("ticket").value;

    if(ticket === ""){
        alert("Enter ticket ID");
        return;
    }

    fetch("/verify_ticket", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ ticket: ticket })
    })
    .then(res => res.json())
    .then(data => {
        localStorage.setItem("result", JSON.stringify(data));
        window.location.href = "/result";
    })
    .catch(err => {
        console.log(err);
        alert("Error connecting backend");
    });
}

// QR SCAN
function onScanSuccess(decodedText) {
    sendToBackend(decodedText);
}

// START SCANNER
function startScanner() {
    if(document.getElementById("reader")){
        const html5QrCode = new Html5Qrcode("reader");

        Html5Qrcode.getCameras().then(devices => {
            if (devices.length) {
                html5QrCode.start(
                    devices[0].id,
                    { fps: 10, qrbox: 250 },
                    onScanSuccess
                );
            }
        });
    }
}

// AUTO START
window.onload = startScanner;