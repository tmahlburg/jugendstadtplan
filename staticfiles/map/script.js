var map;
function setup_map(viewpoint = [54.08950301403954, 13.40512275695801], zoom = 14) {
    map = L.map('map', {zoomControl: false}).setView(viewpoint, zoom);
    L.tileLayer('https://{s}.tile.openstreetmap.de/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>-Mitwirkende (<a href="https://opendatacommons.org/licenses/odbl/index.html">ODbL</a>, <a href="https://creativecommons.org/licenses/by-sa/2.0/">CC-BY-SA</a>), <a href="https://openstreetmap.org/fixthemap">mitmachen</a>',
        reffererPolicy: 'origin',
        headers: {
            'User-Agent': 'jugendstadtplan'
        }
    }).addTo(map);

    L.control.zoom({position:'bottomright'}).addTo(map);
    map.on('click', onMapClick);
}

var popup = L.popup();
function onMapClick(e) {
    popup
        .setLatLng(e.latlng)
        // The link text is translated by the map template (#21).
        .setContent("<a class=\"btn btn-primary btn-sm\" href=\"/suggestion/?lat=" + e.latlng.lat + "&lng=" + e.latlng.lng + "\">"
                    + (window.suggestLinkText || "Hier einen neuen Ort vorschlagen") + "</a>")
        .openOn(map);
}

function close_toast(btn) {
    ((btn.parentNode).parentNode).removeChild(btn.parentNode);
}
