#!/usr/bin/env python3
"""Batch helper for the BCA-Daily-Practice-Plan-HHDL skill.

It does every mechanical step of the skill; the Tibetan prose itself still
comes from `mcp__gemini-mcp__gemini_generate`, which the agent calls between
`prep` and `assemble`.

  python plan_helper.py prep 171-201      Per day: schedule lookup, file location
                                          + consistency check, verse extraction,
                                          citation phrase, title, condensed
                                          commentary grounding. Writes
                                          <work>/day-N.json and day-N.prompt.txt.
  (agent)                                 Replace {DISTINCT} in the prompt with one
                                          line on what is distinctive in the day's
                                          verses, send it to gemini_generate, save
                                          the raw reply as <work>/day-N.out.txt.
  python plan_helper.py assemble 171      Parse the labelled blocks, apply the
                                          mechanical fixes (particles, double shad,
                                          ༎, repeated citation),
                                          assemble the six sections, run checks,
                                          overwrite the day file only if they pass
                                          (--force writes anyway; --dry-run writes
                                          <work>/day-N.md and leaves the vault alone).
  python plan_helper.py check 171-201     Independent Phase-4 checks on the day
                                          files as they are on disk.

Day arguments accept 171, 171-201, or 171,175,180-182.
Work folder: $HHDL_WORK, else <system temp>/bca-hhdl-work (kept out of the vault).
Run with PYTHONIOENCODING=utf-8 on Windows consoles.
"""
import json
import os
import re
import sys
import tempfile
from pathlib import Path

SKILL_SCRIPTS = Path(__file__).resolve().parent
VAULT = SKILL_SCRIPTS.parents[3]
PLANS = VAULT / "3-TRANSFORMATIONS/Plans/Dalai Lama"
SCHED = PLANS / "Tibetan-schedule-corrected.md"
ROOT = VAULT / "1-SOURCES/Translations/bo-བློ་ལྡན་ཤེས་རབ།.md"
VERSES = VAULT / "2-RAILS/Verses"
WORK = Path(os.environ.get("HHDL_WORK") or Path(tempfile.gettempdir()) / "bca-hhdl-work")

sys.path.insert(0, str(SKILL_SCRIPTS))
from count_syllables import count_syllables  # noqa: E402

FOLDERS = [(1, 14, "Chapter-1 D1-D14"), (15, 40, "Chapter-2 D15-D40"), (41, 54, "Chapter-3 D41-D54"),
           (55, 73, "Chapter-4 D55-D73"), (74, 116, "Chapter-5 D74-D116"), (117, 170, "Chapter-6 D117-D170"),
           (171, 201, "Chapter-7 D171-D201"), (202, 274, "Chapter-8 D202-D274"),
           (275, 341, "Chapter-9 D275-D341"), (342, 365, "Chapter-10 D342-D365")]

CARD = {1: "གཅིག", 2: "གཉིས", 3: "གསུམ", 4: "བཞི", 5: "ལྔ", 6: "དྲུག", 7: "བདུན", 8: "བརྒྱད", 9: "དགུ", 10: "བཅུ"}
ORD_BASE = {1: "དང་པོ", 2: "གཉིས་པ", 3: "གསུམ་པ", 4: "བཞི་པ", 5: "ལྔ་པ", 6: "དྲུག་པ", 7: "བདུན་པ",
            8: "བརྒྱད་པ", 9: "དགུ་པ", 10: "བཅུ་པ"}
DECADE_ROUND = {2: "ཉི་ཤུ་པ", 3: "སུམ་ཅུ་པ", 4: "བཞི་བཅུ་པ", 5: "ལྔ་བཅུ་པ", 6: "དྲུག་ཅུ་པ",
                7: "བདུན་ཅུ་པ", 8: "བརྒྱད་ཅུ་པ", 9: "དགུ་བཅུ་པ"}
DECADE_PREFIX = {2: "ཉེར", 3: "སོ", 4: "ཞེ", 5: "ང", 6: "རེ", 7: "དོན", 8: "གྱ", 9: "གོ"}
TIBDIG = "༠༡༢༣༤༥༦༧༨༩"

