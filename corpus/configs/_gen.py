"""Gera as configurações dos projetos do corpus a partir de parâmetros comuns fixados."""
import sys, yaml, copy
from pathlib import Path

COMMON = {
    "runner": {"mode": "docker", "timeout_seconds": 1200, "setup_network": "bridge",
               "network": "none", "memory": "4g", "cpus": 4, "user": "host",
               "cache_dir": "/home/jonas/Dev/cache", "extra_args": ["--security-opt", "label=disable"]},
    "sonar": {"backend": "sonar", "url": "http://localhost:9000", "scanner_url": "http://sonarqube:9000",
              "token_env": "SONAR_TOKEN", "mode": "standard", "timeout_seconds": 900,
              "scanner_command": ["docker", "run", "--rm", "--security-opt", "label=disable",
                                  "--user", "1000:1000", "--network", "mimir-pipeline-network",
                                  "--env", "SONAR_TOKEN", "--volume", "{repo}:/usr/src",
                                  "sonarsource/sonar-scanner-cli:12.2.0.4256_8.1.0@sha256:a3f4215076706c95a17a68c19322ee916e40a3acd081a8c1a1e839e0194afa57"]},
    "llm": {"provider": "claude_cli", "model": "claude-sonnet-5-5", "cli_command": ["claude"],
            "max_calls": 12, "max_classify_calls": 60, "retries": 1, "timeout_seconds": 600,
            "max_output_tokens": 8192, "max_context_chars": 40000,
            "max_pause_seconds": 86400, "pause_step_seconds": 600},
    "experiment": {"max_iterations": 3, "max_attempts": 8, "max_attempts_per_issue": 2,
                   "max_seconds": 172800, "max_patch_chars": 20000, "max_files_per_patch": 3,
                   "repetitions": 2, "seed": 20261205, "reject_new_issues": True},
}

def write(name, project, image, sonar_props, out_dir, reps=2, pilot=False):
    cfg = copy.deepcopy(COMMON)
    cfg["project"] = project
    cfg["runner"]["image"] = image
    cfg["sonar"]["properties"] = {"sonar.sourceEncoding": "UTF-8", "sonar.scm.disabled": "true", **sonar_props}
    cfg["experiment"]["repetitions"] = reps
    cfg["output_dir"] = out_dir
    Path(f"{name}.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))

PY_IMG = "python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016"
PY_SETUP = lambda extra: [["python", "-m", "venv", "/tmp/venv"],
                          ["/tmp/venv/bin/pip", "install", "-q", "-e", extra]]
PY_TEST = lambda *args: [["/tmp/venv/bin/python", "-m", "pytest", "-q", "-p", "no:cacheprovider", *args]]

if __name__ == "__main__":
    write("piloto-agent-reach", {
        "name": "piloto-agent-reach", "repo": "/home/jonas/Dev/corpus2/Panniantong__Agent-Reach",
        "ref": "8d9ecc1f5521fe7d223cde782aaa4005695e2671", "language": "python",
        "source_globs": ["agent_reach/**/*.py"], "allowed_edit_globs": ["agent_reach/**/*.py"],
        "context_files": ["pyproject.toml"],
        "setup_commands": PY_SETUP(".[dev]"),
        "build_commands": [["/tmp/venv/bin/python", "-m", "compileall", "-q", "agent_reach"]],
        "test_commands": PY_TEST(),
    }, PY_IMG, {"sonar.sources": "agent_reach", "sonar.tests": "tests", "sonar.python.version": "3.12"},
       "/home/jonas/Dev/Mimir-Pipeline/artifacts/piloto", reps=1)
