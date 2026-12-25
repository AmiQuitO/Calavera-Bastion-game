# Calavera Bastion — What Next (Plan Rozwoju, Zasady Pracy i Dobór Modeli)

---

## 0. Przewodnik Doboru Modeli i Mocy — Google AI Pro (Antigravity)

W płatnym planie **Google AI Pro** wszystkie modele korzystają ze **wspólnej puli limitów (odnawianej co 5 godzin + limit tygodniowy)**. Cięższe modele i wyższe poziomy myślenia (*Thinking Effort*) zużywają pulę szybciej, dlatego dobieraj model i moc pod konkretny typ zadania:

| Zadanie przy rozwoju *Calavera Bastion* | Zalecany model | Moc (Effort) | Dlaczego ten wybór |
| :--- | :--- | :--- | :--- |
| **Większe, wieloetapowe wdrożenia** (np. paczka nowych wież + pociski + UI + testy) | **Orchestrator (Neon)** *(lub Orchestrator Carbon przy dużej architekturze)* | Auto (hybryda) | **Najlepsza oszczędność puli:** duży model (*Neon*/*Carbon*) robi tylko plan i weryfikację, a szybki wykonawca (*Hydrogen*/*Helium*) pisze kod i odpala testy. |
| **Projektowanie nowej architektury `sim.py`, nowe mechaniki, 5 biomów, nowe hazardy, recenzja taktyczna Twoich ręcznych map, trudne bugi fizyki** | **Gemini Carbon** | **Medium** *(na co dzień)* / **High** *(tylko najtrudniejsze zagadki i złożone bugi)* | Najgłębsze wieloetapowe rozumowanie. Unikaj zostawiania `Carbon (High)` do prostych poprawek, bo najszybciej zjada 5-godzinny limit. |
| **Rysowanie złożonych grafik proceduralnych SVG** (`art_towers.py`, `art_enemies.py`, `art_world.py`, nowe menu główne, mapa świata, pociski i FX w `render.py`) + weryfikacja zrzutów PNG | **Gemini Neon** | **High** | *Sweet spot* jakości do kosztu — świetne wyczucie geometrii SVG, kompozycji warstw i detali wizualnych przy znacznie mniejszym zużyciu puli niż Carbon. |
| **Standardowe kodowanie UI/UX i danych** (`scenes.py`, `data_towers.py`, `data_enemies.py`, Codex, menu radialne, ekrany) | **Gemini Neon** | **Medium** | Szybka i pewna implementacja produkcyjna bez przepalania tokenów na nadmiarowe myślenie. |
| **Ekstremalnie trudna matematyka / geometria ścieżek / złożone algorytmy** | **Gemini Neon** | **XHigh (Extra)** | Maksymalny budżet myślenia — włączaj tylko punktowo na pojedynczy trudny problem. |
| **Drobne poprawki, wpisywanie statystyk wg gotowego wzoru, teksty, aktualizacja `whatnext.md`/`whatdone.md`, Git commit/push, budowanie `.exe`** | **Gemini Hydrogen** | **Low** lub **Medium** | Bardzo szybki i tani w limicie model do codziennej iteracji i prac porządkowych. |
| **Masowe testy, walidatory (`tools/*.py`), szybkie skrypty pomocnicze** | **Gemini Helium** | **Low** lub **Medium** | Najlżejszy i najszybszy model roboczy o minimalnym koszcie z puli. |
| **Alternatywna recenzja designu map / stylu artystycznego („druga opinia”)** | **Claude Sonnet / Opus (thinking)** *(dostępne w płatnym Pro)* | Standard / Thinking | Przydatne punktowo do świeżego spojrzenia kreatywnego; zużywa więcej wspólnej puli, więc nie używaj do rutynowego klepania kodu. |

### Szybkie zasady oszczędzania tokenów i limitu
1. **Każdy nowy duży etap zaczynaj w nowej rozmowie**, wskazując ten plik (`whatnext.md`) — krótki kontekst to wielokrotnie mniejsze zużycie puli w każdej turze.
2. Gdy rozmowa robi się długa, użyj komendy **`/compact`**.
3. Do planowania przed kodowaniem używaj **`/plan`** na `Neon (Medium/High)` lub `Carbon (Medium)`, a po zatwierdzeniu planu przełącz na `Orchestrator (Neon)` albo `Hydrogen (Medium)` do wykonania.

