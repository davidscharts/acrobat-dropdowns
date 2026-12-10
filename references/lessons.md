# Lessons

Each lesson: a one-line Rule, then the incident. Take the next free number, never renumber; a lesson found wrong
gets a dated correction under its heading. Lessons 1 to 7 come from building these frames for research decks with
an R builder, before the package existed; 8 to 10 from building and testing the package.

## 1. One frame with menus, not a run of slides that differ in a specification
**Rule:** when a table is shown under several specifications, build one switch frame with a menu for each choice
the project keeps open, and drop the per-specification slides.
Incident (2026-11-18): one deck showed the same table on two slides, one per unit of observation, and another
carried nine slides of one set of outcomes under nine specifications; the reader asked for one slide whose menus
flip the specification, since that is the point of the menus.

## 2. One PDF page per frame: layers with Acrobat dropdowns
**Rule:** build switches as PDF layers with real Acrobat dropdowns; the page count equals the frame count.
Incident (2026-11-18): an earlier version made each state its own page, linked by buttons, and a 31-slide deck
reached 624 pages. Rebuilt as layers: 31 pages, 134 layers, 1.6 MB.

## 3. Compile until the layers settle, then look at the opening state
**Rule:** compile with latexmk or three pdfLaTeX passes, then check the opening render shows one table per switch;
on Overleaf, Recompile once more if every state shows at once.
Incident (2026-11-20): a summary deck rendered all 138 layers on top of each other after two passes on a fresh
`.aux`; a third pass fixed it with the same source. (2026-12-08: the demo and a 60-state test were right after
latexmk's two passes; the check stays.)

## 4. Menus stay small, so the table gets the height
**Rule:** 4pt text in 0.22 cm fields, 0.068 cm per character, names at 4.5pt (the package defaults).
Incident (2026-11-20): two lines of larger dropdowns pushed a ten-row table down to half the slide; shrinking the
menus fixed every table at once, where moving the menus aside only helped tables with free width.

## 5. A state file ends at its table
**Rule:** no `\par` or `\vspace` after `\end{tabular}`; the package removes the space of the file's last line end.
Incident (2026-11-18): that space made a full-width table 2.5pt too wide and every state Overfull.

## 6. Stacks sit in a full-width box
**Rule:** the layers are zero-width boxes inside one `\linewidth` box, each centring its content.
Incident (2026-11-18): zero-width layers on a centred line started at mid-page. The package does this; a
hand-built stack must too.

## 7. No "(main)" in an option label
**Rule:** the main option comes first in its menu and the note says which specification is the main one; the
label itself carries no tag.
Incident (2026-12-06): a talk deck tagged the main option of every menu "(main)"; the tags crowded the menus and
were removed from every table.

## 8. Render a switched state from a saved and reopened copy
**Rule:** with PyMuPDF, set the layers, save to bytes, reopen, then render or extract text; `check_switch_pdf.py
--state` does this.
Incident (2026-12-08): while testing the package, renders of two different states looked identical to the
opening state; `set_layer()` had changed the configuration but MuPDF draws only the configuration it loaded. After
a save and reopen, the girls-only, robust-SE state of the demo showed its own numbers.

## 9. Keep paths short on Windows
**Rule:** keep the full path of every state file under 260 characters; build long-named tables from a short folder.
Incident (2026-12-08): a 60-state test compiled from a folder 190 characters deep; `\input` reported a switch file
under `../output/` as not found although it was there. The same files compiled from a short folder.

## 10. A scaled box starts its paragraph
**Rule:** a macro that sets a box down (scaling, fitting) calls `\leavevmode` first, or `\centering` has no effect.
Incident (2026-12-08): the first `\asfit` put each table of a 60-state test flush left, 28pt left of the R build's
position, because the box went down in vertical mode; graphicx's `\scalebox`, used by the R builder's `\specfit`,
starts the paragraph first. Fixed in the package (`\mode_leave_vertical:`); the two builds then matched within
0.004pt.
