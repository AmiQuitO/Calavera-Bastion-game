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

### Etap 1: Całkowita aktualizacja wież, pocisków i jednostek *(TERAZ — oczekuje na wzory i opisy)*
- Odbiór grafik referencyjnych oraz opisów nowych wież, ich pocisków i jednostek od użytkownika.
- Rozpisanie planu implementacji przed edycją kodu.
- Przeprojektowanie generatorów SVG wież (`T1–T3` + specjalizacje), jednostek oraz dopasowanych ikonek menu radialnego (`art_towers.py`, `art_world.py`).
- Wdrożenie nowych wyglądów pocisków, animacji lotu i efektów trafień (`render.py`).
- Aktualizacja nazw, opisów i parametrów w `data_towers.py` oraz `Ofrenda Codex` (`scenes.py`) na bazie istniejących mechanik.
- Wyodrębnienie wszystkich **zupełnie nowych mechanik** do Sekcji 3 poniżej na dedykowany etap implementacji w `sim.py`.

### Etap 2: Nowe grafiki ekranu głównego i mapy świata
- Nowa ilustrowana oprawa ekranu tytułowego (*TitleScene*) dopasowana do odświeżonego stylu artystycznego **Calavera Bastion**.
- Nowa oprawa wizualna mapy kampanii (*MapScene*) zaprojektowana od zera pod **5 zróżnicowanych biomów**.

### Etap 3: Nowa kampania — 5 biomów, nowe hazardy i autorskie mapy
- Rozszerzenie struktury gry z 4 do **5 biomów** o wyraźnie odmiennych motywach rozgrywki i paletach (`settings.py`, `render.py`, `scenes.py`, `sound.py`).
- Zaprojektowanie i wdrożenie **nowych hazardów środowiskowych** dedykowanych poszczególnym biomom.
- Wdrażanie **własnoręcznie projektowanych przez użytkownika map** — recenzja każdego układu przez agenta i konkretne propozycje ulepszeń (czytelność ścieżek, chokepointy, rozmieszczenie pól pod wieże, kompozycja dekoracji).
- **Poprawka renderowania skrzyżowań i dekoracji mapowych (`render.py`, `levels.py`):**
  - Rysowanie dróg w **3 globalnych przebiegach** (najpierw obrys `INK` wszystkich ścieżek, potem krawędź `path_edge` wszystkich ścieżek, na końcu wypełnienie `path` wszystkich ścieżek), aby na złączeniach i skrzyżowaniach drogi zlewały się gładko zamiast nachodzić obrysami jedna na drugą.
  - Pilnowanie (w walidatorze i przy projektowaniu scenerii, np. aren/koloseum), aby wielkie obiekty scenerii nigdy nie nachodziły na pola budowy wież (`spots`).

### Etap 4: Całkiem nowi przeciwnicy i ich grafiki
- Nowy zestaw przeciwników i bossów dopasowany do 5 nowych biomów i ich unikalnych mechanik (`data_enemies.py`, `sim.py`).
- Nowe proceduralne grafiki SVG wszystkich wrogów i bossów (`art_enemies.py`, `art_city.py`) spójne z nowym kierunkiem artystycznym.
- Dopiero po zamknięciu nowych wież, map i wrogów — docelowe strojenie balansu całej kampanii.

---

## 3. Kolejka Nowych Mechanik do Wdrożenia Później (Backlog z Opisów Wież / Biomów)

*(Tutaj dopisujemy wszystkie zupełnie nowe mechaniki wynikające z przesyłanych opisów wież, pocisków, jednostek, hazardów i wrogów, zanim zaczniemy przebudowywać `sim.py`.)*

- *(Oczekuje na pierwszą paczkę opisów wież i jednostek od użytkownika.)*

---

## 4. Zachowane Pomysły Rozwojowe na Przyszłość (Po Głównej Przebudowie)

Zachowane z wcześniejszego researchu elementy, które nadal pasują do nowego rozdziału gry:
1. **Ofrenda Ancestor Altar (meta-progresja za gwiazdki):** wydawanie zdobytych gwiazdek na ołtarzu przodków (odwracalne drzewko pasywnych ulepszeń dla klas wież, mocy i ekonomii).
2. **Grywalny Bohater (+ modułowy towarzysz Alebrije):** 1 przesuwalny bohater na mapie ze zdobywaniem poziomów w trakcie bitwy i aktywną umiejętnością (np. *Xolo Spirit Guide*, *El Mariachi*, *Luchador Champion*).
3. **Priorytet celowania wież (`FIRST` / `LAST` / `STRONG` / `CLOSE`):** przełącznik w menu radialnym wieży.
4. **Folklorowe mini-eventy na mapie:** *Chaneque / Alux* (drobna ofiara za błogosławieństwo), dropy *Pan de Muerto*, strefy płatków *Cempasúchil* (ujawnianie ukrytych wrogów / oczyszczanie debuffów) oraz *Fiesta Rhythm Surge*.
5. **Tryb Endless (*Fiesta Freeplay*) oraz opcjonalne Mutatory przed bitwą.**
6. **Automatyzacja wydań (`build_exe.ps1` + `.spec` w repo) i UI Glyph Guard** (automatyczny test pilnujący, by żaden napis UI nie używał znaków brakujących w `Segoe Print`).
