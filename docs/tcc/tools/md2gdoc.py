"""Converte seções em Markdown simplificado em requisições documents.batchUpdate.

Formato: '## ' (seção secundária), '### ' (terciária), '[TABELA n – título]' ou
'[QUADRO n – título]' (legenda), linhas '|...|' (tabela; 1ª linha = cabeçalho),
'Fonte: ...' (fonte), '*texto*' (itálico); demais linhas são parágrafos de texto.
Os blocos são inseridos em ordem inversa no índice informado (início de um parágrafo vazio).
Uso: python md2gdoc.py INDICE saida.json arquivo1.md [arquivo2.md ...]
"""

import json
import re
import sys

TNR = {"fontFamily": "Times New Roman", "weight": 400}
Z = {"unit": "PT"}


def pt(v):
    return {"magnitude": v, "unit": "PT"}


BODY = {"alignment": "JUSTIFIED", "indentFirstLine": pt(35.43), "indentStart": Z, "indentEnd": Z,
        "lineSpacing": 150, "namedStyleType": "NORMAL_TEXT", "spaceAbove": Z, "spaceBelow": Z,
        "keepWithNext": False, "keepLinesTogether": False}
H2 = {"alignment": "START", "indentFirstLine": Z, "indentStart": Z, "keepWithNext": True,
      "lineSpacing": 150, "namedStyleType": "HEADING_2", "pageBreakBefore": False,
      "spaceAbove": pt(18), "spaceBelow": pt(18)}
H3 = dict(H2, namedStyleType="HEADING_3")
CAPTION = {"alignment": "CENTER", "indentFirstLine": Z, "indentStart": Z, "indentEnd": Z,
           "keepWithNext": True, "keepLinesTogether": False, "lineSpacing": 100,
           "namedStyleType": "NORMAL_TEXT", "spaceAbove": pt(12), "spaceBelow": pt(6)}
FONTE = dict(CAPTION, keepWithNext=False, spaceAbove=pt(6), spaceBelow=pt(12))
SPACER = {"alignment": "JUSTIFIED", "indentFirstLine": Z, "indentStart": Z, "indentEnd": Z,
          "lineSpacing": 100, "namedStyleType": "NORMAL_TEXT", "spaceAbove": Z, "spaceBelow": Z,
          "keepWithNext": True}
CELL_P = {"alignment": "START", "indentFirstLine": Z, "indentStart": Z, "indentEnd": Z,
          "lineSpacing": 100, "namedStyleType": "NORMAL_TEXT", "spaceAbove": Z, "spaceBelow": Z}


def u16(s):
    return len(s.encode("utf-16-le")) // 2


def parse(text):
    blocks, table = [], None
    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(re.fullmatch(r":?-+:?", c) for c in cells):
                continue
            if table is None:
                table = {"kind": "table", "rows": []}
                blocks.append(table)
            table["rows"].append(cells)
            continue
        table = None
        if not line.strip():
            continue
        if line.startswith("### "):
            blocks.append({"kind": "h3", "text": line[4:]})
        elif line.startswith("## "):
            blocks.append({"kind": "h2", "text": line[3:]})
        elif m := re.fullmatch(r"\[(TABELA|QUADRO|FIGURA) (.+)\]", line):
            blocks.append({"kind": "caption", "text": m.group(1).capitalize() + " " + m.group(2)})
        elif line.startswith(("Fonte:", "Nota:")):
            blocks.append({"kind": "fonte", "text": line})
        else:
            blocks.append({"kind": "body", "text": line})
    return blocks


def runs(text):
    """Remove marcas de itálico e devolve (texto, [(ini, fim)])."""
    out, spans, pos = "", [], 0
    for part in re.split(r"(\*[^*]+\*)", text):
        if part.startswith("*") and part.endswith("*") and len(part) > 2:
            inner = part[1:-1]
            spans.append((u16(out), u16(out) + u16(inner)))
            out += inner
        else:
            out += part
    return out, spans


STYLE = {"h2": H2, "h3": H3, "caption": CAPTION, "fonte": FONTE, "body": BODY}