---

## 1. Stałe Zasady Pracy w Projekcie (Dla Agenta)

1. **Żywy plan (`whatnext.md`):** Zawsze aktualizuj `whatnext.md`, gdy użytkownik podaje nowe plany, zmienia koncepcję albo gdy odkładamy nową mechanikę/zadanie na później (oszczędność tokenów między sesjami).
2. **Dziennik zmian (`whatdone.md`):** Po każdym ukończonym zadaniu/commicie dopisuj do `whatdone.md` paragraf w formacie **`"Nazwa commita"`** + zwięzły opis tego, co zostało zrobione.
3. **Git + GitHub po każdym updacie:** Po każdej aktualizacji wykonuj `git add`, `git commit` i `git push` na repozytorium `https://github.com/AmiQuitO/Calavera-Bastion-game.git` (gałąź `main`). Po zmianach w kodzie gry przebudowuj też `dist\Calavera Bastion.exe`.
4. **Zasada nowych mechanik:** Przy wdrażaniu nowych wież/jednostek na podstawie opisów użytkownika **nie implementuj od razu zupełnie nowych mechanik symulacji w `sim.py`** — najpierw zapisz je szczegółowo w Sekcji 3 poniżej, a w kodzie wdrażaj grafiki, pociski i to, co działa na obecnych mechanikach.
5. **Techniczne reguły UI:** Teksty wewnątrz gry trzymamy po **angielsku**; czcionka `Segoe Print` nie posiada znaku `★` (`\u2605`) i ma wysoki górny padding — do gwiazdek zawsze używaj `draw_star_poly`, a do ciasnych pigułek/liczb `blit_text_centered`. Nie przejmuj się na tym etapie starym balansem ani kompatybilnością ze starymi 24 poziomami.

---

## 2. Główny Plan Rozwoju — Nowy Rozdział *Calavera Bastion*

### Etap 1: Całkowita aktualizacja wież, pocisków i jednostek — [DONE]
- Odbiór grafik referencyjnych (24 wieże izometryczne + pociski/jednostki) oraz specyfikacji v2.
- Przeprojektowanie wszystkich 24 wież SVG (`art_towers.py`) z dodaną obsługą szkieletów, 6 jednostek blokerów (`art_enemies.py`), 20 ikonek radialnych (`art_world.py`), pocisków i efektów trafień (`render.py`) oraz nazw/opisów (`data_towers.py`, `progress.py`).
- Wszystkie zupełnie nowe mechaniki v2 zapisane czysto w Sekcji 3 poniżej na etap przebudowy `sim.py`.

### Etap 2: Nowe grafiki ekranu głównego i mapy świata *(NASTĘPNY)*
- Nowa ilustrowana oprawa ekranu tytułowego (*TitleScene*) dopasowana do odświeżonego stylu artystycznego **Calavera Bastion**.
- Nowa oprawa wizualna mapy kampanii (*MapScene*) zaprojektowana od zera pod **5 zróżnicowanych biomów**.

### Etap 3: Nowa kampania — 5 biomów × 6 poziomów (L1–L30), nowe hazardy i autorskie mapy
- **Nowa kolejność biomów (5 × 6 = 30 poziomów):**
  1. **Biom I (L1–L6): Marigold Desert** — pustynne kaniony, aksamitki *cempasúchil*; Boss **L6: *Tortuga de Mosaico*** (zastępuje *Xolo-Gusano*).
  2. **Biom II (L7–L12): Aztec Temples** — przeniesiony z 3. miejsca (jadeit, obsydian, złoto, Mictlan); Boss **L12: *Mictlantecuhtli***.
  3. **Biom III (L13–L18): Panteón Night** — nocny cmentarz, świece, folklor *El Charro Negro*; Boss **L18: *El Charro Negro***.
  4. **Biom IV (L19–L24): Cenote de Xibalbá (NOWY)** — podziemne jaskinie Majów, woda, mostki linowe, pływające świece *veladoras*, turkus/indygo/złoto; hazardy `cenote_tide` (woda zalewająca najniższe odcinki trasy) i `xibalba_mist` (mgła/echa utrudniające namierzanie lub spowalniające umiejętności); Boss **L24: *Señor del Cenote*** (Faza 1: gasi pochodnie wzdłuż trasy; Faza 2: rozbija taflę wody i przyzywa efemeryczne echa wrogów z poprzednich fal).
  5. **Biom V (L25–L30): Ciudad de los Muertos** — finał kampanii (fiesta, lampiony, *La Catrina*, *alebrije*); Boss **L30: *Reina Catrina***.
