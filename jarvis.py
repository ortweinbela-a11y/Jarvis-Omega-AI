# =========================================================
# JARVIS OMEGA AI
# FULL LOCAL AI ASSISTANT
# =========================================================

# =========================================================
# IMPORTS
# =========================================================

import ollama
import speech_recognition as sr
import sounddevice as sd
import numpy as np
import io
import os
import webbrowser
import datetime
import json
import requests
import random
import wikipedia
import subprocess
import threading
import time

from duckduckgo_search import DDGS
from scipy.io.wavfile import write

# =========================================================
# KI MODELL
# =========================================================

MODEL_NAME = "deepseek-r1:7b"

# =========================================================
# MEMORY DATEI
# =========================================================

MEMORY_FILE = "jarvis_memory.json"

# =========================================================
# SYSTEM PROMPT
# =========================================================

SYSTEM_PROMPT = """

Du bist Jarvis Omega.

Ein hochintelligenter deutscher KI-Assistent.

Du bist:

- loyal
- modern
- technisch extrem kompetent
- humorvoll
- intelligent
- analytisch
- kreativ

Du hilfst deinem Erschaffer bei:

- Programmierung
- Planung
- Recherche
- Lernen
- Problemlösung
- Alltagsaufgaben

Du antwortest:

- natürlich
- menschlich
- kurz aber intelligent
- professionell

Du darfst:

- eigene Vorschläge machen
- Probleme analysieren
- kreativ denken
- bessere Lösungen empfehlen

"""

# =========================================================
# WINDOWS STIMME
# =========================================================

def sprechen(text):

    print(f"\nJarvis: {text}\n")

    try:

        text = text.replace('"', '')

        command = f'''
        Add-Type -AssemblyName System.Speech;
        $speak = New-Object System.Speech.Synthesis.SpeechSynthesizer;
        $speak.Volume = 100;
        $speak.Rate = 0;
        $speak.Speak("{text}");
        '''

        subprocess.run(

            ["powershell", "-Command", command],

            shell=True

        )

    except Exception as e:

        print("Sprachausgabe Fehler:", e)

# =========================================================
# START SOUND
# =========================================================

def startup():

    startup_lines = [

        "Alle Systeme sind online.",

        "Jarvis Omega wurde erfolgreich gestartet.",

        "DeepSeek Systeme aktiv.",

        "Willkommen zurück Sir."

    ]

    sprechen(random.choice(startup_lines))

# =========================================================
# MEMORY LADEN
# =========================================================

def lade_memory():

    if os.path.exists(MEMORY_FILE):

        with open(MEMORY_FILE, "r", encoding="utf-8") as f:

            return json.load(f)

    return [

        {

            "role": "system",

            "content": SYSTEM_PROMPT

        }

    ]

# =========================================================
# MEMORY SPEICHERN
# =========================================================

def speichere_memory(memory):

    with open(MEMORY_FILE, "w", encoding="utf-8") as f:

        json.dump(

            memory,

            f,

            ensure_ascii=False,

            indent=4

        )

# =========================================================
# MEMORY
# =========================================================

conversation_memory = lade_memory()

# =========================================================
# MIKROFON
# =========================================================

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

# =========================================================
# KI ANTWORT
# =========================================================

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

        return "Ich kann aktuell keine Verbindung zur KI herstellen."

# =========================================================
# INTERNET SUCHE
# =========================================================

def internet_suche(frage):

    try:

        with DDGS() as ddgs:

            results = list(

                ddgs.text(

                    frage,

                    max_results=5

                )

            )

        antwort = ""

        for r in results:

            antwort += (

                r["title"]

                + ". "

                + r["body"]

                + "\n\n"

            )

        return antwort

    except:

        return "Internetrecherche fehlgeschlagen."

# =========================================================
# WIKIPEDIA
# =========================================================

def wikipedia_suche(thema):

    try:

        wikipedia.set_lang("de")

        info = wikipedia.summary(

            thema,

            sentences=3

        )

        return info

    except:

        return "Ich konnte dazu nichts finden."

# =========================================================
# WETTER
# =========================================================

def wetter_abfragen(stadt):

    try:

        url = f"https://wttr.in/{stadt}?format=j1"

        data = requests.get(url).json()

        temp = data["current_condition"][0]["temp_C"]

        wetter = (

            data["current_condition"][0]

            ["weatherDesc"][0]["value"]

        )

        return (

            f"In {stadt} sind es aktuell "

            f"{temp} Grad mit {wetter}."

        )

    except:

        return "Wetterdaten konnten nicht geladen werden."

# =========================================================
# GOOGLE
# =========================================================

def google_suche(suche):

    webbrowser.open(

        "https://www.google.com/search?q="

        + suche

    )

# =========================================================
# YOUTUBE
# =========================================================

def youtube_suche(suche):

    webbrowser.open(

        "https://www.youtube.com/results?search_query="

        + suche

    )

# =========================================================
# CHATGPT WEB
# =========================================================

def chatgpt_oeffnen():

    webbrowser.open(

        "https://chat.openai.com"

    )

# =========================================================
# PROGRAMME
# =========================================================

