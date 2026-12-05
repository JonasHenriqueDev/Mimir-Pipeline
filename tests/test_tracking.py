import pytest

from mimir_pipeline.models import Issue, Snapshot
from mimir_pipeline.tracking import IssueTracker


def issue(key, line=1, **changes):
    values = dict(
        key=key,
        rule="python:rule",
        path="source.py",
        line=line,
        message="unused",
        anchor="unused = 1",
    )
    return Issue(**(values | changes))


def test_identical_lines_in_different_locations_are_independent():
    tracker = IssueTracker()
    baseline = tracker.register(Snapshot(issues=[issue("a", 4), issue("b", 12)]))
    first, second = baseline.issues
    assert first.identity != second.identity
    after = tracker.register(Snapshot(issues=[issue("b", 10)]))
    assert after.issues[0].identity == second.identity


def test_baseline_identity_is_shared_across_different_sonar_projects():
    left = IssueTracker().register(Snapshot(issues=[issue("random-left-key", 4)]))
    right = IssueTracker().register(Snapshot(issues=[issue("random-right-key", 4)]))
    assert left.issues[0].identity == right.issues[0].identity


def test_changed_anchor_does_not_erase_an_unresolved_diagnostic():
    tracker = IssueTracker()
    baseline = tracker.register(Snapshot(issues=[issue("a")]))
    after = tracker.register(Snapshot(issues=[issue("a", anchor="unused = 2")]))
    assert baseline.issues[0].identity == after.issues[0].identity


def test_new_key_at_identical_location_keeps_identity_and_is_not_a_repair():
    # Chave nova para o mesmo diagnóstico (regra, arquivo, mensagem, trecho): a identidade
    # é mantida, logo o alvo não é creditado como resolvido nem contado como novo.
    tracker = IssueTracker()
    baseline = tracker.register(Snapshot(issues=[issue("a")]))
    after = tracker.register(Snapshot(issues=[issue("new-key")]))
    assert baseline.issues[0].identity == after.issues[0].identity


def test_reopened_diagnostic_restores_original_identity():
    tracker = IssueTracker()
    baseline = tracker.register(Snapshot(issues=[issue("a")]))
    tracker.register(Snapshot(issues=[]))
    restored = tracker.register(Snapshot(issues=[issue("a")]))
    assert restored.issues[0].identity == baseline.issues[0].identity


def test_same_line_different_messages_are_independent():
    snapshot = IssueTracker().register(
        Snapshot(issues=[issue("a"), issue("b", message="different")])
    )
    assert snapshot.issues[0].identity != snapshot.issues[1].identity


def test_duplicate_server_keys_rejected():
    with pytest.raises(ValueError, match="duplicadas"):
        IssueTracker().register(Snapshot(issues=[issue("a"), issue("a")]))


def test_rekeyed_unchanged_issue_keeps_identity_after_line_shift():
    from mimir_pipeline.models import Issue, Snapshot
    from mimir_pipeline.tracking import IssueTracker

    def issue(key, line):
        return Issue(key=key, rule="r", path="a.py", line=line, message="m", anchor="x = 1")

    tracker = IssueTracker()
    base = tracker.register(Snapshot(issues=[issue("k1", 10)]))
    rekeyed = tracker.register(Snapshot(issues=[issue("k2", 12)]))
    assert rekeyed.issues[0].tracking_id == base.issues[0].tracking_id
    both = tracker.register(Snapshot(issues=[issue("k2", 12), issue("k3", 20)]))
    assert both.issues[1].tracking_id.startswith("new:")


def test_reused_server_key_for_other_literal_on_same_line_is_not_trusted():
    tracker = IssueTracker()
    base = tracker.register(
        Snapshot(issues=[issue("k1", 5, message='literal "a" 4 times'),
                         issue("k2", 5, message='literal "b" 3 times')])
    )
    ids = {i.message: i.identity for i in base.issues}
    # O servidor troca as chaves entre os dois apontamentos da linha.
    after = tracker.register(
        Snapshot(issues=[issue("k2", 5, message='literal "a" 4 times'),
                         issue("k9", 5, message='literal "b" 3 times')])
    )
    assert {i.message: i.identity for i in after.issues} == ids


def test_count_in_message_does_not_create_new_identity():
    tracker = IssueTracker()
    base = tracker.register(Snapshot(issues=[issue("k1", 5, message='literal "a" 4 times')]))
    after = tracker.register(Snapshot(issues=[issue("k7", 6, message='literal "a" 3 times')]))
    assert after.issues[0].identity == base.issues[0].identity