- **Harmonogram odblokowań wież (L1–L30, styl Kingdom Rush, pełny dostęp do S1/S2 po odblokowaniu specjalizacji):**
  - *Biom I (Desert):* L1 `T1 + moc 1`, L2 `T2 + moc 2`, L3 `T3`, L4 `Dystans (A)`, L5 `Blokery (A)`, L6 `Magia (A)`.
  - *Biom II (Aztec):* L7 `—`, L8 `Artyleria (A)`, L9 `—`, L10 `Magia (B)`, L11 `—`, L12 `Blokery (B)`.
  - *Biom III (Panteón):* L13 `—`, L14 `Dystans (B)`, L15 `—`, L16 `Artyleria (B)`, L17 `—`, L18 `—`.
  - *Biom IV (Cenote):* L19 `Blokery (C)`, L20 `—`, L21 `—`, L22 `Artyleria (C)`, L23 `—`, L24 `—`.
  - *Biom V (Ciudad):* L25 `Dystans (C)`, L26 `—`, L27 `—`, L28 `Magia (C)`, L29 `—`, L30 `—`.
- **Rozszerzenie silnika i muzyki (`settings.py`, `render.py`, `scenes.py`, `sound.py`):** dodanie 5. biomu, aktualizacja kolejności oraz nowych hazardów środowiskowych.
- **Własnoręcznie projektowane mapy użytkownika:** recenzja każdego układu przez agenta i konkretne propozycje ulepszeń (czytelność ścieżek, chokepointy, rozmieszczenie pól pod wieże, kompozycja dekoracji).
- **Poprawka renderowania skrzyżowań i dekoracji mapowych (`render.py`, `levels.py`):**
  - Rysowanie dróg w **3 globalnych przebiegach** (najpierw obrys `INK` wszystkich ścieżek, potem krawędź `path_edge` wszystkich ścieżek, na końcu wypełnienie `path` wszystkich ścieżek), aby na złączeniach i skrzyżowaniach drogi zlewały się gładko zamiast nachodzić obrysami jedna na drugą.
  - Pilnowanie (w walidatorze i przy projektowaniu scenerii, np. aren/koloseum), aby wielkie obiekty scenerii nigdy nie nachodziły na pola budowy wież (`spots`).

### Etap 4: Całkiem nowi przeciwnicy i ich grafiki
- Nowy zestaw przeciwników i bossów dopasowany do 5 biomów i ich unikalnych mechanik (`data_enemies.py`, `sim.py`).
- **Nowy Boss Biomu I (L6): *Tortuga de Mosaico*** (pustynny żółw ze skorupą z mozaiki/obsydianu, świecami i aksamitkami — zastępuje *Xolo-Gusano*):
  - *Faza 1 (ze skorupą):* bardzo wolny, wysoki pancerz (kontra: świeżo odblokowana Magia A na L6); co `3s` stawia jajko, które po `2s` wykluwa `3` szybkie małe żółwiki o niskim HP (tapnięcie w jajko przed `2s` rozbija je).
  - *Przejście do Fazy 2:* po utracie skorupy jej odłamki lecą po mapie i stawiają ok. `5` jajek na różnych odcinkach ścieżek.
  - *Faza 2 (bez skorupy):* wyraźnie szybszy (biegnie), jajka rzadziej — co `6s` (również `2s` do wyklucia, `3` żółwiki, tapowalne). Okresowo zatrzymuje się na wyraźną regenerację pancerza — `3` kliknięcia w bossa w ciągu `2s` przerywają ją; w przeciwnym razie odzyskuje `10% HP` i wraca do Fazy 1.