SEC1 = """# 🪷 སྐྱབས་འགྲོ་སེམས་བསྐྱེད།

## ཚད་མེད་བཞི།
སེམས་ཅན་ཐམས་ཅད་བདེ་བ་དང་བདེ་བའི་རྒྱུ་དང་ལྡན་པར་གྱུར་ཅིག
སེམས་ཅན་ཐམས་ཅད་སྡུག་བསྔལ་དང་སྡུག་བསྔལ་གྱི་རྒྱུ་དང་བྲལ་བར་གྱུར་ཅིག
སེམས་ཅན་ཐམས་ཅད་སྡུག་བསྔལ་མེད་པའི་བདེ་བ་དང་མི་འབྲལ་བར་གྱུར་ཅིག
སེམས་ཅན་ཐམས་ཅད་ཉེ་རིང་ཆགས་སྡང་གཉིས་དང་བྲལ་བའི་བཏང་སྙོམ་ལ་གནས་པར་གྱུར་ཅིག

## སྐྱབས་འགྲོ།
བྱང་ཆུབ་སྙིང་པོར་མཆིས་ཀྱི་བར། །
སངས་རྒྱས་རྣམས་ལ་སྐྱབས་སུ་མཆི། །
ཆོས་དང་བྱང་ཆུབ་སེམས་དཔའ་ཡི། །
ཚོགས་ལའང་དེ་བཞིན་སྐྱབས་སུ་མཆི། །

## སེམས་བསྐྱེད།
ཇི་ལྟར་སྔོན་གྱི་བདེ་གཤེགས་ཀྱིས། །
བྱང་ཆུབ་ཐུགས་ནི་བསྐྱེད་པ་དང་། །
བྱང་ཆུབ་སེམས་དཔའི་བསླབ་པ་ལ། །
དེ་དག་རིམ་བཞིན་གནས་པ་ལྟར། །

དེ་བཞིན་འགྲོ་ལ་ཕན་དོན་དུ། །
བྱང་ཆུབ་སེམས་ནི་བསྐྱེད་བགྱི་ཞིང་། །
དེ་བཞིན་དུ་ནི་བསླབ་པ་ལའང་། །
རིམ་པ་བཞིན་དུ་བསླབ་པར་བགྱི། །"""

SEC5 = """# 💧 བསྔོ་བ་དང་སྨོན་ལམ།

## བསྔོ་བ།
བདག་གིས་བྱང་ཆུབ་སྤྱོད་པ་ལ། །
འཇུག་པ་རྣམ་པར་བརྩམས་པ་ཡི། །
དགེ་བ་གང་དེས་འགྲོ་བ་ཀུན། །
བྱང་ཆུབ་སྤྱོད་ལ་འཇུག་པར་ཤོག །

## སྨོན་ལམ།
བྱང་ཆུབ་སེམས་མཆོག་རིན་པོ་ཆེ། །
མ་སྐྱེས་པ་རྣམས་སྐྱེ་གྱུར་ཅིག །
སྐྱེས་པ་ཉམས་པ་མེད་པ་དང་། །
གོང་ནས་གོང་དུ་འཕེལ་བར་ཤོག །"""

SEC4_VARIANTS = ["འགྲེལ་བཤད", "གནད་དོན", "གཏམ་རྒྱུད", "དཔེ", "ལུང", "རིན་ཐང་ཅན"]
SEC4_PHRASE = "ཚིགས་བཅད་འདི་དག་དང་འབྲེལ་བའི་འགྲེལ་བཤད་ཁག་ལས་ང་ཚོར་གོ་བདེ་ཞིང་བློ་སྐྱེད་ལྡན་པའི་{v}་འདི་འདྲ་ཞིག་གསུངས་ཡོད།"
TAGS = ["སྡིག་པ་མི་བྱ་བ།", "དགེ་བ་བྱ་བ།", "རང་སེམས་འདུལ་བ།", "སྦྱིན་པའི་ཉམས་ལེན།", "ཚུལ་ཁྲིམས་ཀྱི་ཉམས་ལེན།",
        "བཟོད་པའི་ཉམས་ལེན།", "བརྩོན་འགྲུས་ཀྱི་ཉམས་ལེན།", "བསམ་གཏན་གྱི་ཉམས་ལེན།", "ཤེས་རབ་ཀྱི་ཉམས་ལེན།"]


