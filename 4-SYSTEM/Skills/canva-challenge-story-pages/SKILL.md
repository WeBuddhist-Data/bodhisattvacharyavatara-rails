---
name: canva-challenge-story-pages
description: Add daily Bodhisattva-Challenge story pages to the Canva Instagram Story design from the Dalai Lama track day files and the day<N>.png pictures, then download the finished pages as JPGs into the shareable-photos folder. Also re-centres pictures on existing pages. Use when asked to make, continue, fix or download Canva challenge story pages.
---

# canva-challenge-story-pages

Builds one Canva story page per challenge day by duplicating the previous page and replacing only the date, headline, verse and picture. Page number equals day number. A correct page looks like its neighbours in font, size and position, matches its day file character for character, and has the drawing exactly midway between the headline and the verse.

The job runs from adding the pages to downloading them. It is not finished until the JPGs are in the download folder; do not wait to be asked for the download.

---

## Inputs

| Input | Where it comes from |
|---|---|
| Page range | The human, e.g. "make 171 to 180". If missing, ask. |
| Canva design | "Tibetan Bodhisattva Daily Challenge Story - Instagram Story" (design ID `DAHNqpY68AM`). Ask the human for the edit link if it is not already open. |
| Pictures | `day<N>.png` in the Canva folder <https://www.canva.com/folder/FAHP8jTaXGo> ("Photos for Challenge sharing") |
| Text | `3-TRANSFORMATIONS/Plans/Dalai Lama/Chapter-<C> D<s>-D<e>/Day-<N>-Ch<C>-V<start>-<end>.md` |
| Previous page | Page N−1 of the design: layout model and the date to continue from |
| Download folder | `C:\Users\tiger\OneDrive\Documents\Works\ཡུན་རིང་ལས་འཆར།\WeBuddhist\Thumbnails and Sharing Pictures\02_Tibetan  Bodhisattva Daily Challenge Shareable Photos` (two spaces after "Tibetan") |

If a day file, a section in it, or a picture is missing, stop and report which. Never invent text and never generate a substitute picture.

The human must be signed in to Canva in the browser being driven. Do not sign in for them.

## Output

1. Pages `<first>`–`<last>` of the Canva design, each following its previous page.
2. One `<N>.jpg` per page in the download folder: 1080×1920, JPG quality 80, named by page number only (`171.jpg`).

No vault file is written or changed.

---

## Output file format

Each page (canvas 1080×1920):

```
Date      ཟླ་<month>ཚེས་<day>ཉིན་གྱི་བྱང་ཆུབ་སེམས་དཔའི་ཉམས་ལེན།
Headline  text under "## ཉམས་ལེན་དངོས།:" in the day file
Picture   day<N>.png, background removed
Verse     four lines under "## ཚིགས་བཅད་དངོས།:" in the day file
Reference སྤྱོད་འཇུག <chapter>།<verse>
Footer    unchanged from the duplicated page
```

| Element | Value |
|---|---|
| Picture width × height | 907.9 × 495.2 px |
| Picture X | 85.1 px |
| Picture Y | Per page, from the centring rule (about 583–680) |
| Picture crop | Centred: top and bottom trimmed equally |
| Verse box | Width 623.1, X 289. Only for lines that would wrap: width 783.1, X 129 (right edge stays put) |

---

## Rules

1. **Date continues by one day** from the previous page. At the end of a month, or if the previous page's date looks irregular, ask the human: do not calculate Tibetan skipped or doubled days.
2. **All numbers are in Tibetan numerals**, including the date and the verse reference.
3. **Text is verbatim** from the day file. Drop the `^<chapter>-<verse>` block ID; it only supplies the reference number.
4. **Font, size and position match the previous page.** Change the verse box only as in the table above.
5. **Picture is vertically centred:** the visible space between headline and drawing equals the space between drawing and verse, within 10 px. Measure from the drawing's ink, not the picture's frame. Headlines of two and three lines need different Y values.
6. **Headline line breaks are balanced:** no single short word alone on the last line.
7. **Touch only the requested pages.** Report problems on other pages and wait for approval before changing them.
8. **Keep the human's edits.** If a page differs from how it was left (for example a smaller headline font), fit the picture to it; do not revert it.
9. **Never edit the day files** while building pages.
10. **Download only the requested pages, and only after they pass the check** in step 15. Never replace a JPG already in the folder without asking the human.

---

## Procedure

### Setup

1. Read `Day-<N>` files for the whole range and note each headline, verse and reference.
2. Open the design in the browser. Set the viewport to 1280×900 and the editor zoom to 33%. Take a screenshot before any click by coordinate, and again after any panel opens or closes: toolbar buttons move between pictures.

### Build each page

Work with the Canva folder panel ("Photos for Challenge sharing") open. Wait about 1 second between key presses in a text box: without the wait, keys land out of order.

