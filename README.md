# MediaTracker

Vue 3 zeigt die Seiten an. Flask speichert die Benutzerkonten in SQLite.
Registrierung, Anmeldung und Abmeldung funktionieren. Die zwei Ansichten
„Currently watching“ und „All“ sind noch leer. Filme und Serien lassen sich
noch nicht speichern.

## Lokal starten

Du brauchst Python und Node.js (z. B. Node 24). Öffne zwei Terminals im
Ordner dieser README.

### 1. Backend

```powershell
cd mediatracker/backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Unter macOS und Linux verwendest du `python3` und `.venv/bin/python`.
Flask legt beim ersten Start `instance/users.db` an.

### 2. Frontend

```sh
cd mediatracker/frontend
npm ci
npm run dev
```

Öffne die Adresse aus dem Terminal (meist [localhost:5173](http://localhost:5173))
und lege über „Create an account“ ein Konto an. Vite leitet Anfragen an
`/api` an Flask auf Port 5000 weiter.

Beim nächsten Start reichen die letzten Befehle in den beiden Ordnern.

## Wo steht was?

- `backend/app.py` enthält die Benutzertabelle und beide API-Routen.
- `frontend/src/main.js` startet Vue und legt die Seitenadressen fest.
- `App.vue` zeigt die Kopfzeile und die aktuelle Seite an.
- `Account.vue` enthält das gemeinsame Formular für Anmeldung und Registrierung.
- `Library.vue` zeigt die beiden Medienansichten und die Abmeldung.
- `style.css` enthält das gesamte Layout.

Flask prüft das Passwort beim Anmelden. Danach merkt sich der Browser den
Benutzernamen. Für private Medienlisten müsste Flask bei jeder Anfrage
prüfen, wer angemeldet ist.