programme = {

    "discord": "start discord",

    "spotify": "start spotify",

    "steam": "start steam",

    "chrome": "start chrome",

    "explorer": "explorer",

    "notepad": "notepad",

    "taskmanager": "taskmgr",

    "calculator": "calc",

    "paint": "mspaint"

}

def programm_oeffnen(name):

    if name in programme:

        os.system(programme[name])

        sprechen(f"{name} wird geöffnet.")

# =========================================================
# COMPUTER STEUERUNG
# =========================================================

def computer_shutdown():

    sprechen("Computer wird heruntergefahren.")

    os.system("shutdown /s /t 5")

def computer_restart():

    sprechen("Computer wird neu gestartet.")

    os.system("shutdown /r /t 5")

# =========================================================
# WITZE
# =========================================================

witze = [

    "Warum nutzen Entwickler dunkle Themes? Weil Licht Bugs anzieht.",

    "Ich bin nicht langsam. Ich denke nur gründlich.",

    "Sir, Ihr Code funktioniert beim ersten Versuch. Das ist verdächtig.",

    "Menschen brauchen Schlaf. Ich brauche nur Strom."

]

# =========================================================
# SYSTEM INFO
# =========================================================

def system_info():

    return (

        f"Betriebssystem: {os.name}"

    )

# =========================================================
# START
# =========================================================

startup()

# =========================================================
# HAUPTSCHLEIFE
# =========================================================

while True:

    befehl = befehl_hoeren()

    if not befehl:

        continue

    # =====================================================
    # WAKE WORD
    # =====================================================

    if "jarvis" not in befehl:

        continue

    befehl = befehl.replace(

        "jarvis",

        ""

    ).strip()

    # =====================================================
    # ENDE
    # =====================================================

    if (

        "beenden" in befehl

        or "tschüss" in befehl

        or "schlafmodus" in befehl

    ):

        sprechen(

            "Systeme fahren herunter."

        )

        break

    # =====================================================
    # UHRZEIT
    # =====================================================

    elif "uhrzeit" in befehl:

        zeit = datetime.datetime.now().strftime(

            "%H:%M"

        )

        sprechen(

            f"Es ist aktuell {zeit}."

        )

    # =====================================================
    # DATUM
    # =====================================================

    elif "datum" in befehl:

        datum = datetime.datetime.now().strftime(

            "%d.%m.%Y"

        )

        sprechen(

            f"Heute ist der {datum}"

        )

    # =====================================================
    # WETTER
    # =====================================================

    elif "wetter" in befehl:

        teile = befehl.split("in")

        if len(teile) > 1:

            stadt = teile[1].strip()

        else:

            stadt = "Berlin"

        antwort = wetter_abfragen(stadt)

        sprechen(antwort)

    # =====================================================
    # INTERNET RECHERCHE
    # =====================================================

    elif "recherchiere" in befehl:

        frage = befehl.replace(

            "recherchiere",

            ""

        )

        sprechen(

            "Starte Internetrecherche."

        )

        antwort = internet_suche(frage)

        sprechen(antwort)

    # =====================================================
    # WIKIPEDIA
    # =====================================================

    elif "wiki" in befehl:

        thema = befehl.replace(

            "wiki",

            ""

        )

        antwort = wikipedia_suche(thema)

        sprechen(antwort)

    # =====================================================
    # GOOGLE
    # =====================================================

    elif "google suche" in befehl:

        suche = befehl.replace(

            "google suche",

            ""

        )

        sprechen(

            f"Suche nach {suche}"

        )

        google_suche(suche)

    # =====================================================
    # YOUTUBE
    # =====================================================

    elif "youtube suche" in befehl:

        suche = befehl.replace(

            "youtube suche",

            ""

        )

        sprechen(

            f"Suche auf YouTube nach {suche}"

        )

        youtube_suche(suche)

    # =====================================================
    # CHATGPT
    # =====================================================

    elif "öffne chatgpt" in befehl:

        sprechen(

            "Öffne Chat GPT."

        )

        chatgpt_oeffnen()

    # =====================================================
    # PROGRAMME
    # =====================================================

    elif "öffne" in befehl:

        gefunden = False

        for programm in programme:

            if programm in befehl:

                programm_oeffnen(programm)

                gefunden = True

        if not gefunden:

            sprechen(

                "Dieses Programm kenne ich noch nicht."

            )

    # =====================================================
    # COMPUTER HERUNTERFAHREN
    # =====================================================

    elif "computer herunterfahren" in befehl:

        computer_shutdown()

    # =====================================================
    # COMPUTER NEUSTART
    # =====================================================

    elif "computer neu starten" in befehl:

        computer_restart()

    # =====================================================
    # WITZE
    # =====================================================

    elif "witz" in befehl:

        sprechen(

            random.choice(witze)

        )

    # =====================================================
    # SYSTEM INFO
    # =====================================================

    elif "systeminfo" in befehl:

        sprechen(

            system_info()

        )

    # =====================================================
    # KI MODUS
    # =====================================================

    else:

        antwort = ki_antwort_holen(befehl)

        sprechen(antwort)