- Nowe proceduralne grafiki SVG wszystkich wrogów i bossów (`art_enemies.py`, `art_city.py`) spójne z nowym kierunkiem artystycznym.
- Dopiero po zamknięciu nowych wież, map i wrogów — docelowe strojenie balansu całej kampanii.

---

## 3. Kolejka Nowych Mechanik do Wdrożenia Później (Backlog z Opisów Wież / Biomów)

*(Zupełnie nowe mechaniki wyodrębnione z projektu „Nowe Wieże v2” — zapisane tutaj zamiast natychmiastowej implementacji w `sim.py`, do wdrożenia w dedykowanym etapie przebudowy symulacji.)*

### 3A. Globalne limity kumulacji (Anti-OP w `sim.py`)
1. **Limit redukcji pancerza i MR:** łączna redukcja pancerza fizycznego lub odporności magicznej na jednym celu maks. **40%**.
2. **System podatności (`vuln_mult`, `vuln_timer`):** łączny mnożnik zwiększonych obrażeń na jednym celu maks. **×1,35** (wykorzystywany przez *Znak Łowcy* +15% fiz. i *Świetlisty Ślad* +15% all).
3. **Diminishing Returns na ogłuszenie (Stun DR):** każde kolejne ogłuszenie w oknie `6s` trwa o `50%` krócej; po 3. ogłuszeniu cel zyskuje `3s` pełnej odporności.
4. **Kolejność liczenia obrażeń:** bonusy mapowe (np. przyszły *Ołtarz Krwawej Wagi* `2× DMG`) naliczane po limitach podatności.

### 3B. Nowe mechaniki wież i specjalizacji (v2)
5. **Ciągła wiązka narastająca (*Soczewka Słońca / Helio Spire*):** promień magiczny na jednym celu zwiększa obrażenia w ciągu `3,0s` (`2,2s` z S1) do maks. `×1,8` i resetuje się po zmianie celu; co `10s` puls odsłaniający ukrytych/podkopanych wokół podstawy (S2).
6. **Inteligentny priorytet i przerywanie stanów (*Wieża Sokołów*):** priorytet `latające -> najszybsze -> niskie HP`, rozrywanie lekkich osłon i przerywanie stanów specjalnych wroga (podkopanie, rzucanie tarcz, regeneracja, bęben — S1) + *Znak Łowcy* (+15% fiz. na `4s`, S2).
7. **Redukcja MR i oczyszczanie buffów/tarcz (*Latarnia Duchów*, *Kocioł Dynamitowy*):** status `mr_shred` (`-15% MR` na `3s`), zdejmowanie losowych buffów/tarcz z maks. 3 celów co `9s` (*Oczyszczenie*) oraz skracanie aur prędkości/leczenia (*Rozbłysk Prochu*).
8. **Nowe mechaniki blokerów:**
   - *Strażnica Tarczowników:* negacja pierwszej szarży/odepchnięcia + unieruchomienie tarczą `1,5s` co `8s` (S1); `-40%` obrażeń od trucizn/DoT i lepsza przeżywalność w wodzie (S2).
   - *Krąg Łowców:* 2 silnych wojowników, ignorowanie `30%` pancerza + krwawienie wręcz (S1), leczenie `20%` brakującego HP za każde zabójstwo (S2).
   - *Przystań Włóczników:* rzut harpunem z krótkiego dystansu przed zwarciem, przyciągnięcie/zatrzymanie `1,5s` + **blokada regeneracji HP na `3s`** (S1), odporność na wodę/błoto i `+15%` pancerza przy wodzie/strefach spowolnienia (S2).
