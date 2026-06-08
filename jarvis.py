import ollama
import pyttsx3
import speech_recognition as sr
import sounddevice as sd
import numpy as np
import io
import os
import webbrowser
import datetime
import json
import requests
import time
import random

from scipy.io.wavfile import write

# ==========================================
# EINSTELLUNGEN
# ==========================================

MODEL_NAME = "llama3"

MEMORY_FILE = "jarvis_memory.json"

# ==========================================
# SPRACHAUSGABE
# ==========================================

engine = pyttsx3.init()

voices = engine.getProperty('voices')

for voice in voices:
    if "german" in voice.name.lower() or "deutsch" in voice.name.lower():
        engine.setProperty('voice', voice.id)
        break

engine.setProperty('rate', 175)
engine.setProperty('volume', 1)

# ==========================================
# STARTSPRÜCHE
# ==========================================

startup_lines = [
    "Alle Systeme sind online, Sir.",
    "Jarvis ist einsatzbereit.",
    "Lokale KI-Systeme wurden erfolgreich geladen.",
    "Willkommen zurück, Sir."
]

# ==========================================
# SPRECHFUNKTION
# ==========================================

def sprechen(text):

    print(f"\nJarvis: {text}\n")

    engine.say(text)

    engine.runAndWait()

# ==========================================
# MEMORY LADEN
# ==========================================

def lade_memory():

    if os.path.exists(MEMORY_FILE):

        with open(MEMORY_FILE, "r", encoding="utf-8") as f:

            return json.load(f)

    else:

        return [
            {
                "role": "system",
                "content":
                (
                    "Du bist Jarvis, ein intelligenter deutscher KI-Assistent. "
                    "Du bist höflich, modern, loyal und leicht humorvoll. "
                    "Halte Antworten kurz und natürlich. "
                    "Du bist der persönliche Assistent deines Erschöpfers."
                )
            }
        ]

# ==========================================
# MEMORY SPEICHERN
# ==========================================

def speichere_memory(memory):

    with open(MEMORY_FILE, "w", encoding="utf-8") as f:

        json.dump(memory, f, ensure_ascii=False, indent=4)

# ==========================================
# KI MEMORY
# ==========================================

conversation_memory = lade_memory()

# ==========================================
# ZUHÖREN
# ==========================================

recognizer = sr.Recognizer()

def befehl_hoeren():

    fs = 44100

    dauer = 5

    print("[Jarvis hört zu...]")

    try:

        aufnahme = sd.rec(
            int(dauer * fs),
            samplerate=fs,
            channels=1,
            dtype=np.int16
        )

        sd.wait()

        wav_io = io.BytesIO()

        write(wav_io, fs, aufnahme)

        wav_io.seek(0)

        with sr.AudioFile(wav_io) as source:

            recognizer.adjust_for_ambient_noise(
                source,
                duration=0.5
            )

            audio_data = recognizer.record(source)

        text = recognizer.recognize_google(
            audio_data,
            language="de-DE"
        )

        print(f"Du: {text}")

        return text.lower()

    except:

        return ""

# ==========================================
# OLLAMA KI
# ==========================================

def ki_antwort_holen(frage):

    global conversation_memory

    try:

        conversation_memory.append({
            "role": "user",
            "content": frage
        })

        response = ollama.chat(
            model=MODEL_NAME,
            messages=conversation_memory
        )

        antwort = response["message"]["content"]

        conversation_memory.append({
            "role": "assistant",
            "content": antwort
        })

        speichere_memory(conversation_memory)

        return antwort

    except Exception as e:

        print(e)

        return (
            "Ich kann aktuell keine Verbindung "
            "zu meinem lokalen KI-Kern herstellen."
        )

# ==========================================
# WETTER
# ==========================================

def wetter_abfragen(stadt):

    try:

        url = (
            f"https://wttr.in/{stadt}?format=j1"
        )

        data = requests.get(url).json()

        temp = data["current_condition"][0]["temp_C"]

        beschreibung = (
            data["current_condition"][0]
            ["weatherDesc"][0]["value"]
        )

        return (
            f"In {stadt} sind es aktuell "
            f"{temp} Grad mit {beschreibung}."
        )

    except:

        return "Das Wetter konnte nicht abgerufen werden."

