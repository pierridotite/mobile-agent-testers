# Toegepaste voorbeelden

[English](../../../docs/examples.md) · [简体中文](../../zh-CN/docs/examples.md) · [日本語](../../ja/docs/examples.md) · [Español](../../es/docs/examples.md) · [Português](../../pt-BR/docs/examples.md) · [Tiếng Việt](../../vi/docs/examples.md) · [Türkçe](../../tr/docs/examples.md) · [Deutsch](../../de/docs/examples.md) · [हिन्दी](../../hi/docs/examples.md) · [한국어](../../ko/docs/examples.md) · [العربية](../../ar/docs/examples.md) · [Русский](../../ru/docs/examples.md) · [Bahasa Indonesia](../../id/docs/examples.md) · [Italiano](../../it/docs/examples.md) · Nederlands

Echte runs op open-source-apps, zonder iets te planten. Elk getal komt uit [de runs](../../../docs/runs/), waar elk rapport apparaat voor apparaat staat.

## Niet alleen toegankelijkheid

Grote tekst levert de opvallendste screenshots op, maar het is een klein deel van wat de agents melden. Elke persona heeft een doel ("rond één taak af zonder Engels", "vul elk tekstveld met Turkse tekens, emoji en zeer lange tekst", "verlaat de app halverwege en kom dan terug") en probeert dat als nieuwe gebruiker te bereiken. Daardoor melden de agents alles wat in de weg zit:

- **Kapotte flows en stille fouten**: een apparatenlijst die eeuwig laadt en nooit zegt dat er niets is gevonden (12 van de 20 telefoons), een mislukte verzending die alleen "Error" zegt, een dialoog die eeuwig wacht als een adres niet antwoordt, een tekstdialoog die na één per ongeluk tikken weggooit wat je had getypt.
- **Onboarding en machtigingen**: AnkiDroid blokkeert de setup tot je op een systeempagina toegang tot alle bestanden geeft, zonder uitleg (8 van de 10 agents).
- **Vertalingen**: "Get started" bleef Engels op Portugese, Spaanse en Japanse telefoons, het #-tabblad labelde "Jogo da velha" (boter-kaas-en-eieren) in het Portugees, formaten stonden als "B 14" in het Arabisch, ISO-datums in plaats van het formaat van de telefoon, en een privacybeleid dat alleen in het Engels beschikbaar was.
- **Tekst**: een typo in het officiële Flutter-voorbeeld, een tekstbericht dat als "Files: 1" werd geteld, "#16 #15" op het startscherm zonder uitleg.
- **Apparaten**: tablets die de telefoonlay-out in een smalle kolom tonen, het toetsenbord over Cancel en Confirm, de Android-navigatiebalk over de laatste items van een lijst, een app die de donkere modus negeert.
- **Data**: niets bleef bewaard na opnieuw starten (in de demo-app).

Op LocalSend hadden 34 van de 46 bugs niets te maken met tekstgrootte of toegankelijkheid. Elk rapport eindigt ook met de mening van de persona en een score van 10 (zou hij de app blijven gebruiken?), zodat een run laat zien waar nieuwe gebruikers verdwalen, niet alleen wat er kapot is.

## LocalSend: 20 agents, 20 apparaten, 14 talen

<p align="center"><img src="../../../assets/real-findings-localsend-20.png" alt="Vier LocalSend-schermen met Flutter-overloopstrepen, elk rood omkaderd: een Pixel 7 met tekst op 200% waarbij alle zes Send-knoppen overlopen, een iPhone SE in het Zweeds met de grootste tekstgrootte waarbij de berichtdialoog 149 pixels overloopt en het tekstveld en Confirm verbergt, een iPad Air in het Duits waarbij de Add-knop 114 pixels buiten zijn kaart loopt, en een iPhone SE in het Frans met standaard tekstgrootte waarbij een rij 28 pixels overloopt" width="100%"></p>

