# FAQ

[English](../../../docs/faq.md) · [简体中文](../../zh-CN/docs/faq.md) · [日本語](../../ja/docs/faq.md) · [Español](../../es/docs/faq.md) · [Português](../../pt-BR/docs/faq.md) · [Tiếng Việt](../../vi/docs/faq.md) · [Türkçe](../../tr/docs/faq.md) · [Deutsch](../../de/docs/faq.md) · [हिन्दी](../../hi/docs/faq.md) · [한국어](../../ko/docs/faq.md) · [العربية](../../ar/docs/faq.md) · [Русский](../../ru/docs/faq.md) · [Bahasa Indonesia](../../id/docs/faq.md) · [Italiano](../../it/docs/faq.md) · Nederlands

## Vinden 20 agents niet gewoon 20 keer dezelfde bug?

Nee. Op LocalSend waren de 103 rapporten 46 verschillende bugs, en 29 daarvan werden door slechts één agent gevonden, inclusief de blocker ([grafiek](examples.md#localsend-20-agents-20-apparaten-14-talen)). Bugs met rechts-naar-links kwamen alleen van de twee Arabische persona's en tabletbugs van de vier tablets. De duplicaten waren app-brede toestanden die iedereen tegenkomt, zoals de lege apparatenlijst.

## Hoeveel kost het?

De runners van GitHub zijn gratis voor openbare repo's, macOS inbegrepen. Modelgebruik was $0,15 tot $0,55 per agent in [deze runs](../../../docs/runs/), dus ongeveer $5 voor 20 telefoons. Met een Claude-abonnement tellen runs mee voor het gebruik van je plan in plaats van een factuur. Geef `model=haiku` op of gebruik een model van een andere provider om minder uit te geven: [docs/cheaper-models.md](../../../docs/cheaper-models.md).

## Hoe lang duurt een run?

Elke agent verkent 1 tot 18 minuten. De 10 Android-agents van AnkiDroid deden minder dan 10 minuten van start tot het laatste rapport. De 20 apparaten van LocalSend namen 69 minuten, builds inbegrepen, omdat het Free-plan tegelijk 5 macOS-jobs uitvoert.

## Heb ik een Mac nodig?

Nee. Alles draait op de runners van GitHub: Linux voor Android, macOS voor iOS. Je hebt de `gh`-CLI en een Claude-abonnement of API-sleutel nodig; `./setup.sh` (`.\setup.ps1` op Windows) doet de rest.

## Geven twee runs hetzelfde resultaat?

Nee. Elke agent verkent, dus twee runs nemen nooit hetzelfde pad: verwacht dezelfde soorten bugs, niet dezelfde lijst. Bewaar scripted tests (Maestro, Appium) voor regressies, zie [hoe het vergelijkt](../../../docs/compare.md).

## Zijn mijn rapporten openbaar?

Nee. De logs van een openbare repo zijn openbaar, dus rapporten, screenshots en video's worden met jouw sleutel versleuteld voordat ze de runner verlaten, en alleen jij kunt ze ontsleutelen. Analysehosts worden in de telefoons geblokkeerd. Gebruik testaccounts, nooit echte accounts. Lees meer in [PRIVACY.md](../../../PRIVACY.md).

## Kan ik een closed-source-app testen?

Ja. Voer de workflow vanuit een privérepo uit, met een read-only `SOURCE_REPO_TOKEN` voor de repo van je app, of wijs `android_build` en `ios_build` aan naar een vooraf gebouwde APK of .app. Privérepo's gebruiken je Actions-minuten en macOS-minuten tellen tien keer.

## Kan ik mijn eigen persona's maken?

Ja. Een persona is een paar regels in [personas.json](../../../personas.json): apparaat, OS-versie, taal, tekstgrootte, donkere modus, locatie, wie ze zijn en wat ze proberen te doen. Optionele instellingen in `device`: `"increase_contrast": true` (Increase Contrast op iOS, hoog contrast tekst op Android), `"reduce_motion": true` (iOS en web: Android-emulators draaien al met animaties uit), `"color_filter"` (`"protanopia"`, `"deuteranopia"` of `"tritanopia"`, toegepast op screenshots op Android, iOS en web) en `"network"` (`"slow"` of `"flaky"`, alleen Android-emulator).

## Wat gaat er mis?

Het leest een scherm soms verkeerd: 3 van de 20 LocalSend-agents markeerden het Engelse toetsenbord van de simulator als onderdeel van de app. Een paar minuten per agent dekt de hoofdpaths, niet elke hoek van een grote app. Elke bevinding heeft genummerde screenshots; controleer ze dus voordat je iets indient.

## Limieten

- GitHub-runners zijn gratis voor openbare repo's: ongeveer 20 jobs tegelijk, 5 op macOS.
- Op plannen met een gebruikslimiet van 5 uur kunnen 20 agents die in ~15 minuten opgebruiken: voer batches van 6-10 uit.
- Hosted runners zijn bedoeld voor het eigen project van de repo. Voer voor een closed-source-app de workflow uit in je privérepo of op je eigen Mac.

## Hoe het werkt

<p align="center"><img src="../../../assets/how-it-works.svg" alt="Hoe het werkt: één workflow bouwt de app, daarna één emulator of simulator met één agent per persona, versleutelde rapporten, samenvatting op je machine" width="100%"></p>

- **Persona's** stellen het apparaat in: model, OS, lettergrootte, donkere modus, taal, locatie.
- **Drie tools per agent**: het scherm zien (met tikcoördinaten), gebaren en typen.
- **Toegankelijkheidscontrole** op elk scherm: controles zonder naam en tikdoelen kleiner dan 48 dp (Android) of 44 pt (iOS), die de agent op de screenshot kan bevestigen.
- **Versleutelde resultaten**: openbare repo-logs zijn openbaar, dus alles wordt met jouw sleutel versleuteld.
- **Analyse geblokkeerd** in de telefoons, zodat tests nooit je echte statistieken raken.
- **Eén samenvatting** op je machine. Met `SUMMARY_GROUPING=1` groepeert Claude de rapporten die dezelfde bug beschrijven (één aanroep via je Claude-login), zodat je ziet hoeveel persona's elk probleem tegenkwamen en welke persona's welk soort bevinding vonden. Als `SUMMARY_WEBHOOK_URL` is ingesteld, gaat ook een korte versie naar je Slack- of Discord-webhook, alleen vanaf je machine.
- **Draft-issues** op je machine: `python3 scripts/draft_issues.py runs/<id>` toont een preview van één GitHub-issue per bevinding uit `SUMMARY.md`, en `--create --repo OWNER/REPO` opent de issues die je bevestigt met `gh`.
- **Tests** bij elke push, offline en zonder telefoon: toegankelijkheidscontrole, personamatrix, samenvatting en versleutelde resultaten ([tests/](../../../tests/)).

## Waarom niet Maestro, Appium of agent-device?

Zij voeren de tests uit die jij schrijft. Deze agents zoeken naar wat niemand bedacht om te testen.

| | mobile-agent-testers | Maestro, Appium, Detox, e2e |
|---|---|---|
| Jij schrijft | Niets: kies persona's uit de lijst | Flows of testcode |
| Het vangt | Kapotte flows, stille fouten, ontbrekende vertalingen, layout bij grote tekst, donkere modus, verwarrende tekst | Wat elke test controleert |
| Elke run hetzelfde resultaat | Nee: elke run verkent, dus controleer de screenshots | Ja |

[agent-device](https://github.com/callstackincubator/agent-device) geeft één coding agent handen op één simulator. Dit voert een hele sessie uit: het bouwt de app, geeft elke persona een eigen apparaat en verzamelt versleutelde rapporten. Gebruik agents vóór een release en scripted flows voor regressies.

Volledige vergelijking met onder andere Firebase Test Lab Robo, mobile-mcp, phonedriver en menselijke bètatesters: [docs/compare.md](../../../docs/compare.md).