3. **Duplicate** page N−1 and confirm the new page's number is N.
4. **Date:** double-click the date, select all, type the new line. Click an empty area to deselect.
5. **Headline:** double-click it, select all, type the first line. Press Shift+Enter and type the next line, and so on. Deselect.
6. **Verse:** double-click the verse box and replace it line by line with the keyboard:
    - Line 1: Ctrl+Home, Shift+End, type.
    - Lines 2–4: ArrowRight, Shift+End, type.
    - Reference: Ctrl+End, Shift+Home, type.

    Do not triple-click a line: that also selects the line break, and the lines merge. Do not select all in the verse box: it disturbs the right-aligned reference. If a line wraps, undo and widen the box per the table.
7. **Check the text** on the page against the day file before touching the picture. The blank line between verse and reference must still be there.
8. **Picture:** click the picture carried over from page N−1, click **Replace** in the toolbar, then click `day<N>.png` in the folder panel. Replace keeps the frame's size and position and centres the crop, so nothing has to be resized, re-cropped or deleted. The thumbnails are not in number order: confirm the file name before clicking. Wait until the new picture shows; it can take 10 seconds.
9. **Background:** click **BG Remover** and wait about 15 seconds. The Pixel Eraser panel may open by itself: close it with its X without clicking on the picture. Confirm the background is gone, because Canva does not always show that panel.
10. **Confirm the frame:** width, height and X match the table, and the crop is trimmed equally at top and bottom. Leave Y for the centring steps below.

If Replace cannot be used (for example the previous page has no picture, or its frame is not the standard size), add `day<N>.png` from the folder panel, run **BG Remover**, and set width, height, X and Y (start with 649.9) in **Position → Arrange**, pressing Return after each value. Then double-click the picture and drag it inside the crop frame until top and bottom are trimmed equally, and delete any old picture in **Position → Layers**.

### Centre the pictures

11. Close all side panels and run [`scripts/canva-measure.js`](scripts/canva-measure.js) in the browser's JavaScript tool. Then run `await __run(<from>, <to>)` over the pages, at most about 55 pages per call.
12. Run `__targets([<requested pages>])`. It lists `page>newY` for each page more than 10 px off.
13. Select the first listed picture and open **Position**. For each listed page: `await __go(N)`, click the picture, `await __check(N)`, triple-click the Y field, type the new value, press Return (a newline inside the typed text does not apply it). `__check` throws when the wrong object is selected, which stops a batch before it does damage. Batches of about 10 pages work well. With the standard frame, expect Y near 596 under a two-line headline and near 647 under a three-line one.
14. Re-run the script, `__run` and `__report()`. Fix anything listed under `off`. Check pages listed under `missing` or `unreadable` by eye.

The script only reads the page. All edits are made with real clicks and typing, never by scripting the design.

### Check

15. Compare each page's date, headline, verse, reference and picture number against its day file. Confirm Canva shows "All changes saved" before going on: the export uses the saved version.

### Download

16. Export the requested pages with the Canva connector's `export-design`: design `DAHNqpY68AM`, type `jpg`, quality 80, width 1080, height 1920, `pages` set to the requested page numbers only. It returns one link per page; the links expire after a few hours.
17. Save the returned links to a text file in the scratchpad, then run [`scripts/save_pages.py`](scripts/save_pages.py):

    ```
    python save_pages.py <first> <last> <urls.txt>
    ```

    It checks that every page is a 1080×1920 JPG, then saves them all as `<N>.jpg` in the download folder. If any page fails, or a file with that name already exists, it saves nothing and says why. Use `--overwrite` only after the human agrees, for example when a page was corrected after an earlier download.
18. Open the saved JPGs (a contact sheet is enough) and check that each file shows its own day and that moved pictures are in their final position.

If the Canva connector is not available, tell the human and ask them to connect it, or download through **Share → Download** in the editor with the same settings.

### Finish

19. Reset the viewport and report: pages made, files downloaded and where, any layout exception (widened verse box, rebalanced headline), and anything left unfinished. Canva can write to or clear the computer's clipboard during automated clicks; tell the human to check it before pasting.

### Known traps

- **Replace** and **BG Remover** shift sideways in the toolbar from one picture to the next, and a misplaced click can open the Pixel Eraser. Check each button's position before every click.
- Dragging a thumbnail onto the picture may do nothing. Use **Replace**.
- A click meant for **Position** can hit **Animate** and add an animation. Remove it if the panel that opens is not Position.
- Canva may keep the previous picture's Y shown in the panel after deselection; trust `__check`, not the field.
- If the measuring script finds no pages, the zoom or viewport differs from step 2.
- Page previews from the connector can lag behind the last edit. Read them again before concluding that a change was not saved.

---

## Completion check

- [ ] Every requested page exists and its page number equals its day number
- [ ] Date, headline, verse and reference match the day file, with Tibetan numerals
- [ ] Each page has only its own `day<N>.png`, background removed, crop centred
- [ ] Picture is within 10 px of centre between headline and verse
- [ ] No verse line wraps and no headline leaves a lone word
- [ ] No page outside the requested range was changed
- [ ] Every requested page is saved as `<N>.jpg` (1080×1920) in the download folder, and no existing file was replaced without approval
- [ ] Browser viewport reset and the clipboard warning given
