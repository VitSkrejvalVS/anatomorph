# Anatomorf

**Anatomorf** je nativní iOS a iPadOS vzdělávací aplikace v jazyce SwiftUI pro výuku lidské anatomie formou interaktivních vektorových kvízů a studijního atlasu s českým a latinským názvoslovím (*Terminologia Anatomica* / *Terminologia Neuroanatomica*).

## Hlavní funkce verze 1.0

- **100 % offline provoz** – bez externího backendu, bez registrace, bez runtime AI.
- **8 kompletních anatomických soustav (477 kanonických struktur, 41 vektorových tabulí):**
  - **Kosterní soustava** (*Systema skeletale*) – zepředu, zezadu, z boku, detail lebky, páteře, ruky, chodidla a pánve.
  - **Vnitřní orgány** (*Viscera*) – mužský i ženský pohled zepředu, pohled zezadu, řezy srdce, ledviny a trávicí soustavy.
  - **Tepenná soustava** (*Systema arteriosum*) – celé tělo zepředu/zezadu, věnčité tepny a Willisův okruh.
  - **Mozek** (*Encephalon*) – z boku, shora, zdola, sagittální, frontální a příčný řez.
  - **Svalová soustava** (*Systema musculare*) – povrchová a hluboká vrstva zepředu i zezadu a boční pohled.
  - **Nervová soustava** (*Systema nervosum*) – celé tělo zepředu/zezadu, všech 12 hlavových nervů a nervové pleteně.
  - **Žilní soustava** (*Systema venosum*) – povrchové a hluboké žíly, zadní pohled a portální systém.
  - **Lymfatická soustava** (*Systema lymphoideum*) – skupiny uzlin, hrudní a pravý mízovod, brzlík a slezina.
- **Univerzální vektorový renderovací engine (`AnatomorfCore`):**
  - Vlastní SVG path parser (Bézierovy křivky, oblouky, složené cesty s otvory `evenOdd`, transformace).
  - Prostorové indexování a přesná detekce dotyků bez zvýhodňování správné odpovědi, rozšířené neviditelné dotykové zóny pro úzké cévy a nervy škálované podle zoomu, vrstvy a neutrální rozlišení překryvů.
  - Plynulé přiblížení, posun, zachování pohledu při otočení zařízení i přepínání perspektiv během kvízu.
  - Architektura připravená na budoucí 3D modul (`AnatomySceneProviding`).
- **6 herních režimů + Režim studia:** *10 otázek*, *20 otázek*, *Všechny* (kumulativní zvýrazňování + opakování chyb), *Neomezeně*, *Procvičování chyb* (deterministický adaptivní výběr), *Vlastní výběr* (záložky) a samostatný *Atlas* se slovníkem (vyhledávání s i bez diakritiky), popisky s kolizní ochranou a 5úrovňovou mapou znalostí.
- **5 režimů názvosloví:** České, Latinské (bez úniku češtiny před odesláním), České a latinské, Náhodná kombinace a Anglické.
- **Postup a statistiky:** 100 úrovní, 10 hodností (*Začátečník I* až *Velmistr anatomie V*), centrální XP pravidla, SwiftData perzistence, rozehrané kvízy, export/import pokroku v JSON.
- **Přístupnost:** Dynamic Type, VoiceOver bez prozrazení odpovědi v kvízu, Reduced Motion, alternativní režim výběru ze seznamu pro úzké struktury, ikony a vzory čar kromě barev.

## Sestavení a spuštění

### Otevření v Xcode (iPhone a iPad)
1. Otevři `Anatomorf.xcodeproj` v Xcode 16+ (ověřeno v Xcode 27.2 / Swift 6.4).
2. Vyber schéma **Anatomorf** a cílový simulátor iPhone nebo iPad (iOS 17.0+).
3. Spusť pomocí **Run (⌘R)**.

### Příkazová řádka (validace, testy, build)
```bash
# 1. Validace katalogu, geometrie a licencí + generování reportu pokrytí
python3 Tools/CatalogValidation/validate_catalog.py --write-report Documentation/COVERAGE_REPORT.md

# 2. Spuštění jednotkových, renderovacích a katalogových testů (Swift Package)
swift test

# 3. Sestavení iOS/iPadOS aplikace pro simulátor
xcodebuild -project Anatomorf.xcodeproj -scheme Anatomorf -sdk iphonesimulator -destination 'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO build
```

## Dokumentace a nástroje

- [Architektura](Documentation/ARCHITECTURE.md)
- [Studie proveditelnosti anatomických podkladů](Documentation/ASSET_FEASIBILITY_REPORT.md)
- [Report pokrytí katalogu](Documentation/COVERAGE_REPORT.md)
- [Vývojový deník](Documentation/DEVELOPMENT_LOG.md)
- [Známá omezení a revize](Documentation/KNOWN_LIMITATIONS.md)
- Nástroje pro přípravu a import podkladů: `Tools/AssetGeneration/` (včetně `blender_render_pipeline.py`) a `Tools/AssetImport/import_svg_asset.py`.

## License

The original application source code is licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE).

Bundled data, illustrations, flags, maps, and other third-party materials retain their respective licenses and attribution requirements; the code license does not replace those terms. See [Resources/Licenses/THIRD_PARTY_NOTICES.md](Resources/Licenses/THIRD_PARTY_NOTICES.md).