9. **Zdejmowanie uników, obrażenia mieszane i interakcja z *Zniczami Veladora* (*Bateria Iglic*):** zdejmowanie uniku z mroku/zwinności na `3s`, mieszane obrażenia fiz.+mag., magiczne podpalenie DoT `3s` (S1), pasywna aura światła zwalniająca wygasanie pobliskich *Zniczy Veladora* o `40%` i odkrywająca ukrytych (S2).
10. **Licznik co N-tego strzału:**
    - *Armata Powstańcza:* co 3. strzał spowolnienie `30%` (`2s`) + stun `0,6s` podlegający DR (S2) + strefa krwawiących odłamków (`3s`) ze szczerbieniem pancerza `-20%` (S1).
    - *Kocioł Dynamitowy:* kołowa fala uderzeniowa wokół wieży trafiająca także cele latające; co 3. wybuch slow `25%` (`2,5s`, S1).
    - *Wagonowy Moździerz:* co 2. strzał odrzut o `1` kafelek + przerwanie ładowanych akcji (S1), mniejsza kara na zalanych padach (`-10%` zamiast `-25%`), zdjęcie eteryczności + `+15%` podatności (S2).
    - *Wiatrak Ostrzy:* fizyczne rykoszety dysku na 1–2 dodatkowe cele (`70%` / `45%` DMG, S1) + co 6. strzał wachlarz spowalniający `20%` na `2s` (S2).
11. **Egzekucja progowa + zwrot CD i uciszenie aur (*Ołtarz Egzekucji*):**
    - S1 *Wyrok:* co `12s` natychmiastowe zabicie zwykłego wroga poniżej `30%` HP (lub wysoki cios w bossa/mini-bossa) + skrócenie CD o `4s` przy udanej egzekucji.
    - S2 *Cisza Aury:* co `14s` pieczęć wyłączająca aury leczenia i prędkości u elit/wsparcia na `4s`.
12. **Harmonogram odblokowań na 30 poziomów (5 biomów, L1–L30):** rozciągnięcie odblokowań specjalizacji na L4–L28 i natychmiastowy pełny dostęp do ulepszeń S1/S2 po odblokowaniu danej specjalizacji.

---

## 4. Zachowane Pomysły Rozwojowe na Przyszłość (Po Głównej Przebudowie)

