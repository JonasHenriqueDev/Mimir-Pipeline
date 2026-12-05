"""Cross-arm baseline identities and stable per-run occurrence tracking."""

import hashlib
import json
import re
from collections import Counter

from .models import Issue, Snapshot


def normalized_message(message: str) -> str:
    """Contagens embutidas na mensagem (ex.: "duplicado 4 vezes") variam com outras edições."""
    return re.sub(r"\d+", "#", message)


class IssueTracker:
    """Identidade de cada ocorrência ao longo de uma execução.

    O piloto mostrou que as chaves do SonarQube não são estáveis quando várias análises são
    enviadas ao mesmo projeto (tentativas rejeitadas incluídas): apontamentos inalterados
    reaparecem com chave nova e uma chave antiga pode ser reaproveitada para outro apontamento
    da mesma linha. Por isso a chave só é aceita quando regra, arquivo e mensagem normalizada
    coincidem com a identidade registrada. Sem chave válida, procura-se uma identidade ausente
    do snapshot com a mesma regra, arquivo e mensagem normalizada (primeiro com o mesmo trecho
    de código, depois a de linha mais próxima). Sem correspondência, o apontamento é novo.
    Reaproveitar uma identidade nunca credita uma correção: o alvo continua contado.
    """

    def __init__(self):
        self.identities: dict[str, str] = {}  # chave do servidor -> identidade
        self.info: dict[str, dict] = {}  # identidade -> regra, arquivo, mensagem, trecho, linha
        self.baseline_registered = False
        self.sequence = 0

    def _compatible(self, identity: str, issue: Issue) -> bool:
        info = self.info[identity]
        return (info["rule"], info["path"], info["message"]) == (
            issue.rule,
            issue.path,
            normalized_message(issue.message),
        )

    def _remember(self, identity: str, issue: Issue) -> None:
        issue.tracking_id = identity
        self.identities[issue.key] = identity
        self.info[identity] = {
            "rule": issue.rule,
            "path": issue.path,
            "message": normalized_message(issue.message),
            "anchor": issue.anchor,
            "line": issue.line,
        }

    def register(self, snapshot: Snapshot) -> Snapshot:
        keys = [issue.key for issue in snapshot.issues]
        if len(keys) != len(set(keys)):
            raise ValueError("Snapshot contém chaves de apontamento duplicadas")
        ordered = sorted(
            snapshot.issues,
            key=lambda item: (item.rule, item.path, item.line, item.message, item.anchor, item.key),
        )
        assigned: set[str] = set()
        pending: list[Issue] = []
        for issue in ordered:
            identity = self.identities.get(issue.key)
            if identity is not None and identity not in assigned and self._compatible(identity, issue):
                self._remember(identity, issue)
                assigned.add(identity)
            else:
                pending.append(issue)
        unmatched: list[Issue] = []
        for exact_anchor in (True, False):
            unmatched = []
            for issue in pending:
                candidates = [
                    identity
                    for identity, info in self.info.items()
                    if identity not in assigned
                    and self._compatible(identity, issue)
                    and (not exact_anchor or info["anchor"] == issue.anchor)
                ]
                if candidates:
                    identity = min(
                        candidates, key=lambda i: (abs(self.info[i]["line"] - issue.line), i)
                    )
                    self._remember(identity, issue)
                    assigned.add(identity)
                else:
                    unmatched.append(issue)
            pending = unmatched
        occurrences: Counter = Counter()
        for issue in pending:
            signature = (issue.rule, issue.path, issue.line, issue.message, issue.anchor)
            occurrence = occurrences[signature]
            occurrences[signature] += 1
            payload = json.dumps([*signature, occurrence], ensure_ascii=False)
            digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]
            if not self.baseline_registered:
                identity = f"baseline:{digest}"
            else:
                self.sequence += 1
                identity = f"new:{self.sequence}:{digest}"
            self._remember(identity, issue)
            assigned.add(identity)
        self.baseline_registered = True
        return snapshot
