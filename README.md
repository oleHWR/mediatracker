# MediaTracker

Mit MediaTracker verwaltest du deine Filme und Serien. Du kannst Einträge anlegen,
bearbeiten und löschen, den Status und die Anzahl gesehener Folgen festhalten
und Titel mit 1 bis 10 Punkten bewerten.

## Installation und Start

Du brauchst Python und Node.js mit npm (z. B. Node 24). Öffne zwei Terminals
im Hauptordner des Projekts.

**1. Backend starten**

```powershell
cd mediatracker/backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Unter macOS und Linux verwendest du `python3` und `.venv/bin/python`.
Beim Update von Version 1.0 den Installationsbefehl mit `pip` erneut ausführen.

**2. Frontend starten**

```sh
cd mediatracker/frontend
npm ci
npm run dev
```

Öffne die Adresse aus dem zweiten Terminal (meist [localhost:5173](http://localhost:5173))
und lege ein Konto an. Für weitere Starts reicht der letzte Befehl im jeweiligen Ordner.

## Aufbau

- **Frontend** · Vue 3 und Vue Router steuern die Seiten in `mediatracker/frontend/src`.
- **Backend** · Flask verarbeitet die API-Anfragen in `mediatracker/backend/app.py`. Vite leitet `/api` an Port 5000 weiter.
- **Datenbank** · Flask legt die SQLite-Datei `mediatracker/backend/instance/users.db` beim ersten Start an.

## Unterseiten

| Route | Funktion |
|---|---|
| `/login` | Mit Benutzername oder E-Mail anmelden |
| `/register` | Konto anlegen |
| `/all` | Alle eigenen Einträge |
| `/plantowatch` | Plan to Watch |
| `/currentlywatching` | Watching |
| `/onhold` | On Hold |
| `/dropped` | Dropped |
| `/completed` | Completed |
| `/entries/new` | Eintrag anlegen |
| `/entries/:id` | Details anzeigen oder Eintrag löschen |
| `/entries/:id/edit` | Eintrag bearbeiten |

## API

Die API erwartet Formulardaten als JSON. Alle Zugriffe auf `/api/entries` erfordern eine Anmeldung.

| Methode und Pfad | Funktion | Erfolg | Mögliche Fehler |
|---|---|---|---|
| `POST /api/register` | Konto erstellen | 201 | 400, 409, 415, 422 |
| `POST /api/login` | Anmelden | 200 | 400, 401, 415, 422 |
| `GET /api/session` | Aktuellen Benutzernamen oder `null` abrufen | 200 | — |
| `POST /api/logout` | Abmelden | 204 | — |
| `GET /api/entries` | Eigene Liste abrufen | 200 | 401 |
| `POST /api/entries` | Eintrag erstellen | 201 | 400, 401, 415, 422 |
| `GET /api/entries/{id}` | Eintrag abrufen | 200 | 401, 404 |
| `PATCH /api/entries/{id}` | Eintrag ändern | 200 | 400, 401, 404, 415, 422 |
| `DELETE /api/entries/{id}` | Eintrag löschen | 204 | 401, 404 |

## HTTP-Statuscodes

| Code | Bedeutung |
|---|---|
| 200 | Anfrage erfolgreich, Antwort enthält JSON |
| 201 | Konto oder Eintrag erstellt |
| 204 | Aktion erfolgreich, Antwort ohne Inhalt |
| 400 | Anfragekörper leer oder JSON fehlerhaft |
| 401 | Falsche Zugangsdaten oder fehlende Sitzung |
| 404 | Pfad unbekannt oder Eintrag in der eigenen Liste nicht vorhanden |
| 405 | HTTP-Methode für diesen Pfad nicht erlaubt |
| 409 | Benutzername oder E-Mail bereits vergeben |
| 415 | Falscher oder fehlender Inhaltstyp, erwartet wird `application/json` |
| 422 | JSON lesbar, aber Felder oder Werte fehlen oder sind ungültig |
| 500 | Interner Serverfehler |
