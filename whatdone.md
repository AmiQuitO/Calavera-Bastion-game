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
