# Nordvik IT-support

En webapp der ansatte kan melde inn IT-problemer, og der IT-avdelingen kan følge opp, fordele og løse sakene. Laget som skoleprosjekt i programvareutvikling.

## Skjermbilder

**Innlogging**

![Innloggingssiden](screenshots/innlogging.png)

**Oversikt for administrator**

![Oversikt med ressurser og IT-saker](screenshots/dashboard.png)

## Funksjoner

Appen har innlogging med tre roller:

| Rolle | Kan gjøre |
|---|---|
| **Ansatt** | Registrere nye IT-saker, se registrerte saker og oppdatere status |
| **IT-medarbeider** | Se tildelte og alle registrerte saker, og oppdatere status |
| **Administrator** | Tildele og omfordele saker, vurdere prioritet og vanskelighetsgrad, se ressursoversikt og slette saker |

## Teknologi

- Python og Flask
- SQLite
- HTML og CSS

## Kom i gang

Du trenger Python 3.10 eller nyere. Åpne en terminal i prosjektmappen og kjør:

```bash
py -m venv .venv
.venv\Scripts\activate
pip install Flask==3.1.3
python database.py
python app.py
```

På macOS/Linux bruker du `python3 -m venv .venv` og `source .venv/bin/activate` i stedet for de to første linjene.

Åpne deretter http://127.0.0.1:5000 i nettleseren.

## Demobrukere

| Rolle | Brukernavn | Passord |
|---|---|---|
| Ansatt | `A` | `1234` |
| IT-medarbeider | `AA` | `1234` |
| Administrator | `AAA` | `admin123` |

Velg riktig brukerrolle når du logger inn. Brukerne er bare for testing. Appen er laget for lokal bruk og er ikke klar for produksjon.

## Diagrammer

- [Flytskjema](flytskjema_nordvik_kontor.pdf)
- [Use case-diagram](usecasediagram_nordvik_kontor.pdf)
