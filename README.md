# TopoNL – topografie-quiz Nederland

Klik op de kaart de gevraagde gemeente of plaats aan. Drie modi:

1. **Gemeenten** – alle 342 gemeenten (indeling 2025)
2. **Plaatsen 10.000+** – plaatsen met minstens 10.000 inwoners
3. **Alle plaatsen** – alle steden en dorpen (~2.450)

Te spelen voor heel Nederland of per provincie, met een quiz- en een oefenstand.

## Lokaal draaien

De pagina laadt `data.json` met `fetch`, dus open hem via een webserver en niet als bestand:

```
python -m http.server 8000
```

Ga daarna naar http://localhost:8000.

## Online via GitHub Pages

1. Maak een nieuwe repository en zet `index.html`, `data.json` en deze README erin.
2. Ga naar **Settings → Pages**, kies *Deploy from a branch*, branch `main`, map `/ (root)`.
3. Na een minuut staat de quiz op `https://<gebruikersnaam>.github.io/<repo>/`.

## Data opnieuw opbouwen

`tools/build.py` maakt `data.json` van:

- gemeente- en provinciegrenzen: CBS gebiedsindelingen 2025 via PDOK (WFS `gemeente_gegeneraliseerd`, `provincie_gegeneraliseerd`)
- plaatsen en inwonertallen: OpenStreetMap (`place=city|town|village`), © OpenStreetMap-bijdragers, ODbL

Inwonertallen komen uit OpenStreetMap en zijn soms verouderd of onvolledig.
