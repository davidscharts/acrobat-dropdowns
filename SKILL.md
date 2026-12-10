---
name: acrobat-dropdowns
description: >-
  Builds dropdown menus inside a PDF that switch a table or figure between specifications in place, on one page:
  Adobe Acrobat combo boxes whose JavaScript turns PDF layers (ocgx2) on and off, written with the bundled LaTeX
  package acroswitch.sty, which compiles locally and on Overleaf with no R or Python step. Use it whenever a Beamer
  or LaTeX table or figure exists under several specifications (standard errors, unit of observation, sample,
  exposure, weights, outcome, period) and the user asks for "dropdowns", "drop-down menus", "a menu to pick the
  specification", "switch frames", "Acrobat layers", "OCG", "one slide with options instead of repeated slides",
  or wants such a deck or paper appendix on Overleaf; also when a PDF's dropdowns do not switch, show every table
  at once, or fail to compile. Do NOT use for HTML dashboards or web explorers, for fillable forms that collect
  answers, or for hyperlink buttons that must work in every viewer.
---

# Acrobat dropdowns that switch PDF layers

One frame shows a table (or figure) under every specification the project keeps open. Each combination of menu
choices is one PDF layer, all layers stacked at the same spot, only the first combination visible when the file
opens. Each menu is a real Acrobat dropdown; a pick runs a short JavaScript that reads every menu of the frame and
turns on the one matching layer. The PDF keeps one page per frame, so a 31-slide deck stays 31 pages.

`assets/acroswitch.sty` reproduces an earlier R builder of these frames (`write_ocg_switch()`): identical scripts,
layer names and field names, checked against its output on a 60-state frame on 2026-12-08 (same words on the page
within 0.004 pt, switched states pixel-identical).

## Where the menus work

| Viewer | What the reader sees |
|---|---|
| Adobe Acrobat, Acrobat Reader (desktop) | the menus switch the table in place |
| Overleaf's preview, Chrome, Edge, Firefox, Preview, SumatraPDF | the first option of every menu; the menus do not switch |
| Print | the state on screen when printed (`printocg=ifvisible`) |

Tell the reader to download the PDF and open it in Acrobat Reader. JavaScript must be on in Acrobat (Edit >
Preferences > JavaScript > Enable Acrobat JavaScript), and a file opened from an e-mail or a download may start in
Protected View, which blocks the menus until the reader clicks "Enable All Features".

## Files

