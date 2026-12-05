"""Consolida a coleta, gera tabelas (Markdown/CSV), figuras e as planilhas de avaliação manual.

Uso: .venv/bin/python corpus/analise.py artifacts/coleta artifacts/analise
"""

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from mimir_pipeline.reporting import load_run_results  # noqa: E402
from mimir_pipeline.study import consolidate, sample_inspection, sample_labels  # noqa: E402

LANG = {"java": "Java", "typescript": "TypeScript", "python": "Python"}


def experiments(root: Path) -> list[Path]:
    dirs = []
    for d in sorted(root.glob("exp-*")):
        try:
            if load_run_results(d):
                dirs.append(d)
        except ValueError:
            continue
    return dirs


def fmt(v, nd=1):
    if v is None or v == "":
        return "—"
    if isinstance(v, float):
        return f"{v:.{nd}f}".replace(".", ",")
    return str(v)


def main(root: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    dirs = experiments(root)
    summary = consolidate(dirs, out)
    runs = list(csv.DictReader((out / "runs.csv").open(encoding="utf-8")))
    md = []

    # Tabela: linha de base por projeto (repetição 1, condição A)
    md.append("## Linha de base (repetição 1)\n")
    md.append("| Projeto | Linguagem | Apontamentos | BLOCKER | CRITICAL | MAJOR | MINOR | INFO | Esforço (min) |")
    md.append("|---|---|---|---|---|---|---|---|---|")
    base_rows = {}
    for r in runs:
        if r["repetition"] == "1" and r["condition"] == "unfiltered" and r["initial_issues"]:
            base_rows[r["project"]] = r
    for p, r in sorted(base_rows.items(), key=lambda x: (x[1]["language"], x[0])):
        md.append(f"| {p} | {LANG.get(r['language'], r['language'])} | {r['initial_issues']} | "
                  + " | ".join(r[f"initial_{s}"] for s in ["blocker", "critical", "major", "minor", "info"])
                  + f" | {fmt(float(r['initial_effort_minutes']), 0)} |")

    # Tabela: execuções
    md.append("\n## Execuções\n")
    md.append("| Projeto | Rep. | Cond. | Situação | Parada | Inicial | Final | Resolvidos | Novos | Red. (%) | Tent. | Aceitas | Rejeitadas | Falha build/teste | Erro LLM | Filtrados | Classif. | Duração ativa (min) |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in sorted(runs, key=lambda x: (x["language"], x["project"], x["repetition"], x["condition"])):
        cond = "B" if r["condition"] == "filtered" else "A"
        dur = float(r["active_duration_seconds"]) / 60 if r["active_duration_seconds"] else None
        red = float(r["relative_reduction_pct"]) if r["relative_reduction_pct"] else None
        md.append(f"| {r['project']} | {r['repetition']} | {cond} | {r['status']} | {r['stop_reason']} | "
                  f"{r['initial_issues']} | {r['final_issues']} | {r['resolved_issues']} | {r['new_issues']} | "
                  f"{fmt(red)} | {r['fix_attempts']} | {r['accepted']} | {r['rejected']} | "
                  f"{r['validation_failures']} | {r['llm_errors']} | {r['filtered']} | {r['classify_calls']} | {fmt(dur)} |")

    # Descrição entre projetos
    md.append("\n## Diferenças pareadas entre projetos (B − A; média das repetições por projeto)\n")
    md.append("| Medida | n | Média A | Média B | Média dif. | DP dif. | Mediana dif. | Mín. | Máx. |")
    md.append("|---|---|---|---|---|---|---|---|---|")
    for metric, stats in summary["between_projects"].items():
        a, b, d = stats["A"], stats["B"], stats["diff"]
        md.append(f"| {metric} | {d['n']} | {fmt(a['mean'])} | {fmt(b['mean'])} | {fmt(d['mean'])} | "
                  f"{fmt(d['sd'])} | {fmt(d['median'])} | {fmt(d['min'])} | {fmt(d['max'])} |")
    md.append(f"\nPares excluídos: {json.dumps(summary['excluded_pairs'], ensure_ascii=False)}")
    md.append(f"\nMotivos de parada: {json.dumps(summary['stop_reasons'], ensure_ascii=False)}")

    # Decisões do filtro e regras
    filt = Counter()
    rules_a, rules_b = Counter(), Counter()
    status_by_rule = defaultdict(Counter)
    for d in dirs:
        for run in load_run_results(d):
            seen = set()
            for a in run.attempts:
                if run.condition == "filtered" and a.classification and a.issue.identity not in seen:
                    seen.add(a.issue.identity)
                    filt[(run.project, a.classification.label)] += 1
                if a.status != "filtered":
                    (rules_b if run.condition == "filtered" else rules_a)[a.issue.rule] += 1
                    status_by_rule[a.issue.rule][a.status] += 1
    md.append("\n## Decisões do filtro (primeira classificação por apontamento)\n")
    md.append("| Projeto | pertinent | false_positive | inconclusive |")
    md.append("|---|---|---|---|")
    for p in sorted({k[0] for k in filt}):
        md.append(f"| {p} | {filt[(p,'pertinent')]} | {filt[(p,'false_positive')]} | {filt[(p,'inconclusive')]} |")
    md.append("\n## Tentativas de correção por regra (todas as execuções)\n")
    md.append("| Regra | A | B | aceitas | rejeitadas | falha validação | erro LLM |")
    md.append("|---|---|---|---|---|---|---|")
    for rule in sorted(status_by_rule, key=lambda r: -(rules_a[r] + rules_b[r])):
        s = status_by_rule[rule]
        md.append(f"| {rule} | {rules_a[rule]} | {rules_b[rule]} | {s['accepted']} | {s['rejected']} | "
                  f"{s['validation_failed']} | {s['llm_error']} |")
    rejection_reasons = Counter()
    for d in dirs:
        for run in load_run_results(d):
            for a in run.attempts:
                if a.status in ("rejected", "validation_failed", "llm_error"):
                    reason = (a.reason or "").split(":")[0][:80]
                    rejection_reasons[(a.status, reason)] += 1
    md.append("\n## Motivos de tentativas não aceitas\n")
    for (st, reason), n in rejection_reasons.most_common():
        md.append(f"- {st}: {reason} — {n}")
    (out / "tabelas.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    # Figura: redução líquida por projeto (média das repetições), A vs B
    projects = list(csv.DictReader((out / "projects.csv").open(encoding="utf-8")))
    if projects:
        projects.sort(key=lambda r: (r["language"], r["project"]))
        names = [r["project"] for r in projects]
        a = [float(r["net_reduction_A"] or 0) for r in projects]
        b = [float(r["net_reduction_B"] or 0) for r in projects]
        x = range(len(names))
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.bar([i - 0.2 for i in x], a, width=0.4, label="A (sem filtragem)", color="#4C72B0")
        ax.bar([i + 0.2 for i in x], b, width=0.4, label="B (com filtragem)", color="#DD8452")
        ax.set_xticks(list(x))
        ax.set_xticklabels(names, rotation=30, ha="right")
        ax.set_ylabel("Redução líquida de apontamentos")
        ax.legend(frameon=False)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        fig.savefig(out / "fig_reducao.png", dpi=200)
        plt.close(fig)

    # Planilhas de avaliação manual (tamanhos do protocolo)
    rep1 = dirs
    if not (out / "classificacao_manual.csv").exists():
        n = sample_labels(rep1, out / "classificacao_manual.csv", out / "chave_classificacao_NAO_ABRIR.csv", 5, 2026)
        print("amostra de classificação:", n)
    n = sample_inspection(rep1, out / "inspecao_correcoes.csv", 3, 2026)
    print("amostra de inspeção:", n)
    print(json.dumps({k: summary[k] for k in ("runs", "pairs", "projects")}))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
