<div align="center">

<img src="../../assets/logo.svg" alt="" width="96" height="96">

# mobile-agent-testers

**20 AI-testers op 20 verschillende telefoons, parallel, op de gratis runners van GitHub.**

[![Tests](https://github.com/pierridotite/mobile-agent-testers/actions/workflows/tests.yml/badge.svg)](https://github.com/pierridotite/mobile-agent-testers/actions/workflows/tests.yml)
[![Stars](https://img.shields.io/github/stars/pierridotite/mobile-agent-testers?style=flat)](https://github.com/pierridotite/mobile-agent-testers/stargazers)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](../../LICENSE)
![iOS + Android](https://img.shields.io/badge/platforms-iOS%20%2B%20Android-blue)
![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-orange)

**[Voorbeelden](docs/examples.md)** · **[Dashboarddemo](https://pierridotite.github.io/mobile-agent-testers/)** · **[Vergelijking](../../docs/compare.md)** · **[FAQ](docs/faq.md)** · **[Persona's](../../personas.json)** · **[Bijdragen](../../CONTRIBUTING.md)**

<sub>[English](../../README.md) · [简体中文](../zh-CN/README.md) · [日本語](../ja/README.md) · [Español](../es/README.md) · [Português](../pt-BR/README.md) · [Tiếng Việt](../vi/README.md) · [Türkçe](../tr/README.md) · [Deutsch](../de/README.md) · [हिन्दी](../hi/README.md) · [한국어](../ko/README.md) · [العربية](../ar/README.md) · [Русский](../ru/README.md) · [Bahasa Indonesia](../id/README.md) · [Italiano](../it/README.md) · Nederlands</sub>

<a href="https://www.linkedin.com/in/pierre-raffalli/"><picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/linkedin-follow-dark.svg"><img src="../../assets/linkedin-follow-light.svg" alt="Follow Pierre Raffalli on LinkedIn" width="160" height="54"></picture></a>
<a href="https://discord.gg/WuaCANscr8"><picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/discord-join-dark.svg"><img src="../../assets/discord-join-light.svg" alt="Join us on Discord" width="160" height="54"></picture></a><br>
<a href="https://trendshift.io/repositories/371956?utm_source=trendshift-badge&amp;utm_medium=badge&amp;utm_campaign=badge-trendshift-371956" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/trendshift/repositories/371956/daily?language=Python" alt="pierridotite%2Fmobile-agent-testers | Trendshift" width="250" height="55"/></a>
<a href="https://trendshift.io/repositories/371956?utm_source=trendshift-badge&amp;utm_medium=badge&amp;utm_campaign=badge-trendshift-371956" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/trendshift/repositories/371956/daily" alt="pierridotite%2Fmobile-agent-testers | Trendshift" width="250" height="55"/></a>

<sub>Deze pagina is vertaald uit het Engels en kan iets achterlopen; de gezaghebbende bron is [README.md](../../README.md).</sub>

</div>

<p align="center"><a href="../../assets/launch-video.mp4"><img src="../../assets/launch-video.gif" alt="Lanceervideo van 26 seconden. Eerst echte schermopnamen van 20 AI-testers die tegelijk LocalSend gebruiken: 10 Android-emulators en 10 iOS-simulators in 14 talen. Elke telefoon toont hoeveel problemen hij heeft gemeld, in totaal 103. Daarna de kaart van de demo-app in het dashboard: elk scherm een gekleurde baan per tester, een bug die een test werd en een pad dat zonder model wordt herhaald. Opent de video met geluid." width="100%"></a><br>
<sub>De telefoons zijn echte schermopnamen van de LocalSend-run; de kaart is het dashboard van de <a href="../../demo-app/">demo-app</a>. <a href="../../assets/launch-video.mp4">Video met geluid (MP4)</a> · <a href="../../assets/localsend-20.mp4">De 20 telefoons, volledige opname</a> · <a href="../../docs/runs/localsend-20.md">De run, apparaat voor apparaat</a></sub></p>

Je hoeft geen testscripts te schrijven. Elke tester is een Claude Code-agent met
zijn eigen iOS-simulator of Android-emulator op GitHub Actions. Hij speelt een
persona (iPhone SE in het Zweeds met de grootste tekstgrootte, Pixel 7 op 200%,
iPad in het Duits, Arabisch van rechts naar links...), gebruikt je app zoals een
nieuwe gebruiker (of doorloopt de functie die je aanwijst) en schrijft een
bugrapport met screenshots. Flutter, React Native, Expo, native Kotlin en Swift,
Kotlin Multiplatform, Capacitor en .NET MAUI.

De runners van GitHub zijn gratis voor openbare repo's. Je betaalt alleen voor
het model, met je Claude-abonnement of API-sleutel: ongeveer $0,15 tot $0,55 per
telefoon in [deze runs](../../docs/runs/).

## Snel starten

```bash
gh repo create my-testers --public --template pierridotite/mobile-agent-testers --clone
cd my-testers && ./setup.sh           # sleutelpaar + secrets + Claude-token (Windows: .\setup.ps1)
gh workflow run agent-testers.yml     # demo: 2 Android- + 2 iOS-testers, ~20 min
bash scripts/collect.sh <run id>      # ontsleutelt rapporten, schrijft runs/<id>/SUMMARY.md
```

Daarna op je eigen app:

```bash
gh workflow run agent-testers.yml -f source_repo=you/app -f app_id=com.you.app \
  -f android_personas=anna,malik -f ios_personas=clara,jonas
```

Of laat Claude het voor je instellen: `/plugin marketplace add pierridotite/mobile-agent-testers`, daarna `/plugin install mobile-agent-testers@mobile-agent-testers`.

Elke invoer (builds, briefs, bugrapporten, goedkopere modellen, buildargumenten, video) en de ondersteunde frameworks: [docs/configuration.md](docs/configuration.md).

<details>
<summary>Wat de demorun vindt</summary>

De demo-app heeft [11 bewuste bugs](../../demo-app/BUGS.md). In [één run](../../docs/runs/) vonden de 4 demo-testers er 9 (2 tot 7 minuten per agent, ongeveer 21 minuten voor de hele run, builds inbegrepen), plus echte problemen die niemand had geplant (een knop onder de Android-navigatiebalk, geen data die bewaard bleef na opnieuw starten). Modelgebruik: $0,87 voor de 4.

</details>

## Wat het doet

Elke persona verkent je app als een nieuwe gebruiker en meldt wat in de weg zit, met genummerde screenshots. Een run kan ook één functie van begin tot eind volgen, een bugrapport reproduceren, een verbeterrapport schrijven, twee versies vergelijken of een website op telefoons testen. Eén gebruik per run, ingesteld met de bovenstaande invoer.

<details>
<summary>De zes toepassingen, stuk voor stuk</summary>

| Toepassing | Wat je krijgt |
|---|---|
| **Verkennen als nieuwe gebruikers** (standaard) | Elke persona probeert zijn doel te bereiken en meldt wat in de weg zit, met genummerde screenshots. |
| **Eén functie van begin tot eind volgen** | Je brief stuurt elke agent door een heel mechanisme: tikken, swipen, typen, opnieuw starten, deep links. Die van [AnkiDroid](../../briefs/ankidroid.md) vond het Back-veld van een nieuwe kaart dat achter het toetsenbord verborgen zat. |
| **Een bugrapport reproduceren** | Elke telefoon antwoordt ja, nee of onduidelijk, met screenshots ([brief](../../briefs/reproduce.md)). |
| **Een verbeterrapport krijgen** | Waar elke persona aarzelde, wat hij verwachtte en wat als eerste moet veranderen ([brief](../../briefs/improve.md)). |
| **Twee versies vergelijken** | Dezelfde persona's op twee branches of builds, daarna één tabel met doelen, scores en problemen ([hoe](../../docs/compare-versions.md)). |
| **Een website op telefoons testen** | Dezelfde persona's in de browser van een telefoon, op elke site of webapp. Dit draait op gratis Linux-runners ([configuratie](docs/configuration.md)). |

</details>

Elk Anthropic-compatibel model werkt, van Claude Haiku tot OpenRouter, DeepSeek, Kimi, GLM, MiniMax of Qwen; de bevindingen zijn alleen zo goed als het model screenshots kan lezen ([docs/cheaper-models.md](../../docs/cheaper-models.md)). Maestro of Appium voeren de tests uit die jij schrijft; deze agents zoeken naar wat niemand bedacht om te testen ([vergelijking](../../docs/compare.md)).

## Bekijk elk scherm op één kaart

<a href="https://pierridotite.github.io/mobile-agent-testers/"><img src="../../assets/dashboard.png" alt="De kaart van LocalSend: elk scherm als een kaart, van links naar rechts gelezen vanaf de start, een gekleurde lijn voor elke tester, stippellijnen waar alleen de robot kwam, en een overzicht rechts" width="100%"></a>

Elk scherm dat de testers bereikten, met het pad van elk scherm in een eigen kleur en een heatmap van waar ze tikten. Kies een apparaat in het menu Device om de schermen in de vorm van die telefoon of tablet en zijn eigen heatmap te zien. Reageer op een scherm of verander wat er mis is in een controle.

<p align="center"><a href="https://pierridotite.github.io/mobile-agent-testers/"><picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/demo-try-dark.svg"><img src="../../assets/demo-try-light.svg" alt="Probeer de live demo in je browser" width="190" height="54"></picture></a></p>

Bij je eigen run: `python3 scripts/dashboard.py runs/<id>`. Dit draait op je machine en de resultaten verlaten die nooit ([docs/dashboard.md](../../docs/dashboard.md)).

## Elke bug wordt een test

Een tester die een bug vindt, legde een pad af dat geen script zou hebben geschreven. Elke Android-tester bewaart dat pad als een trace, waarbij elke tik is vernoemd naar het element onder de vinger. Met `-f replay_path=true` wordt het pad direct na de agent op dezelfde telefoon herhaald, zonder model. Een controle die je op de kaart toevoegt, maakt de bug onderdeel van de test: de replay zegt `bug` zolang hij er is en `fixed` zodra hij verdwenen is ([docs/replay.md](../../docs/replay.md)).

De traces volgen Explore-Compile-Replay, mijn open formaat dat het pad van een agent compileert naar een [Maestro](https://maestro.dev)-flow. Voorlopig alleen Android; ECR is een vroege draft.

<p align="center"><a href="https://github.com/pierridotite/explore-compile-replay"><picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/ecr-button-dark.svg"><img src="../../assets/ecr-button-light.svg" alt="Explore-Compile-Replay: elke bug wordt een test" width="320" height="54"></picture></a></p>

## Echte runs

Open-source-apps, zonder iets te planten. Op [LocalSend](https://github.com/localsend/localsend) (Flutter, 100k stars) vonden 20 telefoons in 14 talen 46 verschillende bugs in 69 minuten, voor $4,62 aan modelgebruik. Eén is een blocker: op een iPhone SE in het Zweeds met de grootste tekstgrootte kun je helemaal geen tekstbericht versturen.

<details>
<summary>De drie runs: LocalSend, AnkiDroid en de animatievoorbeeld-app van Flutter</summary>

| App | Telefoons | Wat de agents vonden | Tijd en modelgebruik |
|---|---|---|---|
| [LocalSend](https://github.com/localsend/localsend) (Flutter, 100k stars) | 20: 10 Android, 10 iOS, 14 talen | 46 verschillende bugs, 1 blocker: op een iPhone SE in het Zweeds met de grootste tekstgrootte kun je geen tekstbericht versturen | 69 min, $4,62 |
| [AnkiDroid](https://github.com/ankidroid/Anki-Android) (Kotlin, 12k stars, release-APK) | 10 Android | 43 verschillende problemen, waaronder antwoordknoppen die doormidden werden gesneden bij 200% lettergrootte en "Get started" die in drie talen Engels bleef | minder dan 10 min, $4,69 |
| [Het animatievoorbeeld van Flutter](https://github.com/flutter/packages/tree/main/packages/animations/example) | 1 Android, 1 iOS | Dezelfde typo, door beide agents onafhankelijk gemeld, en een app die de donkere modus negeert | 19 min, $0,47 |

</details>

34 van de 46 bugs van LocalSend hadden niets te maken met tekstgrootte of toegankelijkheid: kapotte flows, stille fouten, ontbrekende vertalingen en tabletlayouts. Screenshots, elke bevinding en de commando's om ze opnieuw uit te voeren: [docs/examples.md](docs/examples.md).

## Bijdragen

[Er zijn issues die je kunt oppakken](https://github.com/pierridotite/mobile-agent-testers/issues/9), sommige als [good first issue](https://github.com/pierridotite/mobile-agent-testers/labels/good%20first%20issue): nieuwe persona's, een andere agent-CLI, GitLab CI, vertalingen. Reageer op degene die je oppakt zodat niet twee mensen hetzelfde bouwen. [CONTRIBUTING.md](../../CONTRIBUTING.md) beschrijft waar elk onderdeel begint en hoe je het offline test. Een pull request gemerged of op je app uitgevoerd? [Laat je werk zien](../../docs/share.md). Vragen: [Discord](https://discord.gg/WuaCANscr8).

## Gehoste versie voor teams (in onderzoek)

De workflow hier blijft gratis, open source en volledig. Ik onderzoek een gehoste versie voor teams met privé-apps: macOS-runners inbegrepen (op een privé-repo telt GitHub elke macOS-minuut tien keer) en een webdashboard om de rapporten met het hele team te delen, productmanagers inbegrepen.

Zou dat je team helpen? [Beantwoord drie vragen](https://github.com/pierridotite/mobile-agent-testers/issues/new?template=teams.yml) of [stuur me een bericht op LinkedIn](https://www.linkedin.com/in/pierre-raffalli/). Heb je het al op je app uitgevoerd? [Vertel me wat het vond en wat er in de weg zat](https://github.com/pierridotite/mobile-agent-testers/issues/new?template=usage-feedback.yml).

## Sterhistorie

[![Star History Chart](https://api.star-history.com/svg?repos=pierridotite/mobile-agent-testers&type=Date)](https://star-history.com/#pierridotite/mobile-agent-testers&Date)

## Credits

[Claude Code](https://docs.claude.com/en/docs/claude-code) ·
[AXe](https://github.com/cameroncooke/axe) ·
[android-emulator-runner](https://github.com/ReactiveCircus/android-emulator-runner)

## Bijdragers

Iedereen die heeft bijgedragen bedankt. Wil je helpen? [Begin hier](../../CONTRIBUTING.md).

<a href="https://github.com/pierridotite/mobile-agent-testers/graphs/contributors"><img src="https://contrib.rocks/image?repo=pierridotite/mobile-agent-testers" alt="Contributors" /></a>

Gemaakt door Pierre Raffalli · [LinkedIn](https://www.linkedin.com/in/pierre-raffalli/) · [GitHub](https://github.com/pierridotite) · [Discord](https://discord.gg/WuaCANscr8) · MIT-licentie
