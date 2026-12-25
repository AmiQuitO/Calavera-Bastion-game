# Calavera Bastion — What Done (Historia Zmian / Commit Log)

Ten plik dokumentuje ukończone etapy prac nad grą w formacie **"Nazwa commita"** + opis wprowadzonych zmian.

---

### "Initial commit: Oasis Defence 2.0 (Dia de los Muertos)"
Pełna bazowa wersja gry z proceduralną grafiką SVG i syntezą dźwięku/muzyki `numpy` + `pygame-ce`, obejmująca wszystkie wcześniejsze poprawki audytowe oraz duży pakiet UI/UX/QOL:
- **Poprawki symulacji, renderowania i map ( dawne Kroki 1–7):** naprawienie crasha `_damage_enemy` w pułapkach i szarży byka (`sim.py`), poprawa wyrównania i warstwowania (Z-order) bramy *Ofrenda Gate* oraz górnego baneru *papel picado*, wielościeżkowe pulsujące ikony czaszek wywołania fali z podglądem konkretnej linii, wzbogacenie scenerii biomów i automatyczne testy kolizji w `tools/validate_levels.py`, wskaźnik faz *Aztec Calendar* w HUD-zie, naprawa synchronizacji szarży `colosseum_bull` oraz brakujących efektów cząsteczkowych.
- **Poprawki czytelności UI i migracja zapisu pod `.exe`:** poprawa pionowego centrowania cyfr i pigułek tekstowych dla czcionki `Segoe Print` (`blit_text_centered`), wektorowe gwiazdki (`draw_star_poly`) zamiast brakującego znaku Unicode, zapis `save_data.json` obok pliku `.exe`, przejście do kolejnego poziomu prosto z ekranu zwycięstwa.
- **Pakiet UI, UX & QOL:** dodanie ilustrowanego **Ofrenda Codex** (zakładki *Enemies*, *Bosses*, *Towers*, *Hazards* z sylwetkami nieodkrytych wrogów i oknem szczegółów), odznak pancerza i odporności magicznej obok pasków HP, podglądu bonusu złota i skrócenia CD za wczesne wezwanie fali, skrótów klawiszowych (`Space`, `1`, `2`, `F`, `R`, `Esc`), prędkości `3x` z podkrokami fizyki, przełącznika `AUTO` (auto-wave), rozbudowanego menu pauzy oraz okna ustawień z osobnymi suwakami głośności **SFX** i **Music** oraz dwustopniowym resetem zapisu.
- **20 tematycznych ikonek radialnych i natychmiastowa faza przygotowań:** zastąpienie miniaturek wież w kole wyboru 20 autorskimi ikonkami SVG w klimacie Meksyku i *Día de los Muertos* (budowa, ulepszenia ze złotym szewronem, 12 specjalizacji) oraz natychmiastowe budowanie/ulepszanie wież i przestawianie punktów zbiórki jednostek przed startem 1. fali (`state == "pre"`).

### "Rename game to Oasis Defence"
Uproszczenie nazwy projektu z *Oasis Defence 2.0* na *Oasis Defence* w tytule okna, na ekranie tytułowym, w docstringach modułów Pythona, raportach balansu oraz plikach dokumentacji (`README.md`, `DOCUMENTATION.md`, `whatnext.md`).

### "Rename game to Calavera Bastion"
Przemianowanie gry w całym kodzie, interfejsie i dokumentacji na docelową nazwę **Calavera Bastion** (*Calavera Bastion - Dia de los Muertos*), weryfikacja układu nowej karty tytułowej oraz wygenerowanie samodzielnego pliku wykonywalnego `Calavera Bastion.exe`.

### "Rework stars to 3 campaign + 2 post-Hard challenges (Heroic & Iron)"
Przebudowa systemu gwiazdek i trudności na styl *Kingdom Rush* przy zachowaniu puli 5 gwiazdek na poziom:
- Kampania przyznaje od **1 do 3 złotych gwiazdek** (`EASY` max 1, `MEDIUM` max 2, `HARD` max 3), a ukończenie poziomu na `HARD` (niezależnie od liczby zachowanych żyć) odblokowuje dwa dodatkowe wyzwania na danej mapie.
- Dodanie trybów **HEROIC** (4. turkusowa gwiazdka — 1 życie, skondensowane fale, rotacyjne zasady: *Solo Manos*, *Camino Maldito*, *Sin Magia*, *Sin Polvora*, *Fiesta de Oro*) oraz **IRON** (5. magentowa gwiazdka — 1 życie, 1 ciągła megafala z zachowaniem bossów i ochroną przeciwlotniczą, blokady wybranych klas wież), bez modyfikatora przyspieszającego wrogów (*Doble Prisa*).
- Automatyczna migracja starszych plików `save_data.json`, kłódki `BAN` w kole budowy i na mocach, baner zasad na karcie intro oraz dedykowane ekrany zwycięstwa.