def ordinal(n: int) -> str:
    if n >= 100:
        r = n - 100
        return "བརྒྱ་པ" if r == 0 else "བརྒྱ་དང་" + ordinal(r)
    if n <= 10:
        return ORD_BASE[n]
    if n < 20:
        o = n - 10
        root = {5: "བཅོ་ལྔ", 8: "བཅོ་བརྒྱད"}.get(o, "བཅུ་" + CARD[o])
        return root + "་པ"
    d, o = divmod(n, 10)
    if o == 0:
        return DECADE_ROUND[d]
    return DECADE_PREFIX[d] + "་" + CARD[o] + "་པ"


def cardinal(n: int) -> str:
    if n <= 10:
        return CARD[n]
    return "བཅུ་" + CARD[n - 10]


def genitive_after(word: str) -> str:
    last = word.rstrip("་")[-1]
    if last in "གདབས":
        return "ཀྱི"
    if last in "ངནམརལ":
        return "གྱི"
    return "འི"


def tibnum(n: int) -> str:
    return "".join(TIBDIG[int(c)] for c in str(n))


def schedule_row(day: int):
    for line in SCHED.read_text(encoding="utf-8").splitlines():
        cells = [c.strip().strip("=").strip() for c in line.split("|")]
        if len(cells) > 3 and cells[1] == str(day):
            v = cells[3].replace("–", "-")
            m = re.fullmatch(r"(\d+)\.(\d+)(?:-(\d+)\.(\d+))?", v)
            if not m:
                raise SystemExit(f"Unparseable verse cell for day {day}: {cells[3]!r}")
            ch, s = int(m[1]), int(m[2])
            e = int(m[4]) if m[4] else s
            if m[3] and int(m[3]) != ch:
                raise SystemExit(f"Cross-chapter range for day {day}")
            return ch, s, e
    raise SystemExit(f"No schedule row for day {day}")


def locate_file(day, ch, s, e):
    folder = next(f for a, b, f in FOLDERS if a <= day <= b)
    hits = list((PLANS / folder).glob(f"Day-{day}-Ch*-V*.md"))
    if len(hits) != 1:
        raise SystemExit(f"Expected exactly one file for day {day} in {folder}, found {hits}")
    m = re.fullmatch(rf"Day-{day}-Ch(\d+)-V(\d+)(?:-(\d+))?\.md", hits[0].name)
    fc, fs = int(m[1]), int(m[2])
    fe = int(m[3]) if m[3] else fs
    if (fc, fs, fe) != (ch, s, e):
        raise SystemExit(f"CONSISTENCY FAIL day {day}: file {hits[0].name} vs schedule {ch}.{s}-{e}")
    return hits[0]


_root_cache = None


def verse_text(ch, v):
    global _root_cache
    if _root_cache is None:
        _root_cache = ROOT.read_text(encoding="utf-8").splitlines()
    lines = _root_cache
    anchor = f"^{ch}-{v}"
    idx = [i for i, l in enumerate(lines) if l.rstrip().endswith(" " + anchor)]
    if len(idx) != 1:
        raise SystemExit(f"Anchor {anchor} found {len(idx)} times in root text")
    i = idx[0]
    j = i
    while j > 0 and lines[j - 1].strip():
        j -= 1
    block = lines[j:i + 1]
    if any(l.startswith("![[") or l.startswith("#") for l in block):
        raise SystemExit(f"Unexpected block content for {anchor}: {block}")
    return "\n".join(l.rstrip() for l in block)


def clean_md(t: str) -> str:
    """Strip citations and markup from a summary section so only prose reaches the model.

    Summaries cite as ([[path#^id]]), ([[a]], [[b]]), `([[path#^id]])` and
    ([text](url)); remove the links first, then any parentheses/backticks they leave empty.
    """
    t = re.sub(r"!?\[\[[^\]]*\]\]", "", t)
    t = re.sub(r"\[[^\]]*\]\([^)]*\)", "", t)
    t = re.sub(r"\(\s*[,;\s]*\)", "", t)
    t = re.sub(r"`\s*`", "", t)
    t = t.replace("`", "").replace("⚑", "")
    t = t.replace("**", "").replace("༷", "")
    t = re.sub(r"[ \t]+", " ", t)
    t = "\n".join(l.rstrip() for l in t.splitlines())
    t = re.sub(r"\n{2,}", "\n", t)
    return t.strip()


