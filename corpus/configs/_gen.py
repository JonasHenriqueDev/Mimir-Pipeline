"""Gera as configurações dos projetos do corpus a partir de parâmetros comuns fixados."""
import sys
import copy
from pathlib import Path

import yaml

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
    if pilot or reps == 1:
        Path(f"{name}.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))
        return
    # Uma repetição por experimento, para concluir a repetição 1 de todos antes da 2.
    for rep in range(1, reps + 1):
        cfg["experiment"]["repetitions"] = 1
        cfg["experiment"]["first_repetition"] = rep
        cfg["experiment"]["seed"] = COMMON["experiment"]["seed"] + rep
        Path(f"{name}-r{rep}.yaml").write_text(
            yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True))

PY_IMG = "python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016"
def PY_SETUP(*packages):
    return [["python", "-m", "venv", "/tmp/venv"],
            ["/tmp/venv/bin/pip", "install", "-q", "-e", *packages]]
PY_TEST = lambda *args: [["/tmp/venv/bin/python", "-m", "pytest", "-q", "-p", "no:cacheprovider", *args]]

NODE20 = "node:20-bookworm@sha256:8f693eaa7e0a8e71560c9a82b55fd54c2ae920a2ba5d2cde28bac7d1c01c9ba5"
NODE22 = "node:22-bookworm@sha256:452a97b71465cc1dfb61eddf8e5f3b6f156bab7de21f37d25d8a61eaccc24844"
TSC = [["node_modules/.bin/tsc", "--noEmit", "-p", "tsconfig.json"]]
PROTECT_EXTRA = ["**/__tests__/**", "**/__typetest__/**"]
OUT = "/home/jonas/Dev/Mimir-Pipeline/artifacts/coleta"
C2 = "/home/jonas/Dev/corpus2/"


def ts(name, repo, ref, src, edit, setup, test, tests_props, image=NODE22, build=TSC):
    from mimir_pipeline.config import ProjectConfig
    protected = ProjectConfig.model_fields["protected_globs"].default_factory() + PROTECT_EXTRA
    write(name, {"name": name, "repo": C2 + repo, "ref": ref, "language": "typescript",
                 "source_globs": edit, "allowed_edit_globs": edit, "protected_globs": protected,
                 "context_files": ["package.json", "tsconfig.json"],
                 "setup_commands": setup, "build_commands": build, "test_commands": test},
          image, {"sonar.sources": src, "sonar.exclusions": "**/node_modules/**", **tests_props}, OUT)


def py(name, repo, ref, src, setup, tests="tests"):
    write(name, {"name": name, "repo": C2 + repo, "ref": ref, "language": "python",
                 "source_globs": [f"{src}/**/*.py"], "allowed_edit_globs": [f"{src}/**/*.py"],
                 "context_files": ["pyproject.toml"], "setup_commands": setup,
                 "build_commands": [["/tmp/venv/bin/python", "-m", "compileall", "-q", src]],
                 "test_commands": PY_TEST()},
          PY_IMG, {"sonar.sources": src, "sonar.tests": tests, "sonar.python.version": "3.12"}, OUT)


MVN8 = "maven:3.9-eclipse-temurin-8@sha256:0f402712b7a469189cfea5ec69cdcadcb32b22aaf1ea62777ab925c3d8470175"
MVN11 = "maven:3.9-eclipse-temurin-11@sha256:7bb84a451705605a47d24eb844d4d9ab03e33e131a507db76aafe25db3907f64"
MVN = ["mvn", "-B", "-Dmaven.repo.local=/cache/m2"]


def java(name, repo, ref, image, source_level):
    write(name, {"name": name, "repo": C2 + repo, "ref": ref, "language": "java",
                 "source_globs": ["src/main/java/**/*.java"],
                 "allowed_edit_globs": ["src/main/java/**/*.java"],
                 "context_files": ["pom.xml"],
                 "setup_commands": [[*MVN, "-q", "dependency:copy-dependencies",
                                     "-DoutputDirectory=target/sonar-libraries"]],
                 "build_commands": [[*MVN, "-o", "-q", "test-compile"]],
                 "test_commands": [[*MVN, "-o", "test"]]},
          image, {"sonar.sources": "src/main/java", "sonar.tests": "src/test/java",
                  "sonar.java.binaries": "target/classes",
                  "sonar.java.test.binaries": "target/test-classes",
                  "sonar.java.libraries": "target/sonar-libraries/*.jar",
                  "sonar.java.test.libraries": "target/sonar-libraries/*.jar",
                  "sonar.java.source": source_level}, OUT)


def main_corpus():
    java("justauth", "justauth__JustAuth", "694bbf1b010d93404e3bfb4824d90e9ddfaebebb", MVN8, "8")
    java("pagehelper", "pagehelper-org__Mybatis-PageHelper",
         "319fc366e2d930bcb048a5c71967b34a2788a79e", MVN8, "8")
    java("jsoup", "jhy__jsoup", "d90d57521d931db7bf7ee464a4c0a1a9293db088", MVN11, "8")
    PNPM = ["corepack", "pnpm"]
    ts("nextchat", "ChatGPTNextWeb__NextChat", "1d3dc331512929a4b1d3e82354e72acce33b5c7a", "app",
       ["app/**/*.ts", "app/**/*.tsx"], [["yarn", "install", "--frozen-lockfile"]],
       [["yarn", "test:ci"]], {"sonar.tests": "test"}, NODE20)
    ts("zustand", "pmndrs__zustand", "e76346b36c1e29e4de747996748fda3b22cda6d9", "src",
       ["src/**/*.ts", "src/**/*.tsx"], [[*PNPM, "install", "--frozen-lockfile"]],
       [[*PNPM, "exec", "vitest", "run"]], {"sonar.tests": "tests"})
    tests_glob = "src/**/*.test.ts,src/**/*.test.tsx"
    ts("lossless-cut", "mifi__lossless-cut", "a30b05393768002f52a14b02fa8da374471c25a0", "src",
       ["src/**/*.ts", "src/**/*.tsx"], [["corepack", "yarn", "install", "--immutable"]],
       [["corepack", "yarn", "vitest", "run"]],
       {"sonar.tests": "src", "sonar.test.inclusions": tests_glob,
        "sonar.exclusions": "**/node_modules/**," + tests_glob},
       build=[["corepack", "yarn", "tsc"]])
    py("agent-reach", "Panniantong__Agent-Reach", "8d9ecc1f5521fe7d223cde782aaa4005695e2671",
       "agent_reach", PY_SETUP(".[dev]"))
    py("hackingtool", "Z4nzu__hackingtool", "c3a858990f1f772e5c59f10c51f1a7aeb888ef23",
       "src/hackingtool", PY_SETUP(".", "pytest"))
    py("flask", "pallets__flask", "49943b5a94413a530761350f04e896f76e8d620e", "src/flask",
       PY_SETUP(".", "pytest", "asgiref", "python-dotenv"))


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "corpus":
    main_corpus()
elif __name__ == "__main__":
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
