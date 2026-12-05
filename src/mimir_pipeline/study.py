"""Consolidação entre projetos e amostras para classificação manual e inspeção técnica.

Nada aqui produz rótulos: as planilhas geradas são preenchidas pelo pesquisador. As amostras
são sorteadas com semente e tamanhos definidos antes do exame dos resultados (protocolo).
"""

import csv
import json
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .models import RunResult
from .reporting import load_run_results, summarize_run

SEVERITIES = ["BLOCKER", "CRITICAL", "MAJOR", "MINOR", "INFO"]
PAIR_METRICS = [
    "initial_issues",
    "final_issues",
    "resolved_issues",
    "new_issues",
    "net_reduction",
    "relative_reduction_pct",
    "initial_effort_minutes",
    "final_effort_minutes",
    "effort_reduction_minutes",
    "fix_attempts",
    "accepted",
    "rejected",
    "validation_failures",
    "llm_errors",
    "filtered",
    "llm_calls",
    "propose_calls",
    "classify_calls",
    "total_tokens",
    "active_duration_seconds",
]


def _write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    key: json.dumps(value, ensure_ascii=False)
                    if isinstance(value, (dict, list))
                    else value
                    for key, value in row.items()
                }
            )


def _language(experiment_dir: Path) -> str:
    try:
        manifest = json.loads((experiment_dir / "experiment.json").read_text(encoding="utf-8"))
        return manifest["config"]["project"]["language"]
    except (OSError, KeyError, ValueError):
        return ""


def run_row(run: RunResult, language: str) -> dict[str, Any]:
    row = summarize_run(run)
    usage = run.llm_usage or {}
    by_action = usage.get("calls_by_action") or {}
    initial, final = row["initial_issues"], row["final_issues"]
    row["language"] = language
    row["relative_reduction_pct"] = (
        100 * (initial - final) / initial if initial and final is not None else None
    )
    row["effort_reduction_minutes"] = (
        row["initial_effort_minutes"] - row["final_effort_minutes"]
        if row["initial_effort_minutes"] is not None and row["final_effort_minutes"] is not None
        else None
    )
    row["fix_attempts"] = row["attempts"] - row["filtered"]
    row["propose_calls"] = by_action.get("propose")
    row["classify_calls"] = by_action.get("classify", 0)
    paused = usage.get("paused_seconds") or 0
    row["paused_seconds"] = paused
    row["active_duration_seconds"] = (
        row["duration_seconds"] - paused if row["duration_seconds"] is not None else None
    )
    row["served_models"] = usage.get("served_models") or usage.get("model")
    for severity in SEVERITIES:
        row[f"initial_{severity.lower()}"] = row["initial_severity"].get(severity, 0)
        row[f"final_{severity.lower()}"] = row["final_severity"].get(severity, 0)
    # Novos apontamentos e regressões observados nas tentativas (inclusive rejeitadas).
    row["attempts_with_new_issues"] = sum(
        1 for a in run.attempts if a.reason and "novos apontamentos" in a.reason
    )
    row["attempts_build_failed"] = sum(
        1 for a in run.attempts if a.status == "validation_failed" and (a.reason or "").startswith("build")
    )
    row["attempts_tests_failed"] = sum(
        1 for a in run.attempts if a.status == "validation_failed" and (a.reason or "").startswith("test")
    )
    return row


def _describe(values: list[float]) -> dict[str, Any]:
    values = [v for v in values if v is not None]
    if not values:
        return {"n": 0, "mean": None, "sd": None, "median": None, "min": None, "max": None}
    return {
        "n": len(values),
        "mean": statistics.fmean(values),
        "sd": statistics.stdev(values) if len(values) > 1 else None,
        "median": statistics.median(values),
        "min": min(values),
        "max": max(values),
    }