def grounding(ch, v):
    p = VERSES / f"{ch}-{v}-summary.md"
    if not p.exists():
        return None
    txt = p.read_text(encoding="utf-8")
    secs = {}
    for part in re.split(r"\n## ", txt)[1:]:
        head, _, body = part.partition("\n")
        secs[head.strip()] = body.replace("\n---", "").strip()
    keep = [("མཆན་འགྲེལ།", "Annotation commentary (མཆན་འགྲེལ)"),
            ("སྒྲུང་འགྲེལ།", "Stories (སྒྲུང)"),
            ("དཔེ།", "Similes/examples (དཔེ)"),
            ("ལུང་།", "Scriptural quotations (ལུང)"),
            ("གཙོ་གནད།", "Main teaching points (གཙོ་གནད)"),
            ("བསྡུས་དོན།", "Synthesis (བསྡུས་དོན)")]
    out = []
    for prefix, label in keep:
        for h, b in secs.items():
            if h.startswith(prefix):
                out.append(f"[{label}]\n{clean_md(b)}")
    return "\n\n".join(out)


PROMPT = """You are writing parts of a daily Buddhist practice plan in Tibetan, for ordinary lay readers, based ONLY on the commentary material supplied below for verses of Śāntideva's Bodhisattvacaryāvatāra (chapter {ch}, verses {s}–{e}). Never add outside knowledge.

ABSOLUTE RULES FOR ALL YOUR OUTPUT:
- Tibetan script only. No English, no transliteration, no markdown, no preamble, no explanations of what you did. Only the labelled blocks requested below.
- Plain, easy, 8th-grade modern Tibetan: short clear sentences, everyday words, no archaic or scholastic commentary phrasing, no dense unexplained philosophical compounds. An ordinary person must understand it on first reading.
- Ending particles: when a sentence ends with a verb whose last letter is one of ག ང ད ན བ མ ར ལ ས, the closing particle must begin with that SAME letter (ག→གོ, ང→ངོ, ད→དོ, ན→ནོ, བ→བོ, མ→མོ, ར→རོ, ལ→ལོ, ས→སོ); a syllable with no final consonant takes འོ. After such a particle ALWAYS write a double shad: e.g. བྱེད་དོ།། ཐོབ་བོ།། གཏོང་ངོ་།། འགྱུར་རོ།། བྱས་སོ།། Never a mismatch like གཏོང་དོ. Sentences ending in bare ཡིན། ཡོད། མེད། མིན། keep a single shad.
- Do not use Arabic or Tibetan numerals.

TODAY'S ROOT VERSES:
{verses}

COMMENTARY MATERIAL (the only allowed source):
{ground}

PRODUCE EXACTLY THESE LABELLED BLOCKS, in this order, each label on its own line:

===HOOK===
One short, warm, inviting Tibetan sentence (two at most) that makes the reader want to engage with TODAY'S particular verses. It will be placed right after the sentence "{citation}" (do NOT repeat that citation). Do NOT state, explain or paraphrase the verses' teaching (e.g. never write "without effort no merit arises") — that belongs elsewhere. Best forms: a genuine question addressed to the reader about their own life, or a vivid everyday scene that the verses speak to, ending with a question mark-like ནམ། / གམ། or an invitation. It must contain something concrete and specific to these verses — a vivid image from them, a genuine question to the reader, or a felt stake. FORBIDDEN: generic devotional closings that could fit any day, e.g. "སེམས་པ་སྤྲོ་པོ་དང་དད་པ་ཆེན་པོའི་ངང་ནས་ཉམས་ལེན་ལ་འཇུག་པར་ཞུ།". What is distinctive in today's verses: {distinct}

===EXTENDED_TYPE===
Decide whether the commentary contains one standout piece of extended material (a story, a simile, a scriptural quotation, a detailed breakdown, or a clarifying point) beyond ordinary verse explanation. Write exactly one of these words: འགྲེལ་བཤད / གནད་དོན / གཏམ་རྒྱུད / དཔེ / ལུང / རིན་ཐང་ཅན — choose the one that truly fits the material you pick (གཏམ་རྒྱུད only for a real story, དཔེ only for a simile/example, ལུང only for a scriptural quotation). Or write NONE if there is genuinely nothing beyond ordinary explanation.

===EXTENDED===
If not NONE: present that ONE best piece (not several stitched together; prefer the one that best supports today's practice) in plain modern Tibetan. Do NOT write any opening formula — it is added automatically. If you quote a scripture (ལུང), quote it exactly as in the material, and explain it plainly. Hard ceiling 250 Tibetan syllables — shorter is better, do not pad. If NONE, leave this block empty.

===PRACTICE_VERSE===
Pick the ONE verse from today's range that an ordinary person could most concretely act on today. Write only its number in this form: {ch}-<verse number in Arabic digits> (this one line is the only place digits are allowed).

===ACTION===
A first-person commitment to do one concrete thing TODAY that directly enacts what the chosen verse itself says (not a generic "be kind"/"be mindful" practice, not a retreat activity). Form: ངས་དེ་རིང་ ... རྒྱུ་ཡིན། HARD LIMIT: at most 25 Tibetan syllables.

===TAG===
Exactly one of these, copied exactly, whichever genuinely fits the action: {tags}
Do NOT simply pick the tag that matches the chapter's overall theme (e.g. patience in chapter six, diligence in chapter seven) — pick the tag that names what today's action specifically trains (e.g. dropping a harmful habit → སྡིག་པ་མི་བྱ་བ།; taming a mental state → རང་སེམས་འདུལ་བ།; reflecting on death, impermanence or the nature of things → ཤེས་རབ་ཀྱི་ཉམས་ལེན།; doing a virtuous deed → དགེ་བ་བྱ་བ།; giving → སྦྱིན་པའི་ཉམས་ལེན།; bearing hardship → བཟོད་པའི་ཉམས་ལེན།; joyful effort itself → བརྩོན་འགྲུས་ཀྱི་ཉམས་ལེན།).

===EXPLANATION===
Two to four short plain sentences explaining the benefit of this practice and how it connects to the chosen verse, grounded in the commentary. Do not include the tag here.
"""