### "Organize whatnext/whatdone roadmap and add Google AI Pro model guide"
Uporządkowanie dokumentacji pod nowy rozdział rozwoju gry po zmianie nazwy folderu projektu na `Calavera Bastion`:
- Utworzenie pliku `whatdone.md` z historią zmian pogrupowaną według commitów.
- Dodanie na szczycie `whatnext.md` praktycznego przewodnika doboru modeli i poziomów mocy (*Thinking Effort*) w pakiecie **Google AI Pro** w Antigravity pod konkretne zadania (oszczędzanie wspólnej puli 5h/tygodniowej).
- Usunięcie z `whatnext.md` nieaktualnych punktów ze starej 4-biomowej kampanii oraz zadań już wykonanych, z zachowaniem wartościowych pomysłów w backlogu i rozpisaniem nowej 4-etapowej mapy drogowej (nowe wieże/pociski/jednostki, nowe menu i mapa, 5 biomów z autorskimi mapami i nowymi hazardami + gładkie łączenie dróg, nowi przeciwnicy).

### "Overhaul all 24 towers, blockers, projectiles, and radial icons to isometric reference style"
Pełne wdrożenie **Etapu 1** nowego rozdziału rozwoju gry na podstawie planszy referencyjnej oraz specyfikacji v2 (z zapisaniem zupełnie nowych mechanik do kolejki w `whatnext.md`):
- **24 nowe wieże izometryczne SVG (`art_towers.py`):** 12 wież bazowych (*Bone Archer Watch*, *Pilgrim Guardhouse*, *Incense Shrine*, *Rebel Cannon* T1–T3) oraz 12 specjalizacji (*Sniper Watch*, *Lantern Bolt*, *Disc Spinner*, *Lasso Corral*, *Jaguar Lodge*, *Tidewarden Dock*, *Helio Spire*, *Spirit Prism*, *Soul Guillotine*, *Volcano Cauldron*, *Tolling Arch*, *Steam Mortar*), wszystkie na izometrycznych cokołach z dodaną obsługą szkieletów (strzelcy, artylerzyści, kapłani, latarnik, inżynier parowy, operator wiatraka).
- **6 nowych jednostek blokerów (`art_enemies.py`, `sim.py`):** osobne sprite'y dla bazowych baraków T1 (pałka), T2 (kapelusz słomiany i maczuga) i T3 (tarcza i włócznia) oraz dla specjalizacji (*Lasso Vaquero*, *Aztec Jaguar Warrior*, *Tidewarden Sailor*).
- **Nowe pociski i efekty trafień (`render.py`, `sim.py`):** indywidualne wizualizacje pocisków dla każdej wieży i poziomu (strzały z kościanym grotem, pociski karabinowe, płonące bełty-latarenki, wirujące 4-ramienne dyski, kule ognia/kadzidła/płonące czaszki, złoty promień słońca, turkusowe groty jadeitu, fioletowo-złote romby, bomby z lontem, pęki dynamitu, granaty moździerzowe, głazy magmy, niebieskie pierścienie dźwiękowe i kule pary/wody zostawiające kałuże).
- **Odświeżone 20 ikonek menu radialnego i opisy (`art_world.py`, `data_towers.py`, `progress.py`):** pełna spójność nazw, opisów, odblokowań i *Ofrenda Codex*.
- **Nowe mechaniki v2 zapisane w `whatnext.md` (Sekcja 3):** limity Anti-OP (40% shred, ×1,35 podatność, Stun DR) i unikalne mechaniki 12 specjalizacji odłożone czysto na etap przebudowy `sim.py`.

