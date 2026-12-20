# MediaTracker

Mit MediaTracker führt jeder Benutzer eine eigene Liste mit Filmen und Serien.
Vue 3 zeigt die Liste an. Flask speichert Konten und Einträge in SQLite.

Über „Add media“ trägst du Titel, Typ, Status und Fortschritt ein. Eine Bewertung
von 1 bis 10 ist freiwillig. Filme zählen als eine Folge. Über „Edit“ änderst
du einen Eintrag. Ein Klick auf den Titel öffnet die Details. Dort kannst du
den Eintrag auch löschen.

„All“ zeigt die gesamte Liste. Die anderen Reiter filtern nach „Plan to Watch“,
„Watching“, „On Hold“, „Dropped“ oder „Completed“. Den Status wählst du selbst.

[Start](#lokal-starten) · [Unterseiten](#unterseiten) · [API](#api) · [HTTP-Statuscodes](#http-statuscodes) · [Fehlersuche](#fehlersuche)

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
Flask legt beim ersten Start `instance/users.db` an und ergänzt bei einer
vorhandenen Benutzerdatenbank die Tabelle für Einträge. Nach einem Neustart
von Flask musst du dich erneut anmelden, wenn die Umgebungsvariable
`SECRET_KEY` nicht gesetzt ist. Die gespeicherten Einträge bleiben erhalten.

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

## Aufbau

MediaTracker ist eine Single-Page-Application. Beim Öffnen lädt der Browser
[`index.html`](mediatracker/frontend/index.html). [`main.js`](mediatracker/frontend/src/main.js)
fragt die Sitzung bei Flask ab, startet Vue und wählt über Vue Router die Seite.
[`App.vue`](mediatracker/frontend/src/App.vue) enthält die Kopfzeile, die Navigation,
die Abmeldung und den Platz für die aktuelle Seite (`RouterView`).
[`style.css`](mediatracker/frontend/src/style.css) gilt für alle Seiten.

[`api.js`](mediatracker/frontend/src/api.js) verschickt HTTP-Anfragen per `fetch`
und enthält den sichtbaren Benutzernamen und die fünf Statuswerte.
[`vite.config.js`](mediatracker/frontend/vite.config.js) leitet im Entwicklungsbetrieb
Anfragen unter `/api` an Flask weiter. [`app.py`](mediatracker/backend/app.py)
prüft die Sitzung und die Eingaben und greift über Flask-SQLAlchemy auf SQLite zu.
Ein Benutzer (`User`) kann viele Einträge (`Entry`) besitzen. Flask entnimmt
die Benutzer-ID der signierten Sitzung und setzt damit `Entry.user_id`.

## Unterseiten

Vue Router kennt elf Seitenrouten. `:id` steht für die ID eines Eintrags,
zum Beispiel `/entries/7/edit`. Die erste Spalte enthält die Adressen im Browser.

| Route | Vue-Komponente | Funktion |
|---|---|---|
| `/login` | `Account.vue` | Mit Benutzername oder E-Mail anmelden |
| `/register` | `Account.vue` | Konto anlegen, danach zur Anmeldung wechseln |
| `/all` | `Library.vue` | Alle eigenen Einträge anzeigen |
| `/plantowatch` | `Library.vue` | Plan to Watch |
| `/currentlywatching` | `Library.vue` | Watching |
| `/onhold` | `Library.vue` | On Hold |
| `/dropped` | `Library.vue` | Dropped |
| `/completed` | `Library.vue` | Completed |
| `/entries/new` | `EntryForm.vue` | Eintrag anlegen |
| `/entries/:id` | `Details.vue` | Eintrag ansehen oder nach Bestätigung löschen |
| `/entries/:id/edit` | `EntryForm.vue` | Vorbelegte Felder ändern oder abbrechen |

Ohne Anmeldung sind nur Login und Registrierung zugänglich. Angemeldete
Benutzer gelangen von dort nach `/all`. Die Startadresse `/` und unbekannte
Seitenpfade leiten ebenfalls über `/all` zur passenden Ansicht weiter.
Bei jedem Reiterwechsel lädt Vue die persönliche Liste erneut und filtert
sie im Browser. „All“ ist kein gespeicherter Status.

## API

Die Website nutzt neun Kombinationen aus HTTP-Methode und Pfad auf sechs
Pfadmustern. `{id}` steht für eine numerische ID. Für Anfragen mit Daten
erwartet Flask ein JSON-Objekt mit `Content-Type: application/json`.
Nach dem Login sendet der Browser das Sitzungscookie bei weiteren Anfragen mit.

| Methode und Pfad | Auslöser | Erfolg und Antwort | Erwartbare Fehler |
|---|---|---|---|
| `POST /api/register` | Registrierung absenden | `201` mit `success` und `message`. Anmeldung erfolgt separat. | `400` bei ungültigen oder bereits vergebenen Angaben |
| `POST /api/login` | Login absenden | `200` mit `success`, `username` und Sitzungscookie | `400` ohne lesbares JSON-Objekt, `401` bei fehlenden oder falschen Zugangsdaten |
| `GET /api/session` | App öffnen oder neu laden | `200` mit `{"username":"mia"}` oder `{"username":null}` | Abgemeldet zu sein ist hier ein normaler Zustand. |
| `POST /api/logout` | Log out | `204` ohne Inhalt | Auch ohne vorherige Anmeldung `204` |
| `GET /api/entries` | Listenansicht öffnen | `200` mit alphabetisch sortiertem Array, auch `[]` | `401` |
| `POST /api/entries` | Add media absenden | `201` mit neuem Eintrag einschließlich ID | `400`, `401` |
| `GET /api/entries/{id}` | Details oder Edit öffnen | `200` mit einem Eintrag | `401`, `404` |
| `PATCH /api/entries/{id}` | Save changes | `200` mit dem vollständigen aktualisierten Eintrag | `400`, `401`, `404` |
| `DELETE /api/entries/{id}` | Löschen bestätigen | `204` ohne Inhalt | `401`, `404` |

### Eingaben und Beispiele

Für die Registrierung sind `username` (maximal 80 Zeichen, kein `@`),
`email` (maximal 120 Zeichen) und `password` erforderlich. Beim Login sendet
die Website den Namen oder die E-Mail-Adresse als `username` sowie das
`password`. Die API akzeptiert die E-Mail-Adresse auch im Feld `email`.

Beispiel für `POST /api/entries` nach dem Login:

```json
{
  "title": "Dark",
  "type": "Series",
  "status": "Watching",
  "watched": 3,
  "total": 26,
  "score": 8
}
```

| Feld | Zulässige Werte |
|---|---|
| `title` | 1 bis 200 Zeichen nach Entfernen äußerer Leerzeichen |
| `type` | `Movie` oder `Series` |
| `status` | `Plan to Watch`, `Watching`, `On Hold`, `Dropped` oder `Completed` |
| `watched` | Ganze Zahl von 0 bis einschließlich `total` |
| `total` | Ganze Zahl von 1 bis 2147483647, bei Filmen genau 1 |
| `score` | Optional. Ganze Zahl von 1 bis 10 oder `null` für keine Bewertung |

Beim Anlegen sind alle Felder außer `score` Pflicht. Die Antwort enthält
zusätzlich `id`. Bei `PATCH` reicht ein einzelnes Feld. Die API prüft die
geänderten Werte zusammen mit den gespeicherten Werten. `id` und `user_id`
dürfen bei beiden Anfragen nicht im JSON stehen.

Hat der neue Eintrag die ID 1, erhöht `PATCH /api/entries/1` mit
`{"watched":4}` den Fortschritt im Beispiel auf 4 von 26. Die Antwort
mit `200 OK` enthält wieder alle Felder:

```json
{"id":1,"title":"Dark","type":"Series","status":"Watching","watched":4,"total":26,"score":8}
```

## HTTP-Statuscodes

| Code | Bedeutung in MediaTracker | Was prüfen? |
|---|---|---|
| `200 OK` | Abfrage, Anmeldung oder Änderung erfolgreich | JSON-Antwort lesen. Eine leere Liste ist gültig. |
| `201 Created` | Konto oder Eintrag angelegt | Bei Einträgen die zurückgegebene ID verwenden. |
| `204 No Content` | Abmeldung oder Löschen erfolgreich | Der Antwortkörper ist leer. Kein JSON parsen. |
| `400 Bad Request` | JSON fehlt, Feld ungültig oder Registrierung doppelt | `message`, Inhaltstyp und gesendete Felder prüfen. |
| `401 Unauthorized` | Login fehlgeschlagen oder Sitzung fehlt | Zugangsdaten, Sitzungscookie und eventuellen Backend-Neustart prüfen. |
| `404 Not Found` | API-Pfad unbekannt oder ID in der eigenen Liste nicht vorhanden | Pfad, ID und Konto prüfen. Ein fremder Eintrag liefert dieselbe Antwort wie ein fehlender. |
| `405 Method Not Allowed` | Pfad bekannt, HTTP-Methode unzulässig | `Allow`-Header prüfen. Zum Ändern `PATCH` statt `PUT` verwenden. |
| `500 Internal Server Error` | Unerwarteter Fehler im Backend | Flask-Terminal und Fehlermeldung zum Zeitpunkt der Anfrage prüfen. |

Für `400`, `401` und `404` liefert Flask ein JSON-Objekt. Beispiel für
`PATCH /api/entries/1` mit `{"watched":27}` bei 26 Folgen und bestehender Sitzung:

```json
{"success":false,"message":"Progress must be a whole number between zero and the total."}
```

Bei `405` und `500` antwortet Flask derzeit standardmäßig mit HTML. Vue zeigt
dann eine allgemeine Fehlermeldung. Der Netzwerk-Tab enthält den tatsächlichen Code.

## Fehlersuche

1. Im Browser die Entwicklertools öffnen und unter **Network / Netzwerk** nach `/api/` filtern.
2. Aktion ausführen. Fehlt die Anfrage, zuerst die Formularvalidierung und die Konsole prüfen.
3. Methode, URL und Status ansehen. Unter **Payload** stehen die gesendeten Daten, unter **Response** die Antwort.
4. Beim Speichern zuerst `POST` oder `PATCH` prüfen. Danach ruft die Detailseite den Eintrag mit einem eigenen `GET` ab.
5. Bei Verbindungsfehlern prüfen, ob Vite und Flask laufen. Ohne HTTP-Antwort gibt es keinen Statuscode von Flask.

**Mögliche spätere Verbesserung.** Aktuell unterscheidet der Meldungstext mehrere
Arten von `400`. Eine feinere Aufteilung wäre `409 Conflict` für doppelte Kontodaten,
`415 Unsupported Media Type` für einen falschen Inhaltstyp und
`422 Unprocessable Content` für lesbares JSON mit ungültigen Feldwerten.
Fehlerhaftes JSON bliebe `400`. Diese drei zusätzlichen Codes sind derzeit
nicht implementiert. Siehe [HTTP Semantics, RFC 9110 § 15](https://www.rfc-editor.org/rfc/rfc9110.html#section-15).