Zachowane z wcześniejszego researchu elementy, które nadal pasują do nowego rozdziału gry:
1. **Ofrenda Ancestor Altar (meta-progresja za gwiazdki):** wydawanie zdobytych gwiazdek na ołtarzu przodków (odwracalne drzewko pasywnych ulepszeń dla klas wież, mocy i ekonomii).
2. **Grywalny Bohater (+ modułowy towarzysz Alebrije):** 1 przesuwalny bohater na mapie ze zdobywaniem poziomów w trakcie bitwy i aktywną umiejętnością (np. *Xolo Spirit Guide*, *El Mariachi*, *Luchador Champion*).
3. **Priorytet celowania wież (`FIRST` / `LAST` / `STRONG` / `CLOSE`):** przełącznik w menu radialnym wieży.
4. **Folklorowe mini-eventy na mapie:** *Chaneque / Alux* (drobna ofiara za błogosławieństwo), dropy *Pan de Muerto*, strefy płatków *Cempasúchil* (ujawnianie ukrytych wrogów / oczyszczanie debuffów) oraz *Fiesta Rhythm Surge*.
5. **Tryb Endless (*Fiesta Freeplay*) oraz opcjonalne Mutatory przed bitwą.**
6. **Automatyzacja wydań (`build_exe.ps1` + `.spec` w repo) i UI Glyph Guard** (automatyczny test pilnujący, by żaden napis UI nie używał znaków brakujących w `Segoe Print`).
7. **Muzyka z Lyria 4 (AI Studio) — folder `tracks/` + crossfade w `sound.py`:**
   - **Gotowe (6/16 utworów, ~20 MB MP3):**
     - `Lantern Plaza - M.mp3` (Menu / Mapa — *Calm*)
     - `Marigold Oasis - C1.mp3`, `Desert Ambush - T1.mp3`, `Desert Showdown - B1.mp3` (*Marigold Desert* — Biom I)
     - `Midnight Crypt - C2.mp3`, `Phantom Watch - T2.mp3` (*Panteón Night* — w nowej kolejności **Biom III**)
   - **Do dogenerowania później (10 utworów):**
     - *Panteón Night* (nowy Biom III): `Boss`
     - *Aztec Temples* (nowy Biom II): `Calm`, `Tense`, `Boss`
     - *Cenote de Xibalbá* (nowy Biom IV): `Calm`, `Tense`, `Boss`
     - *Ciudad de los Muertos* (nowy Biom V): `Calm`, `Tense`, `Boss`
   - **Integracja po zebraniu paczki:** konwersja do lekkiego `.ogg` (~128 kbps), normalizacja głośności, przycięcie ciszy pod pętlę oraz **2-kanałowy crossfade (`1.0–1.5s`)** w `sound.py` zamiast twardego cięcia.
   - **Gotowe prompty do Lyria 4 — PEŁNY ZESTAW 16 UTWORÓW (od nowa, spójny poważniejszy styl)** *(spokojniejsze, melancholijne i filmowe `Calm` — bez „dziecięcego” nastroju — napięte `Tense` oraz mocno dramatyczne, mroczno-orkiestrowe `Boss`)*:
     - **0. Menu & Campaign Map — `Calm`:**
       `Intimate melancholic acoustic soundtrack, quiet candlelit Mexican plaza at dusk during Dia de los Muertos, 6/8 time, A minor, 74 BPM, slow expressive solo nylon-string guitar, soft warm cello drone, subtle deep guitarron bass, nostalgic dignified and calm atmosphere, mature cinematic game menu music, no cheerful vibes, no vocals, seamless loop.`
     - **Biom I: Marigold Desert — `Calm`:**
       `Minimalist atmospheric desert folk soundtrack, vast sunlit Mexican canyon lined with marigold flowers in late afternoon shadow, 6/8 time, A harmonic minor, 76 BPM, slow sparse nylon-string guitar arpeggios, warm low acoustic bass, subtle wind-like bowed strings, calm solemn and contemplative mood, mature cinematic tone, no playful melodies, no vocals, seamless loop.`
     - **Biom I: Marigold Desert — `Tense`:**
       `Suspenseful cinematic desert combat music, ambush approaching through dusty marigold canyons, 6/8 time, A harmonic minor, 98 BPM, urgent rhythmic nylon-string guitar ostinato, brooding low cello pulse, dry wooden percussion and muted shakers, serious rising tension, mature dark western folk atmosphere, no vocals, seamless loop.`
     - **Biom I: Marigold Desert — `Boss`:**
       `Massive dramatic orchestral desert boss battle music, colossal stone-shelled guardian awakening in a scorching canyon, 6/8 time, A harmonic minor, 108 BPM, thunderous low war drums and heavy timpani, roaring dark brass and tragic heroic trumpet motifs, ferocious flamenco-style guitar strums, aggressive string ostinato, intense mythic confrontation, no vocals, seamless loop.`
     - **Biom II: Aztec Temples — `Calm`:**
       `Atmospheric dark ambient folk music, ancient ruined Aztec temple at dusk, slow solitary wooden marimba and breathy clay flute in 6/8 time, D minor Dorian, 78 BPM, deep warm cello drone, subtle echoing stone cavern reverb, solemn mysterious and reflective mood, mature cinematic soundtrack, no playful melodies, no vocals, seamless loop.`
     - **Biom II: Aztec Temples — `Tense`:**
       `Suspenseful cinematic combat soundtrack, ancient Aztec temple awakening under threat, steady brooding wooden marimba ostinato and low breathy bone flute in 6/8 time, D minor Dorian, 98 BPM, muted tribal frame drums, dry seed shakers, tight dark string tension, serious ominous atmosphere, no vocals, seamless loop.`
     - **Biom II: Aztec Temples — `Boss`:**
       `Colossal epic dark orchestral boss theme, ancient Aztec god of the underworld rising from obsidian stone, 6/8 time, D minor harmonic, 108 BPM, pounding ritual war drums and massive taiko impacts, roaring low brass and menacing trombones, frantic jagged marimba and bone-flute accents, relentless apocalyptic tension, dark cinematic fantasy, no vocals, seamless loop.`
     - **Biom III: Panteón Night — `Calm`:**
       `Somber atmospheric nocturnal soundtrack, silent candlelit Mexican cemetery at midnight in heavy fog, 6/8 time, E minor Phrygian, 72 BPM, slow distant church organ pad, delicate mournful nylon guitar and sparse deep bell resonance, melancholic sacred stillness, mature gothic Dia de los Muertos mood, no cute music-box vibes, no vocals, seamless loop.`
     - **Biom III: Panteón Night — `Tense`:**
       `Eerie suspenseful combat soundtrack, restless spirits marching through a misty midnight graveyard, 6/8 time, E minor Phrygian, 96 BPM, tense tremolo low strings, somber organ ostinato, stark distant bell tolls, dry ticking percussion and muted shakers, serious creeping dread, dark gothic folk tone, no vocals, seamless loop.`
     - **Biom III: Panteón Night — `Boss`:**
       `Dark cinematic orchestral boss battle music, gothic Mexican Dia de los Muertos tragedy, 6/8 time, E minor Phrygian, 102 BPM, thunderous low war drums and timpani, ominous pipe organ chords, soaring mournful cathedral bells, menacing low brass stabs and dramatic string ostinato, intense dread and mythic confrontation, mature dark fantasy tone, no vocals, seamless loop.`
     - **Biom IV: Cenote de Xibalbá — `Calm`:**
       `Minimalist dark atmospheric soundtrack, deep subterranean Mayan cenote cave lit by lone floating candles, 6/8 time, C minor Dorian, 72 BPM, slow sparse nylon guitar and reverberant harp notes, distant water drips, deep brooding bass pad, tranquil melancholic and hauntingly sacred stillness, mature cinematic score, no playful tones, no vocals, seamless loop.`
     - **Biom IV: Cenote de Xibalbá — `Tense`:**
       `Tense moody cinematic soundtrack, rising dark tide inside an ancient flooded Mayan cavern, 6/8 time, C minor Dorian, 95 BPM, pulsing low strings and urgent sparse harp ripples, hollow echoing percussion, subtle shaker rhythm, creeping claustrophobic suspense, serious dark fantasy mood, no vocals, seamless loop.`
     - **Biom IV: Cenote de Xibalbá — `Boss`:**
       `Massive dramatic orchestral boss battle music, Lord of the Underworld awakening beneath dark cenote waters, 6/8 time, C minor harmonic, 106 BPM, cavernous booming timpani and crashing metal swells, furious low brass blasts, chilling choir-less organ and dark string tremolos, sharp metallic bell hits, desperate terrifying climax, no vocals, seamless loop.`
     - **Biom V: Ciudad de los Muertos — `Calm`:**
       `Melancholic intimate twilight soundtrack, quiet lantern-lit colonial Mexican courtyard after midnight during Dia de los Muertos, 6/8 time, G minor, 76 BPM, slow expressive solo nylon-string guitar, warm mourning cello harmony, soft distant acoustic bass, dignified nostalgic and bittersweet nocturnal calm, mature cinematic tone, no cheerful carnival vibes, no vocals, seamless loop.`
     - **Biom V: Ciudad de los Muertos — `Tense`:**
       `Dramatic suspenseful action score, shadowy midnight siege through candlelit Mexican cobblestone streets, 6/8 time, G minor harmonic, 102 BPM, tight driving acoustic guitar strums, brooding viola and cello ostinato, sharp muted trumpet stabs, crisp dry percussion and shakers, serious urgent momentum, no vocals, seamless loop.`
     - **Biom V: Ciudad de los Muertos — `Boss`:**
       `Grand tragic epic final boss battle music, ultimate Dia de los Muertos showdown beneath a burning night sky, 6/8 time, G minor harmonic, 114 BPM, thunderous orchestral war drums and pounding timpani, blazing tragic dual trumpets soaring over heavy low brass and ferocious strings, frantic dark flamenco-style guitar rasgueados, colossal dramatic finale, no cheerful vibes, no vocals, seamless loop.`