[LocalSend](https://github.com/localsend/localsend) is een Flutter-app met 100k stars. Dit vonden de agents:

- iPhone SE in het Zweeds met de grootste iOS-tekstgrootte: de berichtdialoog loopt 149 px over, waardoor het tekstveld en Confirm buiten beeld zijn en je helemaal geen tekst kunt versturen.
- Pixel 7 met Android-lettergrootte 200%: alle zes Send-knoppen overlopen en snijden hun labels doormidden. Hetzelfde op een iPhone 16 Plus in het Italiaans bij de eerste toegankelijkheidsgrootte.
- iPad Air in het Duits met grote tekst: "Hinzufügen" loopt 114 px buiten zijn kaart en instellingenwaarden breken midden in een woord.
- iPhone SE in het Frans met standaard tekstgrootte: "Recevoir via un lien" loopt 28 px over en verbergt een selectievakje.
- Pixel Tablet in het Spaans: het toetsenbord bedekt Cancel en Confirm van de adresdialoog.
- Een mislukte handmatige verzending zegt alleen "Error", "Erreur", "Fehler", "エラー", "Hata" of "Erro", zonder reden. Op iOS laat een adres dat niet antwoordt de dialoog eeuwig wachten zonder voortgangsindicator (drie agents).

In totaal 103 rapporten (1 blocker, 15 major). Handmatig gegroepeerd zijn het 46 verschillende bugs, en de meeste werden door slechts één telefoon gezien:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../../assets/bugs-per-phone-dark.svg">
  <img src="../../../assets/bugs-per-phone-light.svg" alt="29 van de 46 LocalSend-bugs werden door slechts één telefoon gezien, inclusief de enige blocker. 6 bugs werden door 2 telefoons gezien, 6 door 3, en telkens één door 4, 5, 6, 10 en 12 telefoons: de verzendknoppen die overlopen bij grote tekst, icoonknoppen zonder toegankelijkheidslabel, een mislukte verzending die alleen Error zegt, instellingenwaarden die midden in een woord worden afgesneden, en een apparatenlijst die eeuwig laadt. Geen enkele bug werd door meer dan 12 van de 20 telefoons gezien." width="100%">
</picture>

69 minuten van start tot het laatste rapport (het Free-plan voert tegelijk 5 macOS-jobs uit), $4,62 aan modelgebruik voor de 20. Elk rapport, apparaat voor apparaat: [docs/runs/localsend-20.md](../../../docs/runs/localsend-20.md). Voer het zelf uit:

```bash
gh workflow run agent-testers.yml -f source_repo=localsend/localsend -f app_dir=app \
  -f app_id=org.localsend.localsend_app -f android_personas=all -f ios_personas=all -f record_video=true
```

## AnkiDroid: 10 agents, direct vanuit de release-APK

<p align="center"><img src="../../../assets/real-findings-ankidroid.png" alt="Vier AnkiDroid-schermen, elk probleem rood omkaderd: een Pixel 7 met tekst op 200% waarbij de Again-, Hard-, Good- en Easy-knoppen doormidden zijn gesneden (vergroot weergegeven), de statistiekenpagina van dezelfde telefoon waarvan de regels over de rechterrand lopen, en het welkomstscherm in het Portugees en Japans waarbij de Get started-knop nog steeds Engels is" width="100%"></p>

[AnkiDroid](https://github.com/ankidroid/Anki-Android) is een Kotlin-app met 12k stars. 10 agents op 10 Android-emulators, vanuit de APK van hun GitHub-release, zonder build:

- Pixel 7 met Android-lettergrootte 200%: de Again / Hard / Good / Easy-knoppen zijn doormidden gesneden en de statistiektekst loopt over de rechterrand. Een tweede agent vond de knoppen ook afgesneden in hun 2.26-alpha, in beide rijen wanneer "Show large answer buttons" aan staat.
- Het welkomstscherm zegt "Get started" in het Engels op apparaten met Portugees, Spaans en Japans, terwijl de rest van het scherm vertaald is (drie agents, elk op een eigen apparaat).

83 rapporten, gegroepeerd in 43 verschillende problemen (twee daarvan komen van de verouderde systeem-WebView van de Android 10- en 11-emulatorimages, niet van de app). Minder dan 10 minuten van start tot het laatste rapport, $4,69 aan modelgebruik voor de 10. Elk rapport: [docs/runs/ankidroid-10.md](../../../docs/runs/ankidroid-10.md). Voer het zelf uit:

```bash
gh workflow run agent-testers.yml -f app_dir=. -f app_id=com.ichi2.anki -f brief=briefs/ankidroid.md \
  -f android_build="curl -fsSL -o anki.apk https://github.com/ankidroid/Anki-Android/releases/download/v2.25.3/AnkiDroid-2.25.3-full-universal.apk" \
  -f apk_path=anki.apk -f android_personas=all -f ios_personas=none -f block_hosts="ankiweb.net www.google-analytics.com"
```

## Het officiële animatievoorbeeld van Flutter

<p align="center"><img src="../../../assets/real-finding-flutter.png" alt="Twee telefoons op hetzelfde scherm van de animatievoorbeeld-app van Flutter, een Pixel 7 en een iPhone SE in het Frans, met de titel Streamling your courses omcirkeld: beide agents meldden deze typo onafhankelijk" width="100%"></p>

In de [voorbeeld-app van flutter/packages](https://github.com/flutter/packages/tree/main/packages/animations/example) meldden een agent op een Pixel 7 en een andere op een iPhone SE in het Frans onafhankelijk dezelfde typo, "Streamling your courses" ([regel 110](https://github.com/flutter/packages/blob/main/packages/animations/example/lib/shared_axis_transition.dart#L110)), en de Android-agent merkte op dat de app de donkere modus negeert. 19 minuten, $0,47 aan modelgebruik.

Heb je het op je eigen app uitgevoerd? [Deel wat het vond](https://github.com/pierridotite/mobile-agent-testers/issues/new?title=Finding:%20) en het komt in [de runs](../../../docs/runs/). Als je een van deze apps onderhoudt en denkt dat een bevinding onjuist is, open dan een issue; dan wordt het opgelost en opnieuw uitgevoerd.
