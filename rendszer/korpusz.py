"""PDF → szakaszok (§) → bekezdések. Determinisztikus, nincs API-hívás.

A Nemzeti Jogszabálytár (NJT) nyomtatási PDF-jéből dolgozik, három lépésben:

1. Oldalanként sorokra bont, és eldobja a zajt: fejléc, lábléc, oldalszám,
   a lap alji lábjegyzetblokk és a struktúrajelekhez tapadt lábjegyzetszámok
   (pl. "(4a)17 A képviselő" → "(4a) A képviselő").
2. A sorokat szakaszokba gyűjti. Új szakasz kezdődik, ha a sor "N. §"-sal indul
   és utána nem kisbetűs folytatás jön (különben ez csak egy sor elejére tört
   hivatkozás, pl. "62. § rendelkezései szerint").
3. A szakaszt bekezdésekre bontja a "(k) Nagybetű" jelek mentén.

"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

import pdfplumber

from rendszer import config

# 1. oldalak tisztítása
PART = re.compile(r"^[A-ZÁÉÍÓÖŐÚÜŰ]+\s+RÉSZ$")
CHAPTER = re.compile(r"^[IVXLCDM]+\.\s*Fejezet$")
SUBCHAPTER = re.compile(r"^\d+[a-z]?\.\s*alfejezet$", re.IGNORECASE)
SECTION = re.compile(r"^(\d+(?:/[A-Z]|[A-Z])?\.\s*§)\s*(.*)$")
SUBSECTION = re.compile(r"^(\(\d+[a-z]?\))\s*(.*)$")

NOISE_LINES = {"1995. évi CXVII. törvény", "a személyi jövedelemadóról",
               "2007. évi CXXVII. törvény", "az általános forgalmi adóról", "Az Országgyűlés"}
NOISE_PATTERNS = [
    r"^\d{4}\.\s*\d{2}\.\s*\d{2}\.\s*\d{2}:\d{2}\s+.*törvény.*$",  # böngésző-fejléc
    r"^\-\s*\d+\s*\-$", r"^Hatályos:", r"^Lekérdezés ideje:", r"^https?://", r"^\d+/\d+$",
    r"^\d+$",                                                      # magában álló lábjegyzetszám
    r"^a személyi jövedelemadóról\d+$", r"^az általános forgalmi adóról\d+$",
]
# Lábjegyzetblokk eleje: szám, utána szóköz NÉLKÜL nagybetű/idézőjel ("17A 8. § ...").
# A "15 napon belül" típusú jogszabályszöveg így nem egyezik.
FOOTNOTE_START = re.compile(r"^\d+(?=[A-ZÁÉÍÓÖŐÚÜŰ„“\"])")
# Struktúrajelhez (§, (k), a)) tapadt lábjegyzetszám.
MARKER_FOOTNOTES = [
    (re.compile(r"^(\d+(?:/[A-Z]|[A-Z])?\.\s*§)\s*\d+(?=\s|$)"), r"\1 "),
    (re.compile(r"^(\(\d+[a-z]?\))\s*\d+(?=\s|$)"), r"\1 "),
    (re.compile(r"^([a-z]{1,3}\))\s*\d+(?=\s|$)"), r"\1 "),
]


def norm(text: str) -> str:
    """Minden szóközsorozatot egy szóközre cserél, és levágja a széleket."""
    return re.sub(r"\s+", " ", text).strip()


def strip_marker_footnotes(text: str) -> str:
    """Leveszi a struktúrajelekhez tapadt lábjegyzetszámot: "(4a)17 A" → "(4a) A"."""
    text = norm(text)
    for pattern, replacement in MARKER_FOOTNOTES:
        text = pattern.sub(replacement, text)
    return norm(text)


def styled_headings(page) -> set[str]:
    """A félkövér-dőlt (BoldItalic) sorok: az NJT így szedi az alcímeket.

    Sor = azonos függőleges helyzetű szavak (1 pt tűréssel); alcím, ha a sor
    karaktereinek legalább fele BoldItalic.
    """
    lines: list[tuple[float, list[dict]]] = []
    # a szavakat függőleges helyzet szerint sorokba csoportosítjuk
    for word in page.extract_words(extra_attrs=["fontname", "size"]):
        top = float(word["top"])
        for i, (line_top, words) in enumerate(lines):
            if abs(line_top - top) <= 1.0:
                words.append(word)
                lines[i] = ((line_top * (len(words) - 1) + top) / len(words), words)
                break
        else:
            lines.append((top, [word]))
    headings = set()
    for _, words in sorted(lines, key=lambda item: item[0]):
        words = sorted(words, key=lambda w: w["x0"])
        text = norm(" ".join(w["text"] for w in words))
        total = sum(max(len(w["text"]), 1) for w in words)
        bold_italic = sum(max(len(w["text"]), 1) for w in words if "BoldItalic" in w.get("fontname", ""))
        # alcím, ha a karakterek legalább fele félkövér-dőlt
        if text and total and bold_italic / total >= 0.5:
            headings.add(text)
    return headings


def section_start(line: str):
    """SECTION-egyezés, ha a sor valódi szakaszkezdet (nem sor elejére tört hivatkozás)."""
    match = SECTION.match(line)
    if not match:
        return None
    rest = strip_marker_footnotes(match.group(2).strip())
    if not rest or SUBSECTION.match(rest):
        return match
    # kisbetűs vagy írásjeles folytatás: ez csak egy sor elejére tört hivatkozás
    if rest[0].islower() or rest[0] in "-–—,;:)]":
        return None
    return match


def clean_page(text: str, page_number: int, headings: set[str]) -> list[tuple[str, bool]]:
    """Egy oldal tiszta sorai: (szöveg, alcím-e)."""
    lines, previous = [], None
    for raw in text.splitlines():
        line = norm(raw)
        if not line or line in NOISE_LINES or any(re.match(p, line) for p in NOISE_PATTERNS):
            continue
        # egymás után ismétlődő sort (pl. kétszer kinyert fejlécet) csak egyszer veszünk fel
        if line != previous:
            lines.append(line)
        previous = line
    for i, line in enumerate(lines):          # a lábjegyzetblokk a lap aljáig tart
        if FOOTNOTE_START.match(line):
            lines = lines[:i]
            break
    cleaned = []
    for line in lines:
        is_heading = line in headings
        if not is_heading:
            trimmed = re.sub(r"(?<=\D)\d+$", "", line).strip() 
            if trimmed in headings:
                line, is_heading = trimmed, True
        line = strip_marker_footnotes(line)
        if line:
            cleaned.append((line, is_heading))
    if page_number == 1:                      # az első oldalon a címlap után indul a szöveg
        start = next((i for i, (line, _) in enumerate(cleaned)
                      if PART.match(line) or CHAPTER.match(line) or section_start(line)), 0)
        cleaned = cleaned[start:]
    return cleaned


# 2. szakaszok
def load_sections(pdf_path: Path, first: str, last: str) -> list[dict]:
    """A [first, last] tartomány szakaszai: {number, text, page, part, chapter, subheading}."""
    sections: list[dict] = []
    state = {"part": None, "chapter": None, "subheading": None}
    current: dict | None = None
    pending_heading: list[str] = []

    def close() -> bool:
        """Lezárja a nyitott szakaszt; True, ha ez volt az utolsó kért szakasz."""
        nonlocal current
        if current is None:
            return False
        text = norm(" ".join(current.pop("lines")))
        if text:
            sections.append({**current, "text": text})
        finished = current["number"] == last
        current = None
        return finished

    with pdfplumber.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            done = False
            for line, is_heading in clean_page(page.extract_text() or "", page_number,
                                               styled_headings(page)):
                # rész/fejezet/alfejezet cím: lezárja az előző szakaszt, és frissíti a helyzetet
                if PART.match(line) or CHAPTER.match(line) or SUBCHAPTER.match(line):
                    if done := close():
                        break
                    pending_heading = []
                    if PART.match(line):
                        state.update(part=line, chapter=None, subheading=None)
                    elif CHAPTER.match(line):
                        state.update(chapter=line, subheading=None)
                    else:
                        state["subheading"] = None
                    continue
                # új szakasz (§) kezdődik?
                match = section_start(line)
                if match:
                    if done := close():
                        break
                    if pending_heading:
                        state["subheading"] = norm(" ".join(pending_heading))
                        pending_heading = []
                    current = {"number": match.group(1), "page": page_number, **state, "lines": []}
                    rest = strip_marker_footnotes(match.group(2).strip())
                    if rest:
                        current["lines"].append(rest)
                    continue
                if is_heading:                 # az alcím a KÖVETKEZŐ szakaszhoz tartozik
                    if done := close():
                        break
                    pending_heading.append(line)
                    continue
                if current is not None:
                    # egyébként a sor a nyitott szakasz szövegéhez tartozik
                    current["lines"].append(line)
            if done:
                break
        else:
            close()

    numbers = [s["number"] for s in sections]
    # csak a kért [first, last] tartomány szakaszait adjuk vissza
    start, end = numbers.index(first), numbers.index(last)
    return [{k: s[k] for k in ("number", "text", "page", "part", "chapter", "subheading")}
            for s in sections[start:end + 1]]


SECTION_NUMBER = re.compile(r"^(?P<n>\d+)(?:/(?P<suffix>[A-Z]+))?\. §$")


def section_key(number: str) -> tuple[int, str]:
    """"64/A. §" → (64, "A"): rendezhető kulcs a szakaszszámok összehasonlításához."""
    match = SECTION_NUMBER.match(number.strip())
    if not match:
        raise ValueError(f"Nem értelmezhető szakaszszám: {number!r}")
    return int(match.group("n")), match.group("suffix") or ""


def repair_sections(sections: list[dict], first: str, last: str) -> tuple[list[dict], list[dict]]:
    """A szakasznak látszó kereszthivatkozásokat visszafűzi az előző szakaszhoz."""
    low, high = section_key(first), section_key(last)
    repaired, repairs = [], []
    for section in sections:
        try:
            key = section_key(section["number"])
            # valódi szakasz: a tartományon belül van, és nagyobb az előzőnél
            plausible = low <= key <= high and (not repaired or key > section_key(repaired[-1]["number"]))
        except ValueError:
            plausible = False
        if plausible or not repaired:
            repaired.append(dict(section))
            continue
        previous = repaired[-1]
        # nem valódi: a sort visszafűzzük az előző szakasz szövegéhez
        previous["text"] = previous["text"].rstrip() + " " + section["number"] + " " + section["text"].lstrip()
        repairs.append({"spurious_section": section["number"], "merged_into": previous["number"]})
    return repaired, repairs


# 3. bekezdések
# Bekezdésjel: "(3) Nagybetű", előtte mondatvég (vagy a szakasz eleje).
PARAGRAPH = re.compile(r"(?<!\S)\((?P<label>[1-9][0-9]*[a-z]?)\)\s*(?P<first>\S)")
LEADING_LABELS = re.compile(r"^\s*((?:\([1-9][0-9]*[a-z]?\)\s*)+)")


def split_section(section: dict) -> list[dict]:
    """Egy § bekezdésekre bontása; jel nélküli § egyetlen egység marad.

    Ha a szakasz eleje csupa hatályon kívüli jel ("(1) (2) Ha ..."), az élő
    bekezdés az utolsó jel számát kapja.
    """
    text, number = section["text"], section["number"]
    # bekezdésjel csak ott, ahol nagybetű követi, és előtte mondatvég vagy a szöveg eleje áll
    markers = [m for m in PARAGRAPH.finditer(text)
               if m.group("first").isupper()
               and (not text[:m.start()].rstrip() or text[:m.start()].rstrip()[-1] in ".!?")]
    pieces: list[tuple[str | None, str]] = []
    if not markers:
        pieces.append((None, text))
    else:
        lead = text[:markers[0].start()]
        if lead.strip():
            leading = LEADING_LABELS.match(lead)
            labels = re.findall(r"\(([1-9][0-9]*[a-z]?)\)", leading.group(1)) if leading else []
            pieces.append((labels[-1] if labels else "bev", lead))
        # minden bekezdés a saját jelétől a következő jelig tart
        for i, match in enumerate(markers):
            end = markers[i + 1].start() if i + 1 < len(markers) else len(text)
            pieces.append((match.group("label"), text[match.start():end]))
    return [{"number": number if label is None else f"{number} ({label})",
             "parent_number": number, "paragraph": label, "text": piece.strip(),
             "page": section["page"], "part": section["part"], "chapter": section["chapter"],
             "subheading": section["subheading"]}
            for label, piece in pieces]


def sha(text: str) -> str:
    """A szöveg sha256 lenyomata (ezzel ellenőrizzük, hogy egy szöveg nem változott)."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_corpus(law: str) -> dict:
    """Egy törvényrész korpusza a PDF-ből: {"law", "sections", "units": [...bekezdések...], "repairs"}."""
    spec = config.LAWS[law]
    raw = load_sections(config.JOGSZABALYOK / spec["pdf"], spec["first"], spec["last"])
    sections, repairs = repair_sections(raw, spec["first"], spec["last"])
    units = [u for s in sections for u in split_section(s)]
    for position, unit in enumerate(units, 1):
        unit["position"] = position
        unit["text_sha256"] = sha(unit["text"])
    return {"law": law, "sections": sections, "units": units, "repairs": repairs}


if __name__ == "__main__":
    for law in config.LAWS:
        corpus = load_corpus(law)
        print(f"{law}: {len(corpus['sections'])} §, {len(corpus['units'])} bekezdés, javítás: {corpus['repairs']}")