### "Center isometric towers on pedestals and fix sprite gaps"
Dopracowanie geometrii i wyśrodkowania wszystkich 24 wież izometrycznych oraz sprite'ów jednostek na podstawie szczegółowej kontroli wizualnej:
- **Wyśrodkowanie brył na izometrycznych cokołach (`art_towers.py`):** wyrównanie podstaw wszystkich wież względem środka cokołu (`_iso_pad`), usunięcie pustych marginesów z przodu platform i pewne osadzenie obsługujących je szkieletów wewnątrz obrysu podestu.
- **Poprawki szczegółowe dla kluczowych wież (`art_towers.py`):**
  - *Sniper Watch*: wyśrodkowanie baszty, przeniesienie łukowych drzwi na prawą ścianę (z dala od krawędzi narożnika), dodanie szczeliny okiennej na lewej ścianie oraz czyste osadzenie słupków baldachimu na blankach.
  - *Jaguar Lodge*: ciasne spasowanie 3 poziomów piramidy bez szczelin między kondygnacjami, płynne schody i wbicie obu włóczni bezpośrednio w narożniki podestu.
  - *Rebel Cannon T1–T3*: wyśrodkowanie dział i wózków na cokołach, wypełnienie środka koła w T1 i dodanie stosu kul w przednim rogu, dodanie drewnianej podstawy pod lufę T2 oraz rozszerzenie bunkra z worków z piaskiem, a także uporządkowanie piramidy kul w T3.
- **Wyraźniejsze kontury Wojownika Jaguara (`art_enemies.py`):** dodanie ciemnego obrysu za kościanymi nogami oraz lewego ramienia trzymającego włócznię, dzięki czemu sprite nie zlewa się z jasnym tłem.

### "Redesign Guard T1-T3 (Mexican Revolution), Archer T1-T3 height progression, and Shrine T1-T2"
Przebudowa wizualna i spójna progresja trzech bazowych linii wież oraz jednostek blokerów (`art_towers.py`, `art_enemies.py`, `data_towers.py`):
- **Guard T1–T3 — budynki Rewolucji Meksykańskiej (`art_towers.py`):**
  - *T1 (Casa de Adobe)*: zwykły parterowy domek z gliny z drewnianymi belkami (*vigas*), drzwiami, oknem, czerwoną chustą rewolucyjną i lampionem.
  - *T2 (Puesto Rebelde)*: rozbudowany posterunek z gliny z **daszkiem na 4 słupkach**, workami z piaskiem, skrzynią z zaopatrzeniem, nagietkami i czerwoną chorągiewką.
  - *T3 (Cuartel Revolucionario)*: ufortyfikowana hacjenda z kratą w bramie, tarczą z herbem czaszki, blankami, workami z piaskiem na dachu, dzwonnicą i powiewającą **flagą meksykańską (zieleń–biel–czerwień)**.
- **Guard T1–T3 — jednostki w Wariancie A bez dzid (`art_enemies.py`):**
  - *T1 (Campesino)*: biały chłopski strój *manta*, czerwona chusta na szyi i drewniana pałka.
  - *T2 (Zapatista)*: szerokie słomiane sombrero, pasiate *serape*, pojedynczy pas nabojowy i stalowa maczeta.
  - *T3 (Comandante / Dorado)*: ciemny mundur oficerski, dwa skrzyżowane pasy nabojowe (X), czarne sombrero ze złotym obszyciem, stalowa tarcza z czaszką i zakrzywiona szabla kawaleryjska.
- **Archer T1–T3 — spójna terakotowa rodzina rosnąca wysokością (`art_towers.py`):** wszystkie trzy poziomy dzielą styl terakotowej baszty *adobe* i rosną wyraźnie przy każdym ulepszeniu (`h=16` z drewnianą poręczą i 1 łucznikiem → `h=24` z płóciennym baldachimem i 2 łucznikami → `h=32` z blankami, girlandą nagietków i sztandarem).
- **Shrine T1–T2 (`art_towers.py`):** usunięcie nagietków ze schodków w T1 dla czystego ołtarza; w T2 dodanie lewitującej czaszki w identycznym punkcie co T3 `(32, 43)` oraz 3 świeczek na schodkach (mniej niż 4 w T3).

