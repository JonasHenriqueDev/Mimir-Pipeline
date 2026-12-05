"""Gera o registro da busca e da triagem (CSV e XLSX) a partir dos dados brutos coletados.

Fontes: raw_<Linguagem>_<pagina>.json (API de busca do GitHub), trees/ (árvores dos
repositórios que passaram nos critérios de metadados) e ../triagem/resultados.tsv e
../triagem/decisoes.tsv (execução de build e testes / exclusões documentais).
"""

import csv
import json
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font

HERE = Path(__file__).parent
TRIAGEM = HERE.parent / "triagem"
DATA = (HERE / "data_busca.txt").read_text().strip()
QUERIES = {
    lang: f"is:public archived:false mirror:false language:{lang}"
    for lang in ("Java", "TypeScript", "Python")
}


def load_rows():
    rows = json.loads((HERE / "rows.json").read_text())
    triage = {}
    if (TRIAGEM / "resultados.tsv").exists():
        for line in (TRIAGEM / "resultados.tsv").read_text().splitlines():
            parts = line.split("\t")
            if len(parts) >= 7:
                triage[parts[0]] = parts
    decisions = {}
    if (TRIAGEM / "decisoes.tsv").exists():
        with (TRIAGEM / "decisoes.tsv").open(encoding="utf-8") as file:
            for row in csv.DictReader(file, delimiter="\t"):
                decisions[row["repo"]] = row
    return rows, triage, decisions


def main():
    rows, triage, decisions = load_rows()
    totals = {}
    for lang in QUERIES:
        totals[lang] = json.loads((HERE / f"raw_{lang}_1.json").read_text())["total_count"]
    out_rows = []
    for r in rows:
        stage = "metadados"
        reason = r.get("meta_exclusion") or ""
        if not reason:
            stage = "estrutura do repositório"
            reason = r.get("tree_exclusion") or ""
        decision = decisions.get(r["repo"], {})
        status = "excluído" if reason else "elegível, não executado (seleção já completa)"
        if not reason and decision:
            stage = "triagem por execução"
            status = decision["status"]
            reason = decision["motivo"]
        out_rows.append({
            "linguagem": r["lang"], "posicao": r["pos"], "repositorio": r["repo"],
            "url": f"https://github.com/{r['repo']}", "estrelas": r["stars"],
            "tamanho_kb": r["size_kb"], "licenca_spdx": r["license"] or "",
            "ultimo_push": r["pushed"], "arquivos_fonte": r.get("n_src", ""),
            "arquivos_teste": r.get("n_test", ""), "etapa": stage, "situacao": status,
            "motivo": reason, "commit": decision.get("commit", ""),
        })
    fields = list(out_rows[0])
    with (HERE / "registro_busca_triagem.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(out_rows)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Buscas"
    ws.append(["Linguagem", "String exata", "Ordenação", "Total informado pela API",
               "Resultados examinados", "Data/hora (UTC)", "Endpoint"])
    for lang, query in QUERIES.items():
        ws.append([lang, query, "stars, desc", totals[lang], 1000, DATA,
                   "GET /search/repositories (per_page=100, páginas 1–10)"])
    ws.append([])
    ws.append(["Observação", "A API de busca devolve no máximo 1.000 resultados por consulta; "
               "os totais variam com o índice e a data da coleta."])
    crit = wb.create_sheet("Critérios")
    crit.append(["Etapa", "Critério", "Justificativa"])
    for row in [
        ("Metadados", "Licença identificada (SPDX diferente de NOASSERTION)", "Seção 3.5: licença identificável"),
        ("Metadados", "Push a partir de 2024-12-05", "Versão recuperável e ferramentas atuais"),
        ("Metadados", "Tamanho do repositório ≤ 50 MB", "Viabilidade no ambiente disponível"),
        ("Estrutura", "Java: Maven na raiz, módulo único, sem AndroidManifest", "Construção reproduzível sem SDK Android"),
        ("Estrutura", "TypeScript: package.json e lockfile na raiz; até 3 package.json", "Instalação determinística"),
        ("Estrutura", "Python: pyproject.toml ou setup.py na raiz", "Instruções de instalação"),
        ("Estrutura", "≥ 3 arquivos de teste e ≥ 15 arquivos-fonte; ≤ 800 arquivos-fonte", "Verificações funcionais e viabilidade"),
        ("Execução", "Instalação com rede e build/testes sem rede em contêiner, ≤ 20 min", "Verificações funcionais executáveis"),
        ("Seleção", "Três primeiros aprovados por linguagem, na ordem da busca", "Amostra intencional fixada antes da coleta"),
    ]:
        crit.append(list(row))
    res = wb.create_sheet("Resultados")
    res.append(fields)
    for row in out_rows:
        res.append([row[k] for k in fields])
    tri = wb.create_sheet("Triagem por execução")
    tri.append(["Repositório", "Commit", "Imagem", "Setup", "Testes", "Setup (s)", "Testes (s)",
                "Situação", "Motivo"])
    for repo, parts in triage.items():
        d = decisions.get(repo, {})
        tri.append([repo, parts[1], parts[2], parts[3], parts[4], parts[5], parts[6],
                    d.get("status", ""), d.get("motivo", "")])
    for sheet in wb.worksheets:
        for cell in sheet[1]:
            cell.font = Font(bold=True)
        for column in sheet.columns:
            width = max(len(str(c.value or "")) for c in column[:200])
            sheet.column_dimensions[column[0].column_letter].width = min(max(10, width + 2), 70)
            for c in column:
                c.alignment = Alignment(wrap_text=False, vertical="top")
    wb.save(HERE / "registro_busca_triagem.xlsx")
    print(len(out_rows))


if __name__ == "__main__":
    main()
