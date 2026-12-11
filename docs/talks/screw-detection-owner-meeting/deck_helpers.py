#!/usr/bin/env python3
"""Generate complete owner-review tables from the retained source snapshot.

No remote repositories, chart renderer or experiment reruns are needed to build.
Markdown table cells are preserved, transposed where needed for projection.
"""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "sources"


def plain(s):
    s = re.sub(r"\bCORE\b", "managed system", s)
    substitutions = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%",
                     "$": r"\$", "#": r"\#", "_": r"\_\allowbreak{}",
                     "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
                     "^": r"\textasciicircum{}", "θ": r"\(\theta\)",
                     "ε": r"\(\varepsilon\)", "≥": r"\(\geq\)",
                     "≤": r"\(\leq\)", "→": r"\(\rightarrow\)",
                     "×": r"\(\times\)", "⟺": r"\(\Leftrightarrow\)",
                     "−": r"\(-\)"}
    return "".join(substitutions.get(c, c) for c in s)


def tex(s):
    s = s.replace(r"\|", "|")
    return "".join(r"\texttt{" + plain(p[1:-1]) + "}" if p.startswith("`")
                   else r"\textbf{" + tex(p[2:-2]) + "}" if p.startswith("**")
                   else plain(p)
                   for p in re.split(r"(`[^`]+`|\*\*.+?\*\*)", s))


def tables(path):
    result, current = [], []
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if line.strip().startswith("|"):
            cells = [s.strip() for s in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            if not all(re.fullmatch(r"[:\- ]+", c) for c in cells):
                current.append((number, cells))
        elif current:
            result.append(current)
            current = []
    if current:
        result.append(current)
    return result


def table_by_header(all_tables, first):
    matches = [t for t in all_tables if t[0][1][0] == first]
    assert len(matches) == 1, (first, len(matches))
    return matches[0]


def frame(title, body, source="", label=None, note="", size="small"):
    options = "t" + (",label=" + label if label else "")
    content = [rf"\begin{{frame}}[{options}]{{{tex(title)}}}", rf"\{size}", body]
    if source:
        content.append(r"\evidence{" + tex(source) + r"\hfill\hyperlink{overview}{Overview}}")
    if note:
        content.append(r"\note{" + tex(note) + "}")
    content.append(r"\end{frame}")
    return "\n".join(content) + "\n\n"


def fields(rows, font=10.5):
    body = [rf"{{\normalfont\robosapiensbook\fontsize{{{font}}}{{{font+2}}}\selectfont",
            r"\renewcommand{\arraystretch}{1.18}",
            r"\begin{tabularx}{\textwidth}{@{}>{\raggedright\arraybackslash}p{.18\textwidth}>{\raggedright\arraybackslash}X@{}}",
            r"\toprule"]
    for index, (key, value) in enumerate(rows):
        body.append(r"\textbf{" + tex(key) + "} & " + tex(value) + r" \\")
        if index != len(rows)-1:
            body.append(r"\midrule")
    body.extend([r"\bottomrule", r"\end{tabularx}}"])
    return "\n".join(body)


def source_line(number):
    return f"Source: SHARD elicitation worksheet, line {number}."