### "Rework Lasso Corral, Steam Mortar, Sniper rifle, Tidewarden pier, and Shrine T1-T3 skulls & candles"
Dalsze dopracowanie szczegółów i przebudowa wybranych wież izometrycznych (`art_towers.py`, `data_towers.py`):
- **Steam Mortar:** odwrócenie moździerza w prawą stronę (zgodnie z działami), usunięcie kamiennego stopnia i bezpośrednie osadzenie większego miedzianego kotła na żeliwnej podstawie na cokole, z dużym manometrem, kominem parowym po lewej i inżynierem w goglach.
- **Sniper Watch:** dodanie długiej, wyraźnie wystającej poza prawą krawędź wieży lufy karabinu snajperskiego z drewnianym łożem, lunetą i mosiężnym wykończeniem.
- **Lasso Corral (pełny rework od zera):** nowa trójwymiarowa pustynna zagroda ranczerska z grubymi murkami adobe, drewnianą bramą z żerdzi, zadaszoną wiatą na 4 słupkach, ranczerem wewnątrz, kaktusem saguaro i dwoma wyraźnymi zwiniętymi złotymi lassami.
- **Tidewarden Dock:** usunięcie kamiennego bloku i muszli — wyśrodkowany, pełny drewniany pomost na palach nad turkusową wodą cenoty z linami cumowniczymi i wiszącą latarnią.
- **Shrine T1–T3:** zamiana świeczki w T1 na duchową czaszkę nad ołtarzem; obniżenie dwustopniowych schodków w T2, aby czaszka wyraźnie i niezależnie lewitowała w powietrzu na tej samej wysokości co w T3; zastąpienie starych świeczek nowym helperem `_wax_candle` z naturalnym knotem i płomykiem w kształcie łezki (3 świeczki w T2, 4 w T3).

### "Align Shrine T1 skull & low step with T2-T3 and add nascent arch pillars on Shrine T2"
Domknięcie spójnej ewolucji architektonicznej **Shrine T1 → T2 → T3** (`art_towers.py`):
- **Shrine T1:** obniżenie kamiennego stopnia do wysokości dolnego stopnia T2 (`h=4.5`) i wyrównanie lewitującej czaszki dokładnie do punktu `(32, 41)` wspólnego dla T1, T2 i T3.
- **Shrine T2:** dodanie po obu bokach schodków dwóch kamiennych filarów z lekko zagiętymi do środka zwieńczeniami, stojących w osi kolumn łuku z T3 — wyraźnie zapowiadających zamknięcie pełnego kamiennego łuku na 3. poziomie.

### "Save 5-biome L1-L30 roadmap, Cenote de Xibalba, and Tortuga de Mosaico boss plan to whatnext"
Zapisanie ogólnego planu rozwoju gry w `whatnext.md`: nowa kolejność 5 biomów × 6 poziomów (`Marigold Desert → Aztec Temples → Panteón Night → Cenote de Xibalbá → Ciudad de los Muertos`), pełna rozpiska odblokowań wież L1–L30, projekt nowego biomu IV (*Cenote de Xibalbá*, hazardy `cenote_tide` i `xibalba_mist`, boss *Señor del Cenote*) oraz dwufazowy projekt nowego bossa Biomu I (*Tortuga de Mosaico*, zastępujący *Xolo-Gusano*).

### "Add initial 6 Lyria 4 music tracks and track checklist"
Dodanie pierwszych 6 utworów muzycznych wygenerowanych w Lyria 4 (AI Studio) do folderu `tracks/` (`Menu`, komplet 3 utworów dla *Marigold Desert* oraz `Calm`/`Tense` dla *Panteón Night*) i zapisanie w `whatnext.md` listy pozostałych 10 utworów do dogenerowania oraz planu integracji z crossfade'em `.ogg` w `sound.py`.

### "Save revised mature Lyria 4 prompts for remaining 10 music tracks"
Zapisanie w `whatnext.md` dopracowanych promptów do Lyria 4 dla pozostałych 10 brakujących utworów (*Panteón Night* Boss, *Aztec Temples*, *Cenote de Xibalbá* oraz *Ciudad de los Muertos* Calm/Tense/Boss) — spokojniejsze, poważniejsze i bardziej filmowe `Calm` (bez „dziecięcego” nastroju) oraz znacznie bardziej dramatyczne, mroczno-orkiestrowe `Boss`.

### "Expand mature Lyria 4 prompt sheet to all 16 music tracks"
Rozszerzenie listy promptów w `whatnext.md` do pełnego, spójnego zestawu **16 utworów** (Menu/Mapa + 5 biomów × `Calm`/`Tense`/`Boss`) do wygenerowania całej ścieżki dźwiękowej od nowa w jednolitej, poważnej i dramatycznej estetyce.
