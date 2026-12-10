# acrobat-dropdowns

Dropdown menus inside a PDF that switch a table or figure between specifications, in place, on one page. Each
combination of menu choices is one PDF layer; each menu is an Adobe Acrobat dropdown whose JavaScript turns on the
layer that matches every menu's choice. A deck keeps one page per frame however many specifications it carries.

![A Beamer frame with two dropdowns above a regression table](docs/demo_table.png)

The repository is a [Claude](https://claude.com) skill (`SKILL.md` tells Claude how to choose the menus, build
the frame, compile and check it) and, on its own, a LaTeX package anyone can use: `assets/acroswitch.sty`.
Download [docs/acroswitch_demo.pdf](docs/acroswitch_demo.pdf) and open it in Acrobat Reader to try the menus.

## Where the menus work

| Viewer | What the reader sees |
|---|---|
| Adobe Acrobat, Acrobat Reader (desktop) | the menus switch the content in place |
| Overleaf's preview, browser viewers, Preview, SumatraPDF | the first option of every menu; no switching |

In Acrobat, JavaScript must be on (Edit > Preferences > JavaScript), and a file from an e-mail or a download may
open in Protected View until the reader clicks "Enable All Features".

## The LaTeX package

```latex
\usepackage{acroswitch}   % after hyperref; beamer loads hyperref itself

\begin{acroswitch}{tmain}                       % label: letters only, unique in the document
  \asmenu{Sample}{full = Full sample, girls = Girls only, boys = Boys only}
  \asmenu{Standard errors}{school = Clustered by school, robust = Robust}
  \asfiles{tables/tmain}                        % one file per state: tables/tmain__<key1>__<key2>.tex
\end{acroswitch}
```

- One file per combination of keys, written by whatever script estimates the tables (R, Stata, Python)
- `\asbody{...}` draws each state in TeX instead, with `\askey{n}` and `\aslabel{n}` for menu n's shown option
- `\begin{acroswitch}[menus=left]{...}` puts the menus in a column at the left; `\asheader{...}` adds a line that
  follows the state; `\asfit{w}{h}{...}` scales a table down to fit
- Options, naming rules and limits: [references/acroswitch_reference.md](references/acroswitch_reference.md)

![Dropdowns in a column at the left of a bar chart drawn from the menu keys](docs/demo_figure.png)

Needs pdfLaTeX (tested), `hyperref` and `ocgx2` (in TeX Live and on Overleaf). Compile with `latexmk -pdf` or
pdfLaTeX three times.

### On Overleaf

Zip `assets/overleaf_demo/` with `assets/acroswitch.sty` at the top level, then New Project > Upload Project and
compile with pdfLaTeX. Keep every file inside the project with paths relative to its root. Overleaf's preview shows
only the first option: download the PDF to use the menus.

## Checking a PDF without Acrobat

```
pip install pymupdf
python -X utf8 scripts/check_switch_pdf.py deck.pdf --log deck.log --render checks/ --state tmain=2-1
```

It checks that every switch has one menu field per menu, one layer per combination and only the first combination
on when the file opens, reads the log for Overfull boxes and rerun requests, and renders any state. It cannot click
a menu: open the PDF in Acrobat for that.

## Using it as a Claude skill

- Claude Code: clone into your skills folder, `git clone https://github.com/davidscharts/acrobat-dropdowns
  ~/.claude/skills/acrobat-dropdowns`
- Claude apps: zip the folder and upload it where you manage your skills

Then ask for "a slide with dropdowns for the standard errors and the sample", or for a deck's repeated
specification slides to become one frame with menus.

## License

MIT, see [LICENSE](LICENSE).
