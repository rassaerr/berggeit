# Berggeit

Een statische website met verhalen over fietsen, lopen, bergen en reizen. De oorspronkelijke jaarpagina's blijven op hun bestaande adressen beschikbaar. De voormalige homepage met verhalen uit 2025 staat nu op `verhalen-2025.html`; de oorspronkelijke planning staat nog steeds op `2025.html`.

De homepage en de navigatie zijn in Brits Engels. De verhalen en hun titels
blijven in de oorspronkelijke taal; de zoekfunctie doorzoekt die originele titels.

## Lokaal bekijken

Start vanuit deze map een lokale webserver:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open `http://localhost:8000/` op dezelfde computer, of gebruik een SSH-tunnel/VS Code-portforwarding vanaf een andere computer. De jaarpagina's werken ook zonder JavaScript; de zoekfunctie heeft JavaScript en een webserver nodig.

## Verhalen en zoekindex

De bestaande jaarpagina's zijn gewone HTML-bestanden. Na het toevoegen of wijzigen van een titel op een jaarpagina:

```sh
python3 tools/build_archive.py
python3 -m unittest discover -s tests
```

Het script voegt ontbrekende verhaalankers toe en werkt `data/archive.json` bij. Bestaande ankers blijven behouden. De activiteitsfilters zijn een automatische indeling op basis van de titel; controleer ze bij twijfel. Voeg nieuwe jaren ook toe aan `page_paths()` in het script en aan de jaarlinks op de homepage.

Fotogalerijen tonen foto's volledig en in hun oorspronkelijke verhoudingen; selecteer een foto om het originele beeld groter te bekijken. Met JavaScript uit blijven de foto's zichtbaar en de video's responsief; de fotoweergave en de oorspronkelijke videoverhoudingen worden met JavaScript verbeterd. Bestaande fotolinks en Strava-embeds blijven ongewijzigd.

De Chennai-verhalen staan op hun oorspronkelijke adressen en zijn bereikbaar via `chennai_index.htm`. De oorspronkelijke tekst en lokale afbeeldingen blijven bewaard; Flickr-foto's en albumlinks zijn verwijderd. Externe video's blijven afhankelijk van YouTube.

## Publiceren met GitHub Pages

1. Maak een lege GitHub-repository. Controleer vóór de eerste push de inhoud en de rechten op foto's, video's en andere materialen.
2. Initialiseer Git in deze map en push naar de nieuwe repository:

   ```sh
   git init -b main
   git add .
   git commit -m "Modernize Berggeit"
   git remote add origin https://github.com/GEBRUIKER/REPOSITORY.git
   git push -u origin main
   ```

   Vervang `GEBRUIKER/REPOSITORY` door de daadwerkelijke naam.
3. Kies in GitHub onder **Settings → Pages** voor **Deploy from a branch**, selecteer `main` en de rootmap.

De site is statisch en gebruikt relatieve paden, zodat hij ook onder een repository-subpad werkt. `.nojekyll` zorgt ervoor dat GitHub de bestanden rechtstreeks publiceert. De bestaande externe video- en activiteitsembeds blijven afhankelijk van hun aanbieders. Sommige oudere pagina's verwijzen nog naar ontbrekende bestanden of verouderde externe media; die kunnen pas worden hersteld als de oorspronkelijke bestanden of nieuwe links beschikbaar zijn.