def with_genitive(word: str) -> str:
    """word + the genitive its final letter takes: ཀྱི after ག ད བ ས, གྱི after ང ན མ ར ལ, འི fused otherwise."""
    g = genitive_after(word)
    return word + g if g == "འི" else f"{word}་{g}"


def citation_phrase(ch, s, e):
    """Section-2 citation, e.g. ལེའུ་བདུན་པའི་ཚིགས་བཅད་དང་པོ་ནས་གཉིས་པ་བར་ཚིགས་བཅད་གཉིས་ཀྱི་ཐོག་ལ་ཡིན།"""
    if s == e:
        return f"ལེའུ་{ordinal(ch)}འི་ཚིགས་བཅད་{with_genitive(ordinal(s))}་ཐོག་ལ་ཡིན།"
    return (f"ལེའུ་{ordinal(ch)}འི་ཚིགས་བཅད་{ordinal(s)}་ནས་{ordinal(e)}་བར་"
            f"ཚིགས་བཅད་{with_genitive(cardinal(e - s + 1))}་ཐོག་ལ་ཡིན།")


def day_meta(day):
    ch, s, e = schedule_row(day)
    target = locate_file(day, ch, s, e)
    vs = {v: verse_text(ch, v) for v in range(s, e + 1)}
    title = f"# ཉིན་ {tibnum(day)} — སྤྱོད་འཇུག་ལེའུ་{ordinal(ch)}། ཚིགས་བཅད་{tibnum(s)}" + \
            (f"–{tibnum(e)}" if e != s else "")
    return dict(day=day, ch=ch, s=s, e=e, target=str(target), verses=vs,
                citation=citation_phrase(ch, s, e), title=title)


def prep(day):
    meta = day_meta(day)
    ch, s, e, vs, cit, target = meta["ch"], meta["s"], meta["e"], meta["verses"], meta["citation"], Path(meta["target"])
    missing = []
    gparts = []
    for v in vs:
        g = grounding(ch, v)
        if g is None:
            missing.append(f"{ch}-{v}")
            g = "(no commentary summary available for this verse)"
        gparts.append(f"--- Verse {ch}-{v} ---\n{g}")
    meta["missing"] = missing
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / f"day-{day}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    verses_txt = "\n\n".join(f"{t}" for t in vs.values())
    prompt = PROMPT.format(ch=ch, s=s, e=e, verses=verses_txt, ground="\n\n".join(gparts),
                           citation="དེ་རིང་གི་ཉམས་ལེན་ནི་" + cit, distinct="{DISTINCT}",
                           tags=" / ".join(TAGS))
    (WORK / f"day-{day}.prompt.txt").write_text(prompt, encoding="utf-8")
    print(f"DAY {day}: ch{ch} v{s}-{e} -> {target.name}; missing summaries: {missing or 'none'}")
    print(f"citation: {cit}")
    print(f"prompt: {WORK / f'day-{day}.prompt.txt'} ({len(prompt)} chars)")


