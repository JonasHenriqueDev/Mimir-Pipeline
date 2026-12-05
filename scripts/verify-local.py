"""Verifica Scanner real e classificacao local numa fixture, fora da amostra do TCC."""

import json
import os
import time
from pathlib import Path

from mimir_pipeline.config import load_config
from mimir_pipeline.context import build_context
from mimir_pipeline.llm import StructuredLLM
from mimir_pipeline.sonar import SonarAnalyzer

root = Path(__file__).resolve().parents[1]
for line in (root / ".env").read_text(encoding="utf-8").splitlines():
    key, separator, value = line.partition("=")
    if separator and key in {"SONAR_TOKEN", "OLLAMA_API_KEY"}:
        os.environ[key] = value

config = load_config(root / "configs/local-validation.yaml")
output = root / "artifacts/local-validation" / time.strftime("check-%Y%m%d-%H%M%S")
output.mkdir(parents=True)
repo = Path(config.project.repo)
analyzer = SonarAnalyzer(config.sonar, config.project, "mimir-installation-check")
try:
    snapshot = analyzer.analyze(repo, output / "sonar")
finally:
    analyzer.close()
print(f"Scanner real: {len(snapshot.issues)} apontamento(s).", flush=True)
if not snapshot.issues:
    raise SystemExit("A fixture nao produziu apontamentos; classificacao nao verificada.")

llm = StructuredLLM(config.llm, output / "llm")
rows = []
try:
    for issue in snapshot.issues[:3]:
        context = build_context(repo, issue, config.project, config.llm.max_context_chars)
        started = time.monotonic()
        classification = llm.classify(issue, context)
        elapsed = time.monotonic() - started
        rows.append({"issue": issue.model_dump(), "classification": classification.model_dump(), "seconds": elapsed})
        print(f"{issue.rule}: {classification.label}, {elapsed:.1f}s", flush=True)
    result = {"purpose": "installation_check_not_research_result", "model": config.llm.model, "classifications": rows, "usage": llm.usage}
    (output / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
finally:
    llm.close()
print(f"Evidencias: {output}", flush=True)