def text_requests(index, group):
    """Insere um grupo de parágrafos consecutivos do mesmo tipo com um único estilo."""
    kind = group[0]["kind"]
    style = STYLE[kind]
    texts, spans = [], []
    off = 0
    for b in group:
        t, sp = runs(b["text"])
        spans += [(off + a, off + c) for a, c in sp]
        texts.append(t)
        off += u16(t) + 1
    full = "\n".join(texts) + "\n"
    n = u16(full)
    rng = {"startIndex": index, "endIndex": index + n}
    ts = {"weightedFontFamily": TNR, "fontSize": pt(12), "bold": kind in ("h3", "caption"),
          "italic": False, "foregroundColor": {"color": {"rgbColor": {}}}}
    reqs = [
        {"insertText": {"location": {"index": index}, "text": full}},
        {"updateParagraphStyle": {"range": rng, "paragraphStyle": style, "fields": ",".join(style)}},
        {"updateTextStyle": {"range": rng, "textStyle": ts, "fields": ",".join(ts)}},
    ]
    for a, b in spans:
        reqs.append({"updateTextStyle": {"range": {"startIndex": index + a, "endIndex": index + b},
                                         "textStyle": {"italic": True}, "fields": "italic"}})
    if kind == "caption":
        # parágrafo vazio entre a legenda e a tabela (criado por insertTable)
        sp = {"startIndex": index + n, "endIndex": index + n + 1}
        reqs += [{"updateParagraphStyle": {"range": sp, "paragraphStyle": SPACER, "fields": ",".join(SPACER)}},
                 {"updateTextStyle": {"range": sp, "textStyle": {"fontSize": pt(1), "weightedFontFamily": TNR,
                                                                  "bold": False},
                                      "fields": "fontSize,weightedFontFamily,bold"}}]
    return reqs


def table_requests(index, block):
    rows = block["rows"]
    r, c = len(rows), max(len(x) for x in rows)
    s = index + 1
    reqs = [{"insertTable": {"rows": r, "columns": c, "location": {"index": index}}},
            {"updateParagraphStyle": {"range": {"startIndex": index, "endIndex": index + 1},
                                      "paragraphStyle": SPACER, "fields": ",".join(SPACER)}},
            {"updateTextStyle": {"range": {"startIndex": index, "endIndex": index + 1},
                                 "textStyle": {"fontSize": pt(1), "weightedFontFamily": TNR},
                                 "fields": "fontSize,weightedFontFamily"}}]
    total = 0
    header_len = 0
    italics = []
    for i in reversed(range(r)):
        for j in reversed(range(c)):
            val = rows[i][j] if j < len(rows[i]) else ""
            p = s + 3 + i * (1 + 2 * c) + 2 * j
            text, sp = runs(val)
            if text:
                reqs.append({"insertText": {"location": {"index": p}, "text": text}})
            # posição final do texto: deslocada pelo conteúdo das células anteriores
            italics.append((i, j, sp))
            total += u16(text)
            if i == 0:
                header_len += u16(text)
    # posições finais (após todo o preenchimento)
    end = s + 1 + r * (1 + 2 * c) + total
    hdr_end = s + 3 + c * 2 + header_len
    reqs += [
        {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": end},
                                  "paragraphStyle": CELL_P, "fields": ",".join(CELL_P)}},
        {"updateTextStyle": {"range": {"startIndex": s, "endIndex": end},
                             "textStyle": {"weightedFontFamily": TNR, "fontSize": pt(10), "bold": False},
                             "fields": "weightedFontFamily,fontSize,bold"}},
        {"updateTextStyle": {"range": {"startIndex": s + 3, "endIndex": hdr_end - 1},
                             "textStyle": {"bold": True}, "fields": "bold"}},
        {"updateTableCellStyle": {
            "tableRange": {"tableCellLocation": {"tableStartLocation": {"index": s}, "rowIndex": 0, "columnIndex": 0},
                           "rowSpan": r, "columnSpan": c},
            "tableCellStyle": {k: pt(5) for k in ("paddingTop", "paddingBottom", "paddingLeft", "paddingRight")},
            "fields": "paddingTop,paddingBottom,paddingLeft,paddingRight"}},
    ]
    if any(sp for _, _, sp in italics):
        raise SystemExit("itálico em células não suportado")
    return reqs


def build(index, blocks):
    groups = []
    for b in blocks:
        if b["kind"] != "table" and groups and groups[-1][0]["kind"] == b["kind"] and b["kind"] == "body":
            groups[-1].append(b)
        else:
            groups.append([b])
    reqs = []
    for g in reversed(groups):
        reqs += table_requests(index, g[0]) if g[0]["kind"] == "table" else text_requests(index, g)
    return reqs


if __name__ == "__main__":
    idx, out = int(sys.argv[1]), sys.argv[2]
    blocks = []
    for path in sys.argv[3:]:
        blocks += parse(open(path, encoding="utf-8").read())
    reqs = build(idx, blocks)
    json.dump(reqs, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(len(blocks), "blocos;", len(reqs), "requisições")