# ---------------- checks ----------------
SUFFIX = set("གངདནབམརལས")
PARTICLES = {"གོ": "ག", "ངོ": "ང", "དོ": "ད", "ནོ": "ན", "བོ": "བ", "མོ": "མ", "རོ": "ར", "ལོ": "ལ", "སོ": "ས"}
VOWELS = set("ཱིེོཻཽུ")


def expected_particle(syl):
    if len(syl) >= 2 and syl[-1] in SUFFIX:
        return syl[-1] + "ོ"
    return "འོ"


PART_RE = re.compile(r"([\u0F40-\u0FBC]+)་(གོ|ངོ|དོ|ནོ|བོ|མོ|རོ|ལོ|སོ|འོ)་?\s*(།+)")


def fix_particles(text):
    """Fix mismatched ending particles and force double shad after them. Returns (text, notes)."""
    notes = []

    def rep(m):
        syl, part, shad = m[1], m[2], m[3]
        exp = expected_particle(syl)
        # exclude non-final usages: only treat when followed by shad (regex already requires)
        if part != exp:
            notes.append(f"particle fix: {syl}་{part} -> {syl}་{exp}")
            part = exp
        sep = "་" if part == "ངོ" else ""
        # a stem with no suffix consonant fuses with འོ (འགྲོའོ།།), it is not tsheg-separated
        new = f"{syl}འོ།།" if part == "འོ" else f"{syl}་{part}{sep}།།"
        if m[0] != new and part == m[2]:
            notes.append(f"shad fix: {m[0]!r} -> {new!r}")
        return new
    out = PART_RE.sub(rep, text)
    # contracted forms like སྡེའོ། / དཀའོ། : force double shad
    out2 = re.sub(r"([\u0F40-\u0FBC]འོ)་?\s*།(?!།)", lambda m: m[1] + "།།", out)
    if out2 != out:
        notes.append("shad fix on contracted འོ")
    return out2, notes


def non_tibetan(text):
    t = re.sub(r"\^\d+-\d+", "", text)
    return re.findall(r"[A-Za-z0-9\u0900-\u097F\u4E00-\u9FFF]+", t)


def parse_out(raw):
    raw = raw.replace("```", "")
    blocks = {}
    cur = None
    for line in raw.splitlines():
        m = re.fullmatch(r"\s*===\s*([A-Z_]+)\s*===\s*", line)
        if m:
            cur = m[1]
            blocks[cur] = []
            continue
        if cur:
            blocks[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in blocks.items()}


def normalize(text):
    """Mechanical cleanup of model prose: ༎ → །།, whitespace collapsed to single spaces.

    Spaces after a tsheg at clause boundaries are left alone (a style choice, not an error)."""
    return " ".join(text.replace("༎", "།།").split())


def strip_repeated_citation(hook, citation):
    """The model sometimes repeats the citation the script already prepends; drop it."""
    for lead in ("དེ་རིང་གི་ཉམས་ལེན་ནི་" + citation, citation, citation.rstrip("།")):
        if lead in hook:
            return hook.replace(lead, "", 1).lstrip(" །"), True
    return hook, False


