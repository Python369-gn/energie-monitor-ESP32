"""AME Energy Monitor — seules les mesures MQTT reçues alimentent l'écran."""

from collections import deque
from datetime import datetime
from threading import Lock
from time import monotonic

import paho.mqtt.client as mqtt
import streamlit as st

BROKER = "test.mosquitto.org"
TOPIC = "ame/guinee/6222dccd-ad75-47de-871a-0a2f2e794c67/watts"
SEUIL = 2000
DELAI = 8  # secondes sans mesure avant de signaler une perte de contact


@st.cache_resource
def ecouter():
    # Une seule connexion pour toutes les actualisations de Streamlit.
    mesures = deque(maxlen=60)
    verrou = Lock()

    def connexion(client, userdata, flags, raison, properties):
        if not raison.is_failure:
            client.subscribe(TOPIC)

    def reception(client, userdata, message):
        # Le broker est public. Ignorer les anciens messages et les valeurs invalides.
        valeur = message.payload
        if message.retain or len(valeur) > 4 or not valeur.isdigit():
            return
        watts = int(valeur)
        if watts <= 3000:
            with verrou:
                mesures.append((monotonic(), datetime.now(), watts))

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = connexion
    client.on_message = reception
    client.connect_async(BROKER, 1883, keepalive=15)
    client.loop_start()  # Paho reçoit en arrière-plan et gère la reconnexion.
    return client, mesures, verrou


def afficher_watts(valeur):
    return f"{valeur:,.0f} W".replace(",", " ")


st.set_page_config(page_title="AME GUINEA ENERGY", page_icon="🌿")
st.markdown("""
<style>
.stApp {background: #f4faf6; color: #123e30; color-scheme: light}
header[data-testid="stHeader"] {display: none}
.stMainBlockContainer {padding-top: 1.5rem; max-width: 980px}
[data-testid="stMetric"] {background: white; border: 1px solid #d6e8de;
    border-radius: 16px; padding: 14px 18px; color: #086443}
</style>
<div style="background:#07553d;color:white;border-radius:18px;padding:24px 28px">
<div style="letter-spacing:2px;font-size:12px;color:#a6f1cc">GUINÉE · MAÎTRISE DE L’ÉNERGIE</div>
<div style="font-size:clamp(24px,4vw,36px);font-weight:700">GUINEA ENERGY MONITOR</div>
Mesures électriques simulées · ESP32 virtuel sur Wokwi</div>
""", unsafe_allow_html=True)

client, mesures, verrou = ecouter()


@st.fragment(run_every=1)
def tableau():
    with verrou:
        historique = list(mesures)

    connecte = client.is_connected()
    actif = connecte and historique and monotonic() - historique[-1][0] < DELAI
    if not connecte:
        st.warning("Connexion au broker MQTT en cours… Capteur indisponible.")
    elif not historique:
        st.info("MQTT connecté · En attente du capteur. Lancez la simulation Wokwi.")
    elif not actif:
        st.warning("MQTT connecté · Capteur silencieux depuis au moins 8 secondes.")
    else:
        st.success("Capteur en ligne · MQTT connecté")

    valeurs = [m[2] for m in historique]
    a, b, c = st.columns(3)
    a.metric("Puissance instantanée", afficher_watts(valeurs[-1]) if actif else "—")
    b.metric("Moyenne", afficher_watts(sum(valeurs) / len(valeurs)) if valeurs else "—")
    c.metric("Maximum", afficher_watts(max(valeurs)) if valeurs else "—")

    if actif and valeurs[-1] > SEUIL:
        st.error(f"Surconsommation · {afficher_watts(valeurs[-1] - SEUIL)} au-dessus du seuil de 2 000 W.")
    elif actif:
        st.write("🟢 Puissance dans la limite de 2 000 W.")

    st.subheader("Évolution de la puissance")
    if historique:
        st.caption(f"Dernière réception à {historique[-1][1]:%H:%M:%S} · "
                   f"Mesures prises en compte : {len(valeurs)} / 60")
        st.vega_lite_chart(
            {"Heure": [m[1] for m in historique], "Watts": valeurs},
            {
                "height": 230,
                "mark": {"type": "line", "point": True, "color": "#171F1C"},
                "encoding": {
                    "x": {"field": "Heure", "type": "temporal",
                          "axis": {"format": "%H:%M:%S", "tickCount": 5}},
                    "y": {"field": "Watts", "type": "quantitative",
                          "title": "Puissance (W)", "scale": {"domain": [0, 3000]},
                          "axis": {"format": "d"}},
                },
            },
            width="stretch",
        )
    else:
        st.caption("Le graphique apparaîtra à la réception des mesures. Seuil d’alerte à 2 000 W.")


tableau()