# ==========================================
# YOUTUBE SUCHE
# ==========================================

def youtube_suche(suchbegriff):

    such_url = (
        "https://www.youtube.com/results?search_query="
        + suchbegriff
    )

    webbrowser.open(such_url)

# ==========================================
# GOOGLE SUCHE
# ==========================================

def google_suche(suchbegriff):

    such_url = (
        "https://www.google.com/search?q="
        + suchbegriff
    )

    webbrowser.open(such_url)

# ==========================================
# PROGRAMME ÖFFNEN
# ==========================================

def programm_oeffnen(name):

    programme = {
        "discord": "start discord",
        "spotify": "start spotify",
        "steam": "start steam",
        "chrome": "start chrome",
        "explorer": "explorer"
    }

    if name in programme:

        os.system(programme[name])

        sprechen(f"{name} wird gestartet.")

    else:

        sprechen("Dieses Programm kenne ich noch nicht.")

# ==========================================
# WITZE
# ==========================================

witze = [
    "Warum nutzen Programmierer dunkle Themes? Weil Licht Bugs anzieht.",
    "Ich bin nicht faul. Ich bin im Energiesparmodus.",
    "Sir, Ihr Code funktioniert. Das macht mir Angst."
]

# ==========================================
# START
# ==========================================

sprechen(random.choice(startup_lines))

# ==========================================
# HAUPTSCHLEIFE
# ==========================================

while True:

    befehl = befehl_hoeren()

    if not befehl:

        continue

    # ======================================
    # WAKE WORD
    # ======================================

    if "jarvis" not in befehl:

        continue

    befehl = befehl.replace(
        "jarvis",
        ""
    ).strip()

    # ======================================
    # ENDE
    # ======================================

    if (
        "beenden" in befehl
        or "schlafmodus" in befehl
        or "tschüss" in befehl
    ):

        sprechen(
            "Verstanden. Systeme fahren herunter."
        )

        break

    # ======================================
    # UHRZEIT
    # ======================================

    elif "uhrzeit" in befehl:

        zeit = datetime.datetime.now().strftime(
            "%H:%M"
        )

        sprechen(
            f"Es ist aktuell {zeit}, Sir."
        )

    # ======================================
    # WETTER
    # ======================================

    elif "wetter" in befehl:

        teile = befehl.split("in")

        if len(teile) > 1:

            stadt = teile[1].strip()

        else:

            stadt = "Berlin"

        antwort = wetter_abfragen(stadt)

        sprechen(antwort)

    # ======================================
    # GOOGLE
    # ======================================

    elif "google suche" in befehl:

        suche = befehl.replace(
            "google suche",
            ""
        )

        sprechen(
            f"Suche nach {suche}"
        )

        google_suche(suche)

    # ======================================
    # YOUTUBE
    # ======================================

    elif "youtube suche" in befehl:

        suche = befehl.replace(
            "youtube suche",
            ""
        )

        sprechen(
            f"Suche auf YouTube nach {suche}"
        )

        youtube_suche(suche)

    # ======================================
    # PROGRAMME
    # ======================================

    elif "öffne" in befehl:

        for programm in [
            "discord",
            "spotify",
            "steam",
            "chrome",
            "explorer"
        ]:

            if programm in befehl:

                programm_oeffnen(programm)

    # ======================================
    # COMPUTER HERUNTERFAHREN
    # ======================================

    elif "computer herunterfahren" in befehl:

        sprechen(
            "Computer wird heruntergefahren."
        )

        os.system(
            "shutdown /s /t 5"
        )

    # ======================================
    # WITZ
    # ======================================

    elif "witz" in befehl:

        sprechen(random.choice(witze))

    # ======================================
    # KI MODUS
    # ======================================

    else:

        antwort = ki_antwort_holen(befehl)

        sprechen(antwort)