def assemble(day, force=False, dry_run=False):
    """Returns True if the day file was written (to <work>/day-N.md instead with dry_run)."""
    meta = json.loads((WORK / f"day-{day}.json").read_text(encoding="utf-8"))
    raw = (WORK / f"day-{day}.out.txt").read_text(encoding="utf-8")
    b = parse_out(raw)
    errs, notes = [], []
    for k in ["HOOK", "EXTENDED_TYPE", "PRACTICE_VERSE", "ACTION", "TAG", "EXPLANATION"]:
        if not b.get(k):
            errs.append(f"missing block {k}")
    if errs:
        print(f"DAY {day}: ERRORS", *errs, sep="\n   - ")
        return False
    ch, s, e = meta["ch"], meta["s"], meta["e"]
    hook, cut = strip_repeated_citation(normalize(b["HOOK"]), meta["citation"])
    if cut:
        notes.append("removed citation repeated in hook")
    hook, n1 = fix_particles(hook)
    notes += n1
    sec2 = "དེ་རིང་གི་ཉམས་ལེན་ནི་" + meta["citation"] + " " + hook
    verses = meta["verses"]
    sec3 = "\n\n".join(verses[str(v)] for v in range(s, e + 1))
    et = b["EXTENDED_TYPE"].strip().strip("/").strip()
    sec4 = None
    if et.upper() != "NONE":
        et = et.rstrip("་")
        if et not in SEC4_VARIANTS:
            errs.append(f"bad EXTENDED_TYPE {et!r}")
        body, n2 = fix_particles(normalize(b.get("EXTENDED", "")))
        notes += n2
        if not body:
            errs.append("EXTENDED empty but type given")
        sec4 = SEC4_PHRASE.format(v=et) + " " + body
        c4 = count_syllables(sec4)
        if c4 > 300:
            errs.append(f"Section 4 too long: {c4} syllables")
    pv = re.sub(r"\s", "", b["PRACTICE_VERSE"])
    m = re.fullmatch(rf"{ch}-(\d+)", pv)
    if not m or not (s <= int(m[1]) <= e):
        errs.append(f"bad PRACTICE_VERSE {pv!r}")
        chosen = s
    else:
        chosen = int(m[1])
    action, n3 = fix_particles(normalize(b["ACTION"]))
    notes += n3
    ca = count_syllables(action)
    if ca > 30:
        errs.append(f"ACTION too long: {ca} syllables")
    if not action.startswith("ངས་དེ་རིང་"):
        errs.append("ACTION not a first-person 'ངས་དེ་རིང་' commitment")
    tag = b["TAG"].strip().strip("[]()_ ").strip()
    if not tag.endswith("།"):
        tag += "།"
    if tag not in TAGS:
        errs.append(f"bad TAG {tag!r}")
    expl, n4 = fix_particles(normalize(b["EXPLANATION"]))
    notes += n4
    vtxt = verses[str(chosen)]
    doc = [meta["title"], "", SEC1, "", "# ☕️ ངོ་སྤྲོད།", "", sec2, "", "# 📖 དེ་རིང་གི་རྩ་ཚིག", "", sec3, ""]
    if sec4:
        doc += ["# 💡 གོ་རྟོགས།", "", sec4, ""]
    doc += [SEC5, "", "# 📿 དེ་རིང་གི་ཉམས་ལེན།", "", "## ཉམས་ལེན་དངོས།:", action, "",
            "## དེའི་འགྲེལ་བཤད།:", f"_({tag})_ {expl}", "", "## ཚིགས་བཅད་དངོས།:", vtxt, ""]
    content = "\n".join(doc)
    gen_text = " ".join([hook, sec4 or "", action, expl])
    nt = non_tibetan(gen_text) + re.findall(r"[༠-༩]+", gen_text)
    if nt:
        errs.append(f"non-Tibetan tokens or numerals in generated text: {nt}")
    stats = dict(action_syl=ca, sec4_syl=count_syllables(sec4) if sec4 else 0, sec4_type=et if sec4 else "NONE",
                 tag=tag, chosen=f"{ch}-{chosen}")
    print(f"DAY {day}: {json.dumps(stats, ensure_ascii=False)}")
    for n in notes:
        print("  note:", n)
    if errs:
        print("  ERRORS:", *errs, sep="\n   - ")
        if not force:
            return False
    out = WORK / f"day-{day}.md" if dry_run else Path(meta["target"])
    out.write_text(content, encoding="utf-8")
    (WORK / f"day-{day}.stats.json").write_text(json.dumps(stats, ensure_ascii=False), encoding="utf-8")
    print(f"  wrote {out}")
    return True


# ---------------- independent Phase-4 check of files on disk ----------------
HEADS = ["ཉིན་", "🪷", "☕️", "📖", "💡", "💧", "📿"]