| File | Use |
|---|---|
| `assets/acroswitch.sty` | the package; copy it next to the main `.tex` (or into the project's TeX folder) |
| `assets/overleaf_demo/` | `main.tex` with two frames (menus over table files; menus at the left of a figure drawn from the keys) and six toy tables; zip it with the `.sty` for Overleaf's Upload Project |
| `scripts/check_switch_pdf.py` | checks a compiled PDF without Acrobat and renders any state |
| `references/acroswitch_reference.md` | every command and option, the naming rules, how the script works, limits |
| `references/lessons.md` | numbered lessons with the incident behind each; add to it when a mistake bites |
| `local/` (if present) | project-specific builders and notes kept out of the public repository; read its files when the project matches |

## Workflow

### 1. Choose the menus from the context

Decide these without asking, and list the result in the reply (menus, options in order, the number of states).

- One frame per table, never consecutive slides that differ only in a specification: the reader flips the menu
  instead (lesson 1)
- The table's columns hold what the slide compares side by side (designs, size cuts); the menus hold the recurring
  choices a reader asks to flip ("and with clustered errors?"). Find them in the project's log, earlier decks and
  results files: any column that varies across estimates of the same outcome is a candidate
- A different test is not an option of a menu: a placebo gets its own frame
- Each menu lists every alternative the project ran for that choice, the main one first and with no "(main)" tag
  (lesson 7); the note under the table or the closing slide says which specification is the main one
- Names say what is chosen: "Unit of observation", "Standard errors", "Treatment definition", never "Unit",
  "SE", "Def". Option labels are plain ASCII text, since Acrobat draws them in its own font: "Sao Paulo", not
  "S\~ao Paulo"; no commas, quotes or equals signs (the package stops with a message)
- Every menu is a dropdown, two options included (a row of buttons takes the table's room)
- Keep a frame under about 128 states (the package warns past it): each state adds a layer to compile and to open.
  Beyond that, move a choice into the columns, or split the frame

### 2. Write one file per state

Name each file `<prefix>__<key of menu 1>__<key of menu 2>...tex`, keys in menu order, letters and digits only
(`tables/tmain__girls__robust.tex`). Any language can write them: loop over every combination of the menu keys
and write the table each one asks for.

- A file holds the `tabular` (or the figure) and its N row, with nothing after `\end{tabular}`: no `\par`, no
  `\vspace`. The package drops the space the file's last line end adds
- To keep every state the same size on the slide, wrap the table in `\asfit{<max width>}{<max height>}{...}`,
  which scales down, never up (`\specfit` is the same command)
- Every number comes from the script that estimated it, like any other table: never type a state by hand

### 3. Write the frame

```latex
\usepackage{acroswitch}          % preamble; loads ocgx2. Beamer loads hyperref; elsewhere load hyperref first

\begin{frame}[t]{The program raised test scores under every specification}
\centering\small
\begin{acroswitch}[break before={3}]{tmain}      % label: letters only, unique in the document
  \asmenu{Sample}{full = Full sample, girls = Girls only, boys = Boys only}
  \asmenu{Treatment definition}{offer = Offered a place, enrol = Enrolled}
  \asmenu{Unit of observation}{student = Student-year, school = School-year}
  \asmenu{Standard errors}{school = Clustered by school, robust = Robust}
  \asfiles{tables/tmain}                          % tables/tmain__<k1>__<k2>__<k3>__<k4>.tex
\end{acroswitch}
\vfill
{\footnotesize SE in parentheses, as picked in the menu. ...\par}
\end{frame}
```

- `menus=left` stacks the menus in a column at the table's left (`left width=0.25\linewidth` by default), for a
  table that needs the height; top right is the default
- `\asheader{...}` adds a line above the menus that follows the state; `\asbody{...}` replaces `\asfiles` when the
  content is drawn in TeX; inside both, `\askey{n}` and `\aslabel{n}` give menu n's shown key and label
- The frame carries no overlays (`\pause`, `\only`, `<2->`): beamer would repeat the fields on every slide and
  Acrobat would tie their values together (the package stops with a message)
- Options for the whole document go in `\acroswitchsetup{...}` (sizes, colours: `references/acroswitch_reference.md`)

### 4. Compile

- Local: `latexmk -pdf deck.tex` (or pdfLaTeX three times). Keep the full path of every state file under 260
  characters on Windows, or `\input` reports a file that exists as not found (lesson 9)
- Overleaf: see the next section
- pdfLaTeX is the tested engine

### 5. Check before handing the PDF back

```
python -X utf8 scripts/check_switch_pdf.py deck.pdf --log deck.log --render checks/ --state tmain=2-1-1-1
```

It must end in PASSED. It checks every switch: the menus (one field per menu on one page, choices equal to the
script's list, the first choice shown, each script reading every other menu), the layers (one per combination,
none missing, none extra), the defaults at opening (only the baseline on), that every layer is drawn on the page,
and the log (Overfull boxes, rerun requests). `--render` writes each switch page as it opens, and each `--state`
with only that layer on. It needs PyMuPDF (`pip install pymupdf`). Then:

- look at the opening render and at one other state, the one with the longest option labels
- say in the reply that the click test in Acrobat is the reader's: no script can click a menu. Name the frames
  and one pick to try on each

## Overleaf

1. Put `acroswitch.sty` in the project's root, beside the main `.tex`; keep every state file inside the project
   and every path relative to the root (`tables/tmain`), since Overleaf cannot read `../` outside the project
2. To start from the demo: zip `assets/overleaf_demo/` together with `assets/acroswitch.sty` at the zip's top
   level, then New Project > Upload Project
3. Menu > Compiler: pdfLaTeX. Overleaf runs latexmk, which repeats the passes; if the first build shows every state
   drawn on top of each other, click Recompile once more (lesson 3)
4. Overleaf's preview runs no Acrobat JavaScript, so it shows the first option only: Download PDF and open it in
   Acrobat Reader to use the menus
5. A deck with hundreds of layers takes longer to compile; if Overleaf stops on its compile time limit, split the
   deck or move the largest frames' choices into columns

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| every state drawn at once | the build stopped a pass early: compile once more (lesson 3); if it persists, run the checker, which names the layers on at opening |
| a pick blanks the table | a combination has no layer: the checker lists it; a missing state file stops the build with its name |
| menus do nothing | not Acrobat, JavaScript off, or Protected View (see "Where the menus work") |
| `State file '...' not found` but the file exists | the full path passes 260 characters on Windows: build from a shorter folder |
| `Switch label 'x' is used on page n and again on page m` | two switches share a label, or the frame has overlays |
| `Option label ... plain text` | an accent, comma, quote or `=` in a menu option: write it in plain ASCII |
| the table sits at the left instead of the centre | the state file starts with a bare box in vertical mode: start it with the `tabular`, or wrap it in `\asfit` |
| `\aslabel` prints `<` or `>` as `¡` or `¿` | the OT1 font encoding: add `\usepackage[T1]{fontenc}` (babel shorthands are harmless: labels are stored as plain strings, tested 2026-12-08 with active `<`, `>`, `.`) |
