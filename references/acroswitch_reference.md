# acroswitch.sty reference

## Contents
- Commands
- Options
- Names the package writes
- How a pick switches the layer
- Limits
- Mixing with switch files from the R builder

## Commands

| Command | Where | Does |
|---|---|---|
| `\usepackage{acroswitch}` | preamble, after hyperref (beamer loads hyperref itself) | loads ocgx2 and xcolor, defines the rest |
| `\acroswitchsetup{<options>}` | preamble or anywhere | sets options for every later switch |
| `\begin{acroswitch}[<options>]{<label>} ... \end{acroswitch}` | a frame or the text | one switch; `<label>` is letters only and unique in the document |
| `\asmenu{<name>}{<key> = <label>, ...}` | inside the environment, once per menu, in order | one dropdown; the first option is the baseline |
| `\asfiles{<prefix>}` | inside | each state's content is the file `<prefix>__<key1>__<key2>...tex` |
| `\asbody{<content>}` | inside | each state's content is drawn in TeX (replaces `\asfiles`) |
| `\asheader{<content>}` | inside, optional | a line above the menus that follows the state |
| `\askey{n}`, `\aslabel{n}` | inside `\asbody` and `\asheader` | menu n's key and label in the state being drawn; expandable, so `\askey` works in file names and `\csname` |
| `\asfit{<max width>}{<max height>}{<content>}` | state files, anywhere | scales content down to fit, never up; `\specfit` is the same command |

Menu names (`<name>`) may hold TeX (`Munic\'ipio-years` is fine there); option labels may not, since Acrobat draws
them as plain text in its own font. Allowed in option labels: ASCII letters, digits, spaces and
`. : ; - + ( ) / ! ? * < > [ ] | @`. Keys: letters and digits. Labels are stored as plain strings, so babel
shorthands and other active characters do not reach the menus; `\aslabel` typesets that string, and under the
default OT1 font encoding `<` and `>` print as `¡` and `¿`, so load `\usepackage[T1]{fontenc}`.

## Options

| Option | Default | Meaning |
|---|---|---|
| `menus` | `top` | `top`: menus right-aligned above the content; `left`: a column of menus at the content's left |
| `left width` | `0.25\linewidth` | width of the menu column with `menus=left` |
| `break before` | empty | with `menus=top`, a comma list of menu numbers that start a new line of menus (`{3}`) |
| `font size` | `4pt` | text size inside the dropdowns |
| `field height` | `0.22cm` | height of a dropdown |
| `char width` | `0.068cm` | dropdown width per character of its longest option |
| `padding` | `0.35cm` | added to that width (room for Acrobat's arrow) |
| `border` | `0 0.2 0.63` | dropdown border colour, RGB from 0 to 1 |
| `background` | `1 1 1` | dropdown fill, RGB |
| `label font` | `\fontsize{4.5}{5.5}\selectfont` | font of the menu names and of the whole menu block |
| `label colour` (or `label color`) | `acroswitchgray` (RGB 100,100,100) | colour of the menu names; any xcolor name |
| `max states` | `128` | the state count past which the package warns |

The sizes keep the menus small so the table keeps the height (lesson 4).

## Names the package writes

For a switch labelled `tmain` with menus of 3, 2, 2 and 2 options (the example in SKILL.md):
- fields: `tmainA`, `tmainB`, `tmainC`, `tmainD` (one letter per menu, in order)
- layers: `tmain-<i1>-<i2>-<i3>-<i4>`, each `i` the option's position in its menu (1-based): `tmain-1-1-1-1` is the
  baseline, `tmain-3-2-2-2` every menu's last option; 24 layers in all
- layer ids inside TeX: `tmainL1x1x1x1`
- state order: the first menu varies fastest (as R's `expand.grid`), so state 1 is the baseline
- the header line and the content of one state share one layer

These names are the ones `write_ocg_switch()` writes in R, so `scripts/check_switch_pdf.py` reads both.

## How a pick switches the layer

Each dropdown is a non-editable combo box (`combo, edit=false, sort=false, commitonselchange`) with a validate
script. For menu B of `tmain` the script is (one line in the PDF, broken here for reading):

```js
var L=[['Full sample','Girls only','Boys only'],['Offered a place','Enrolled'],['Student-year','School-year'],['Clustered by school','Robust']];
function ix(d,x){for(var k=0;k<L[d].length;k++){if(L[d][k]==x){return k+1;}} return 0;}
var v=[ix(0,this.getField('tmainA').value),ix(1,event.value),ix(2,this.getField('tmainC').value),ix(3,this.getField('tmainD').value)];
var w='tmain-'+v.join('-');
var o=this.getOCGs(this.pageNum);
if(o!=null){for(var j=0;j<o.length;j++){var n=o[j].name; if(n.indexOf('tmain-')==0){o[j].state=(n==w);}}}
```

It maps the picked label and every other menu's current label to positions, builds the layer name, and on the
current page turns that layer on and every other `tmain-` layer off. Layers of other switches on the page keep their
state, since their names start with another label.

## Limits

- 26 menus per switch (one letter each); about 128 states before compile time and file size grow heavy
- One label per switch per document, and no overlays on its frame: fields with one name share one value in Acrobat
- Option labels in plain ASCII, no commas, quotes or `=`: they are written into the combo box and the script
- pdfLaTeX is the engine tested; LuaLaTeX and XeLaTeX are not
- The menus run only in Adobe Acrobat and Acrobat Reader (SKILL.md, "Where the menus work")
- A switch must sit on one page: in a long article, keep it inside a `minipage` or a float so it does not break

## Mixing with switch files from the R builder

A deck may `\input` switch files written by the R function `write_ocg_switch()` beside `acroswitch` frames. Those
files define `\specfont`, `\specdim` and `\specfit` with `\providecommand`, so with the package loaded they use its
`\specfit` (the same scaling). They need `\usepackage{ocgx2}` (the package loads it) and a colour named `mygray`
(`\definecolor{mygray}{RGB}{100,100,100}`).
