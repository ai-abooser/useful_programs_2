# CV — Stelle (Female Trailblazer, Honkai: Star Rail) | Projekt Overleaf

Gotowy, modularny projekt LaTeX przygotowany do bezpośredniego wrzucenia do **Overleafa**.

## Jak uruchomić w Overleafie?
1. Wejdź na [Overleaf](https://www.overleaf.com/) -> **New Project** -> **Upload Project**.
2. Wybierz pobrany plik `.zip`.
3. Overleaf automatycznie wykryje `cv.tex` jako jedyny plik `.tex` w katalogu głównym i skompiluje dokument w `pdfLaTeX` (jeśli nie, ustaw ręcznie **Menu → Main document → `cv.tex`**; projekt wspiera też `LuaLaTeX` i `XeLaTeX`).

## Jak podmienić grafikę na oficjalny portret Stelle (5 sekund)?
W folderze `img/stelle_avatar.png` znajduje się gotowy, estetyczny emblemat Astral Express / Stellaron (dzięki czemu projekt kompiluje się od razu bez błędów).

Aby wstawić oficjalne zdjęcie / avatar Female Trailblazer (Stelle):
1. Pobierz kwadratowy portret Stelle (np. w formacie `.png` lub `.jpg`).
2. W panelu plików Overleafa otwórz folder `img/`.
3. Kliknij **Upload** i wgraj plik dokładnie pod nazwą `stelle_avatar.png` (nadpisując placeholder).
4. Kliknij **Recompile** — makro `\cvavatar` w `stelle_cv.cls` automatycznie wykadruje obrazek w okrągłą, złoto-obramowaną miniaturę!

> **Wskazówka:** Jeśli wgrywasz pionowy portret (cała sylwetka zamiast twarzy), możesz lekko przesunąć kadr w górę w pliku `stelle_cv.cls` w makrze `\cvavatar` (np. zmieniając `\node[inner sep=0pt, anchor=center] at (0,0)` na `at (0,-1.2)` i zwiększając `width=4.8cm`).

## Struktura projektu
- `cv.tex` — główny plik składający dokument
- `stelle_cv.cls` — dedykowana klasa CV (kolorystyka Astral Express: Obsidian Navy + Stellaron Gold, ikony wektorowe TikZ, paski Ścieżek, pełny pasek boczny na wszystkich stronach)
- `sections/sidebar.tex` — lewa kolumna (avatar, kontakt, Rezonans Ścieżek, kompetencje, języki, akta Elio, ekwipunek, spojrzenia Aeonów, hobby)
- `sections/summary.tex` — profil operacyjny
- `sections/experience.tex` — doświadczenie misyjne (Amphoreus, Penacony, Xianzhou Luofu, Jarilo-VI, Stacja Kosmiczna Herty)
- `sections/education.tex` — przeszłość (Łowcy Stellarona) i edukacja (Akademia Paperfold)
- `sections/projects.tex` — projekty poboczne i odznaczenia
- `sections/references.tex` — referencje (Himeko, Kafka, Madam Herta, Pom-Pom) + klauzula IPC
- `img/stelle_avatar.png` — avatar / placeholder gotowy do podmiany