def consolidate(experiment_dirs: list[Path], output_dir: Path) -> dict[str, Any]:
    """Tabelas por execução e por par (B − A), com estatística descritiva entre projetos."""
    output_dir = Path(output_dir)
    runs: list[dict[str, Any]] = []
    for directory in experiment_dirs:
        language = _language(Path(directory))
        for run in load_run_results(Path(directory)):
            if run.simulated:
                continue
            runs.append(run_row(run, language))
    run_fields = [
        "experiment_id", "project", "language", "condition", "repetition", "base_commit",
        "status", "stop_reason", "initial_issues", "final_issues", "resolved_issues",
        "new_issues", "net_reduction", "relative_reduction_pct", "initial_effort_minutes",
        "final_effort_minutes", "effort_reduction_minutes", "attempts", "fix_attempts",
        "accepted", "rejected", "filtered", "validation_failures", "attempts_build_failed",
        "attempts_tests_failed", "attempts_with_new_issues", "llm_errors",
        "infrastructure_errors", "llm_calls", "propose_calls", "classify_calls",
        "input_tokens", "output_tokens", "total_tokens", "duration_seconds",
        "paused_seconds", "active_duration_seconds", "served_models",
        *[f"initial_{s.lower()}" for s in SEVERITIES],
        *[f"final_{s.lower()}" for s in SEVERITIES],
    ]
    _write_csv(output_dir / "runs.csv", runs, run_fields)

    groups: dict[tuple, dict[str, dict]] = defaultdict(dict)
    for row in runs:
        groups[(row["project"], row["language"], row["repetition"], row["base_commit"])][
            row["condition"]
        ] = row
    pairs, excluded = [], []
    for (project, language, repetition, commit), arms in sorted(groups.items()):
        a, b = arms.get("unfiltered"), arms.get("filtered")
        reason = None
        if a is None or b is None:
            reason = "condição ausente"
        elif a["status"] != "completed" or b["status"] != "completed":
            reason = f"execução não concluída (A={a['status']}, B={b['status']})"
        elif a["initial_issues"] != b["initial_issues"]:
            reason = "linha de base divergente entre condições"
        if reason:
            excluded.append(
                {"project": project, "repetition": repetition, "reason": reason}
            )
            continue
        pair = {"project": project, "language": language, "repetition": repetition,
                "base_commit": commit, "stop_reason_A": a["stop_reason"],
                "stop_reason_B": b["stop_reason"]}
        for metric in PAIR_METRICS:
            va, vb = a.get(metric), b.get(metric)
            pair[f"{metric}_A"], pair[f"{metric}_B"] = va, vb
            pair[f"{metric}_diff"] = vb - va if va is not None and vb is not None else None
        pairs.append(pair)
    pair_fields = ["project", "language", "repetition", "base_commit", "stop_reason_A",
                   "stop_reason_B"] + [
        f"{m}_{s}" for m in PAIR_METRICS for s in ("A", "B", "diff")
    ]
    _write_csv(output_dir / "pairs.csv", pairs, pair_fields)

    # Agregação por projeto (média das repetições) antes da descrição entre projetos,
    # para não tratar repetições do mesmo projeto como amostras independentes.
    by_project: dict[str, list[dict]] = defaultdict(list)
    for pair in pairs:
        by_project[pair["project"]].append(pair)
    project_rows = []
    for project, items in sorted(by_project.items()):
        row = {"project": project, "language": items[0]["language"], "repetitions": len(items)}
        for metric in PAIR_METRICS:
            for side in ("A", "B", "diff"):
                values = [i[f"{metric}_{side}"] for i in items if i[f"{metric}_{side}"] is not None]
                row[f"{metric}_{side}"] = statistics.fmean(values) if values else None
        project_rows.append(row)
    _write_csv(output_dir / "projects.csv", project_rows,
               ["project", "language", "repetitions"] + pair_fields[6:])
    summary = {
        "runs": len(runs),
        "pairs": len(pairs),
        "projects": len(project_rows),
        "excluded_pairs": excluded,
        "stop_reasons": {
            cond: dict(Counter(r["stop_reason"] for r in runs if r["condition"] == cond))
            for cond in ("unfiltered", "filtered")
        },
        "between_projects": {
            metric: {side: _describe([p[f"{metric}_{side}"] for p in project_rows])
                     for side in ("A", "B", "diff")}
            for metric in PAIR_METRICS
        },
        "by_language": {
            language: {
                metric: _describe([p[f"{metric}_diff"] for p in project_rows
                                   if p["language"] == language])
                for metric in ("net_reduction", "relative_reduction_pct", "new_issues",
                               "validation_failures", "fix_attempts", "accepted")
            }
            for language in sorted({p["language"] for p in project_rows})
        },
    }
    (output_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return summary


def _first_classifications(run: RunResult) -> dict[str, Any]:
    seen = {}
    for attempt in run.attempts:
        if attempt.classification and attempt.issue.identity not in seen:
            seen[attempt.issue.identity] = (attempt.issue, attempt.classification)
    return seen


def _snippet(repo: Path, path: str, line: int, radius: int = 6) -> str:
    try:
        lines = (repo / path).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    start, end = max(1, line - radius), min(len(lines), line + radius)
    return "\n".join(f"{n:>5}{'>' if n == line else ' '} {lines[n - 1]}" for n in range(start, end + 1))


def sample_labels(
    experiment_dirs: list[Path], output_csv: Path, key_csv: Path,
    per_group: int, seed: int,
) -> int:
    """Amostra cega para classificação manual: por projeto e repetição 1, até `per_group`
    apontamentos descartados pelo filtro e `per_group` mantidos (pertinentes/inconclusivos).
    A planilha não mostra a decisão do filtro; a chave fica em arquivo separado."""
    rng = random.Random(seed)
    rows, keys = [], []
    for directory in experiment_dirs:
        directory = Path(directory)
        language = _language(directory)
        runs = [r for r in load_run_results(directory) if r.condition == "filtered"]
        runs.sort(key=lambda r: r.repetition)
        if not runs:
            continue
        run = runs[0]
        manifest = json.loads((directory / "experiment.json").read_text(encoding="utf-8"))
        source = Path(manifest["source"])
        commit = manifest["base_commit"]
        observed = _first_classifications(run)
        discarded = sorted(i for i, (_, c) in observed.items() if c.label == "false_positive")
        kept = sorted(i for i, (_, c) in observed.items() if c.label != "false_positive")
        chosen = rng.sample(discarded, min(per_group, len(discarded))) + rng.sample(
            kept, min(per_group, len(kept))
        )
        rng.shuffle(chosen)
        import subprocess

        for identity in chosen:
            issue, classification = observed[identity]
            content = subprocess.run(
                ["git", "-C", str(source), "show", f"{commit}:{issue.path}"],
                capture_output=True, text=True,
            ).stdout.splitlines()
            start, end = max(1, issue.line - 6), min(len(content), issue.line + 6)
            snippet = "\n".join(
                f"{n:>5}{'>' if n == issue.line else ' '} {content[n - 1]}"
                for n in range(start, end + 1)
            )
            sample_id = f"L{len(rows) + 1:03d}"
            rows.append({
                "sample_id": sample_id, "project": run.project, "language": language,
                "commit": commit, "issue_identity": identity, "rule": issue.rule,
                "severity": issue.severity, "path": issue.path, "line": issue.line,
                "message": issue.message, "code_excerpt": snippet,
                "manual_label": "", "evidence": "", "notes": "",
            })
            stratum = "discarded" if classification.label == "false_positive" else "kept"
            keys.append({"sample_id": sample_id, "experiment_id": run.experiment_id,
                         "project": run.project, "issue_identity": identity,
                         "filter_label": classification.label, "stratum": stratum,
                         "stratum_population": len(discarded if stratum == "discarded" else kept)})
    _write_csv(Path(output_csv), rows, list(rows[0]) if rows else ["sample_id"])
    _write_csv(Path(key_csv), keys, list(keys[0]) if keys else ["sample_id"])
    return len(rows)


def sample_inspection(
    experiment_dirs: list[Path], output_csv: Path, per_project: int, seed: int
) -> int:
    """Amostra estratificada (projeto × condição) de propostas com diff, para inspeção."""
    rng = random.Random(seed)
    rows = []
    for directory in experiment_dirs:
        directory = Path(directory)
        language = _language(directory)
        for run in sorted(load_run_results(directory), key=lambda r: (r.repetition, r.condition)):
            if run.repetition != 1:
                continue
            candidates = [a for a in run.attempts if a.proposal is not None]
            # Estratifica por regra: no máximo uma proposta por regra antes de repetir regras.
            by_rule: dict[str, list] = defaultdict(list)
            for attempt in candidates:
                by_rule[attempt.issue.rule].append(attempt)
            for items in by_rule.values():
                rng.shuffle(items)
            order = []
            while any(by_rule.values()) and len(order) < per_project:
                for rule in sorted(by_rule):
                    if by_rule[rule] and len(order) < per_project:
                        order.append(by_rule[rule].pop())
            for attempt in order:
                diff_path = Path(attempt.artifact_dir) / "patch.diff"
                diff = diff_path.read_text(encoding="utf-8") if diff_path.is_file() else ""
                rows.append({
                    "sample_id": f"I{len(rows) + 1:03d}", "project": run.project,
                    "language": language, "condition": "B" if run.condition == "filtered" else "A",
                    "attempt": attempt.index, "status": attempt.status, "rule": attempt.issue.rule,
                    "severity": attempt.issue.severity, "path": attempt.issue.path,
                    "line": attempt.issue.line, "message": attempt.issue.message,
                    "explanation": attempt.proposal.explanation,
                    "expected_effect": attempt.proposal.expected_effect,
                    "risks": "; ".join(attempt.proposal.risks), "diff": diff[:6000],
                    "attends_issue": "", "changes_beyond_needed": "",
                    "explanation_matches_diff": "", "category": "", "notes": "",
                })
    _write_csv(Path(output_csv), rows, list(rows[0]) if rows else ["sample_id"])
    return len(rows)


def evaluate_sample(labels_csv: Path, key_csv: Path) -> dict[str, Any]:
    """Métricas do filtro na amostra rotulada. Como a amostra é estratificada (descartados ×
    mantidos), taxas que misturam estratos são ponderadas pela população de cada estrato."""
    with Path(key_csv).open(encoding="utf-8") as file:
        keys = {row["sample_id"]: row for row in csv.DictReader(file)}
    with Path(labels_csv).open(encoding="utf-8-sig") as file:
        labels = {row["sample_id"]: (row.get("manual_label") or "").strip()
                  for row in csv.DictReader(file)}
    counts: Counter = Counter()
    weights: dict[tuple, float] = {}
    sampled: Counter = Counter()
    for sample_id, key in keys.items():
        sampled[(key["project"], key["stratum"])] += 1
    for sample_id, key in keys.items():
        group = (key["project"], key["stratum"])
        weights[group] = int(key["stratum_population"]) / sampled[group]
    weighted: Counter = Counter()
    for sample_id, key in keys.items():
        label = labels.get(sample_id, "")
        counts[(key["stratum"], label or "unlabeled")] += 1
        if label in ("pertinent", "false_positive"):
            weighted[(key["stratum"], label)] += weights[(key["project"], key["stratum"])]

    def ratio(a, b):
        return a / b if b else None

    fp_total = weighted[("discarded", "false_positive")] + weighted[("kept", "false_positive")]
    pert_total = weighted[("discarded", "pertinent")] + weighted[("kept", "pertinent")]
    return {
        "counts": {f"{st}|{lab}": n for (st, lab), n in sorted(counts.items())},
        "discard_precision": ratio(
            counts[("discarded", "false_positive")],
            counts[("discarded", "false_positive")] + counts[("discarded", "pertinent")],
        ),
        "fp_recall_weighted": ratio(weighted[("discarded", "false_positive")], fp_total),
        "pertinent_discard_rate_weighted": ratio(weighted[("discarded", "pertinent")], pert_total),
        "note": "Rótulos inconclusive e vazios ficam fora dos denominadores binários.",
    }
