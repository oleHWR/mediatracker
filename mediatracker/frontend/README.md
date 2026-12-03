## Installation & Einrichtung

Da es sich um eine Full-Stack-Anwendung handelt, müssen **Backend** und **Frontend** separat eingerichtet und in zwei getrennten Terminal-Fenstern gestartet werden.

### 1. Repository klonen

Lade den Quellcode von GitHub herunter und wechsle in das Projektverzeichnis:

```
git clone https://github.com/oleHWR/mediatracker.git
cd mediatracker

```

*(Hinweis: Falls sich der Projektcode in einem weiteren Unterordner `mediatracker` befindet, wechsle mit `cd mediatracker` eine Ebene tiefer.)*

### 1. Backend einrichten & starten (Flask)

Öffne ein **erstes Terminal** im Hauptverzeichnis des Projekts:

1. **In den Backend-Ordner wechseln:**

   ```
   cd backend
   
   ```

2. **Virtuelle Umgebung (`venv`) erstellen:**

   * **Windows:**

     ```
     python -m venv venv
     
     ```

   * **macOS / Linux:**

     ```
     python3 -m venv venv
     
     ```

3. **Virtuelle Umgebung aktivieren:**

   * **Windows (PowerShell):**

     ```
     .\venv\Scripts\Activate
     
     ```

   * **Windows (CMD):**

     ```
     venv\Scripts\activate.bat
     
     ```

   * **macOS / Linux:**

     ```
     source venv/bin/activate
     
     ```

4. **flask installieren:**
   
   ```
   pip install flask flask-sqlalchemy flask-cors werkzeug
   
   ```

5. **Backend-Server starten:**

   ```
   python app.py
   
   ```
   
### 2. Frontend einrichten & starten (Vue 3)

Öffne ein **zweites Terminal** im Hauptverzeichnis des Projekts (mediatracker/frontend/frontend):

1. **Abhängigkeiten installieren:**

   ```
   cd mediatracker/frontend/frontend
   npm install
   
   ```

2. **Entwicklungsserver starten:**

   ```
   npm run dev
   
   ```

   *Vite startet nun das Frontend und zeigt dir im Terminal die lokale Adresse an (standardmäßig `http://localhost:5173`).*

## 3. Projektstruktur (Überblick)

```
mediatracker/
├── backend/                # Python / Flask API & Datenbank-Logik
│   ├── app.py              # Hauptanwendung & API-Routen
│   └── instance/           # Enthält die generierte SQLite-Datenbank
├── frontend/               # html, css, vue
│   ├── src/                # Vue 3 Frontend Quellcode
│   |   ├── public/         # icon als ico
│   |   ├── assets/         # stylesheets und icon-bild
│   |   ├── components/     # Wiederverwendbare UI-Komponenten (z. B. Header)
│   |   ├── router/         # Vue Router Konfiguration & Navigation Guards
│   |   ├── sites/          # Einzelne Ansichten / Unterseiten (Login, Watchlist, All, etc.)
│   |   ├── App.vue         # Haupt-Layout & globale Navigation
│   |   └── main.ts         # Einstiegspunkt der Vue-App
├── .gitignore              # Schließt venv, node_modules & Datenbanken aus
└── README.md               # Projektdokumentation & Startanleitung

```
