NORDVIK IT-SUPPORTSYSTEM – FLASK-WEBAPP MED SQLITE-DATABASE


INNLOGGINGSOPPLYSNINGER

Vanlig ansatt:
- Brukernavn: A
- Passord: 1234
- Det finnes også brukere fra B til O med samme passord.

IT-medarbeider:
- Brukernavn: AA
- Passord: 1234
- Det finnes også brukere BB, CC, DD og EE med samme passord.

Administrator:
- Brukernavn: AAA
- Passord: admin123






HOVEDDOKUMENTER TIL VURDERING

1. Op_8_IT-support_Beskrivelse 08.12.2026.docx
2. flytskjema_nordvik_kontor.pdf
3. usecasediagram_nordvik_kontor.pdf


PROSJEKTSTRUKTUR

- HTML-filene ligger i mappen templates.
- CSS-filen ligger i mappen static.
- De to bildene div_left og div_right lastes fra mappen images, som ligger inne i static-mappen.




INSTALLASJON OG OPPSTART

1. Installer Python versjon 3.10 eller nyere.

2. Åpne en terminal i prosjektmappen.

3. Opprett og aktiver et virtuelt miljø (anbefales):

   Windows:
   py -m venv .venv
   .venv\Scripts\activate

   macOS/Linux:
   python3 -m venv .venv
   source .venv/bin/activate

4. INSTALLERE NØDVENDIGE PAKKER:

   Applikasjonen bruker Flask som webserver og rammeverk.

   Før du starter applikasjonen, må Flask installeres med følgende kommando i terminalen:

   pip install Flask==3.1.3


5. Initialiser SQLite-databasen dersom den ikke allerede er opprettet:
   python database.py

6. Start Flask-applikasjonen:
   python app.py

7. Åpne følgende adresse i nettleseren:
   http://127.0.0.1:5000





DATABASE

- Applikasjonen bruker SQLite som databasesystem.
- Databasefilen heter it_support.db og ligger i prosjektmappen.
- Databasen inneholder tabellene users og problems.
- Brukerkontoer og IT-saker lagres i databasen.
- Dataene beholdes selv om Flask-serveren stoppes eller startes på nytt, så lenge databasefilen beholdes.
- Tabellen sqlite_sequence opprettes automatisk av SQLite for å holde oversikt over ID-numre som bruker AUTOINCREMENT.


VIKTIG INFORMASJON

- Ikke slett it_support.db dersom du ønsker å beholde eksisterende brukerkontoer og IT-saker.
- Demo-brukerne og passordene er beregnet på testing, ikke produksjonsbruk.
- Passord lagres ved hjelp av hashing når brukere logger inn.
- Endre app.secret_key i Flask-applikasjonen til en sikker og privat verdi før eventuell publisering eller produksjonssetting.
- Applikasjonen er utviklet for lokal utvikling og testing.