def check(day):
    """Re-derive everything from the sources and check the day file as written. Returns a list of problems."""
    meta = day_meta(day)
    ch, s, e = meta["ch"], meta["s"], meta["e"]
    t = Path(meta["target"]).read_text(encoding="utf-8")
    P = []
    heads = re.findall(r"^# (\S+)", t, re.M)
    if heads not in (HEADS, [h for h in HEADS if h != "💡"]):
        return [f"headings {heads}"]
    if SEC1 not in t:
        P.append("Section 1 differs from the fixed text")
    if SEC5 not in t:
        P.append("Section 5 differs from the fixed text")

    def sec(a, b):
        return t.split(a, 1)[1].split(b, 1)[0].strip()
    s2 = sec("# ☕️ ངོ་སྤྲོད།", "# 📖")
    lead = "དེ་རིང་གི་ཉམས་ལེན་ནི་" + meta["citation"] + " "
    if not s2.startswith(lead):
        P.append("Section 2 does not start with prefix + citation")
    s3 = sec("# 📖 དེ་རིང་གི་རྩ་ཚིག", "# 💡" if "# 💡" in t else "# 💧")
    if s3 != "\n\n".join(meta["verses"][v] for v in range(s, e + 1)):
        P.append("Section 3 verses differ from the root text")
    s4 = sec("# 💡 གོ་རྟོགས།", "# 💧") if "# 💡" in t else ""
    if s4:
        if not any(s4.startswith(SEC4_PHRASE.format(v=v)) for v in SEC4_VARIANTS):
            P.append("Section 4 opening phrase")
        if count_syllables(s4) > 300:
            P.append(f"Section 4 {count_syllables(s4)} syllables")
    s6 = t.split("# 📿 དེ་རིང་གི་ཉམས་ལེན།", 1)[1]
    m = re.search(r"## ཉམས་ལེན་དངོས།:\n(.*?)\n\n## དེའི་འགྲེལ་བཤད།:\n(.*?)\n\n## ཚིགས་བཅད་དངོས།:\n(.*)", s6, re.S)
    if not m:
        return P + ["Section 6 structure"]
    act, expl, vv = m[1].strip(), m[2].strip(), m[3].strip()
    if count_syllables(act) > 30:
        P.append(f"action {count_syllables(act)} syllables")
    if not act.startswith("ངས་དེ་རིང་"):
        P.append("action is not a ངས་དེ་རིང་ commitment")
    tm = re.match(r"_\((.+?)\)_ ", expl)
    if not tm or tm[1] not in TAGS:
        P.append("tag missing or not _(tag)_ from the list")
    an = re.search(r"\^(\d+)-(\d+)$", vv)
    if not an or int(an[1]) != ch or not s <= int(an[2]) <= e or vv != meta["verses"][int(an[2])]:
        P.append("Section 6 verse differs from the root text")
    gen = " ".join([s2[len(lead):] if s2.startswith(lead) else s2, s4, act, expl])
    if "༎" in gen:
        P.append("༎ in generated text")
    nt = non_tibetan(gen) + re.findall(r"[༠-༩]+", gen)
    if nt:
        P.append(f"non-Tibetan/numerals {nt}")
    _, pnotes = fix_particles(gen)
    if pnotes:
        P.append(f"particle issues {pnotes}")
    if re.search(r"[`\[\]]|\(\s*,", gen):
        P.append("markup/citation debris")
    return P


def parse_days(args):
    days = []
    for a in args:
        for part in a.split(","):
            if not part:
                continue
            if "-" in part:
                x, y = map(int, part.split("-"))
                days += range(x, y + 1)
            else:
                days.append(int(part))
    return days


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("prep", "assemble", "check"):
        raise SystemExit(__doc__)
    cmd = sys.argv[1]
    days = parse_days([a for a in sys.argv[2:] if not a.startswith("--")])
    failed = []
    for d in days:
        try:
            if cmd == "prep":
                prep(d)
            elif cmd == "assemble":
                if not assemble(d, force="--force" in sys.argv, dry_run="--dry-run" in sys.argv):
                    failed.append(d)
            else:
                probs = check(d)
                print(d, "OK" if not probs else probs)
                if probs:
                    failed.append(d)
        except SystemExit as ex:  # schedule/file/anchor problems: report, skip the day, keep going
            print(f"DAY {d}: STOPPED — {ex}")
            failed.append(d)
    if failed:
        print(f"{cmd} failed for days: {failed}")
        sys.exit(1)
