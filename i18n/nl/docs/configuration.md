# Test je eigen app

[English](../../../docs/configuration.md) · [简体中文](../../zh-CN/docs/configuration.md) · [日本語](../../ja/docs/configuration.md) · [Español](../../es/docs/configuration.md) · [Português](../../pt-BR/docs/configuration.md) · [Tiếng Việt](../../vi/docs/configuration.md) · [Türkçe](../../tr/docs/configuration.md) · [Deutsch](../../de/docs/configuration.md) · [हिन्दी](../../hi/docs/configuration.md) · [한국어](../../ko/docs/configuration.md) · [العربية](../../ar/docs/configuration.md) · [Русский](../../ru/docs/configuration.md) · [Bahasa Indonesia](../../id/docs/configuration.md) · [Italiano](../../it/docs/configuration.md) · Nederlands

```bash
gh workflow run agent-testers.yml -f source_repo=you/app -f app_id=com.you.app \
  -f android_personas=anna,malik -f ios_personas=clara,jonas
```

| Invoer | |
|---|---|
| `source_repo`, `ref` | App-repo en branch (leeg = deze repo). Privérepo: voeg een read-only `SOURCE_REPO_TOKEN`-secret toe |
| `app_dir`, `app_id` | App-map, Android-pakket / iOS-bundle-id (als het andere platform een ander id gebruikt, wordt dat uit de gebouwde app gelezen) |
| `android_personas`, `ios_personas` | Id's uit [personas.json](../../../personas.json), één telefoon elk, `all`, of `none` om een platform over te slaan. 20 klaar: 14 talen, rechts naar links, tablets, tekst van klein tot de grootste toegankelijkheidsgrootte, verhoogd contrast, verminderde beweging, een kleurenblindheidsfilter en een instabiel netwerk |
| `brief` | Agentinstructies: [AGENT_BRIEF.md](../../../AGENT_BRIEF.md) om te verkennen, [briefs/improve.md](../../../briefs/improve.md) voor een verbeterrapport, [briefs/map.md](../../../briefs/map.md) om elk scherm te vinden voor de [dashboard](../../../docs/dashboard.md)-kaart, of je eigen brief voor één functie |
| `bug_report` | Een bug om te reproduceren in plaats van te verkennen: een issue (`owner/repo#123` of de URL) of de stappen als tekst. Elke agent volgt hem op zijn eigen apparaat ([briefs/reproduce.md](../../../briefs/reproduce.md)) |
| `web_personas`, `web_url` | Id's van webpersona's (`tom`, `amelie`, `lena`, `arjun`), `all`, of `none` (standaard), en het adres van de te testen site. De andere platforms houden hun standaardwaarden, dus zet `android_personas=none` en `ios_personas=none` voor een web-only run. |
| `model`, `llm_base_url` | Standaard `sonnet`, `haiku` om minder uit te geven, of elke Anthropic-compatibele API met zijn sleutel in een `LLM_API_KEY`-secret ([docs/cheaper-models.md](../../../docs/cheaper-models.md)) |
| `framework` | `auto` (standaard) of forceer een van de onderstaande frameworks |
| `android_build` + `apk_path`, `ios_build` + `ios_app_path` | Je eigen buildcommando, of een download van een vooraf gebouwde app (paden relatief aan `app_dir`) |
| `build_args` | Extra argumenten voor de automatische build van beide platforms, zoals `--dart-define=API_URL=https://staging.example.com` voor Flutter (Gradle- en xcodebuild-argumenten voor de andere). Sleutels gaan in een `BUILD_ARGS`-secret: run-invoer is openbaar in een openbare repo. De eigen buildcode van de app kan dat secret ook lezen, dus gebruik een kortlopende of staging-sleutel, nooit een langdurige |
| `block_hosts` | Analysehosts die tijdens tests worden geblokkeerd |
| `record_video` | Schermopname van elke telefoon, versleuteld samen met de rapporten |
| `replay_path` | Experimenteel, Android: na elke agent wordt zijn pad op dezelfde telefoon herhaald zonder model ([docs/replay.md](../../../docs/replay.md)) |
| `replay_traces`, `replay_times` | Experimenteel, Android: geen agent. De traces in een map van de repo worden `replay_times` keer elk herhaald (standaard 20) op de telefoon van elke persona, zonder model ([docs/replay.md](../../../docs/replay.md#replay-kept-traces-many-times)) |
| `map` | Experimenteel, Android: breng eerst elk scherm in kaart. `robot`: een robot zonder model, gratis. `robot+agent`: de robot, daarna een agent alleen voor formulieren die hij niet kon passeren. `robot+haiku`: hetzelfde, Haiku eerst en je model alleen als Haiku niets nieuws opent. `changes`: geen model, wat er veranderde sinds de bewaarde kaart, en de bewaarde traces één keer herhaald. Gebruik één persona ([docs/dashboard.md](../../../docs/dashboard.md)) |

**Standaard ondersteund** (automatisch gedetecteerd):

| Framework | Android | iOS-simulator |
|---|---|---|
| Flutter | `flutter build apk --debug` | `flutter build ios --simulator` |
| React Native / Expo | Gradle release | Xcode, arm64 |
| Native Kotlin / Java, Swift / Objective-C | Gradle debug | Xcode, arm64 |
| Kotlin Multiplatform | Gradle debug | Xcode-project van de iOS-app |
| Capacitor / Ionic | Gradle debug na `cap sync` | Xcode na `cap sync` |
| NativeScript (bèta) | `ns build android` (debug) | `ns build ios` (simulator) |
| .NET MAUI (bèta) | `dotnet publish` | `dotnet build` voor `iossimulator-arm64` |
| Alles anders | `android_build` + `apk_path` | `ios_build` + `ios_app_path` |

Agents lezen het scherm uit screenshots en de toegankelijkheidsboom, dus elke UI-toolkit werkt. Gelabelde widgets (Flutter `Semantics`, `contentDescription`, `accessibilityLabel`) geven ze preciezere tikdoelen.
