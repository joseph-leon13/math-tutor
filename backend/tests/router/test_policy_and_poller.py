"""Router policy (order, failover, away, sticky, recovery) and poller, on a fake clock."""

import asyncio

import pytest

from notebook_tutor.router import (
    BackendSpec,
    BackendStatus,
    HealthPoller,
    ProbeResult,
    RouterPolicy,
)
from notebook_tutor.router.specs import load_specs_from_yaml

SPARK = BackendSpec("spark", "Spark", "http://spark/v1", {"tutor": "q", "ocr": "q"})
DESKTOP = BackendSpec("desktop", "Desktop 5070", "http://desk/v1", {"tutor": "g", "ocr": "g"})


@pytest.fixture
def policy(clock) -> RouterPolicy:
    return RouterPolicy([SPARK, DESKTOP], clock=clock, down_after_seconds=10)


def both_online(policy, latency=40.0):
    policy.record_probe("spark", ok=True, latency_ms=latency)
    policy.record_probe("desktop", ok=True, latency_ms=90.0)


def test_nothing_is_active_before_any_probe(policy):
    assert policy.active_id() is None
    assert policy.status("spark") is BackendStatus.UNKNOWN


def test_first_backend_in_user_order_wins(policy):
    both_online(policy)
    assert policy.active_id() == "spark"


def test_reordering_changes_the_winner(policy):
    both_online(policy)
    policy.move("desktop", 0)
    assert policy.active_id() == "desktop"


def test_fails_over_only_after_down_after_seconds_of_silence(policy, clock):
    both_online(policy)
    clock.advance(9)
    policy.record_probe("desktop", ok=True)  # only the desktop keeps answering
    assert policy.active_id() == "spark"  # 9 s of silence is still within the budget
    clock.advance(2)
    policy.record_probe("desktop", ok=True)
    assert policy.status("spark") is BackendStatus.OFFLINE
    assert policy.active_id() == "desktop"


def test_a_single_failed_probe_does_not_mark_a_backend_down(policy):
    both_online(policy)
    policy.record_probe("spark", ok=False)
    assert policy.active_id() == "spark"


def test_never_answering_backend_becomes_offline_after_the_timeout(policy, clock):
    clock.advance(11)
    assert policy.status("spark") is BackendStatus.OFFLINE


def test_away_for_repair_excludes_and_stops_polling(policy):
    both_online(policy)
    policy.set_away_for_repair("spark", True)
    assert policy.status("spark") is BackendStatus.AWAY
    assert policy.active_id() == "desktop"
    assert policy.pollable_ids() == ["desktop"]


def test_leaving_repair_needs_a_fresh_probe_before_use(policy):
    both_online(policy)
    policy.set_away_for_repair("spark", True)
    policy.set_away_for_repair("spark", False)
    assert policy.status("spark") is BackendStatus.UNKNOWN
    assert policy.active_id() == "desktop"
    policy.record_probe("spark", ok=True)
    assert policy.active_id() == "spark"


def test_sticky_backend_is_kept_until_the_problem_completes(policy, clock):
    both_online(policy)
    policy.begin_problem()
    assert policy.active_id() == "spark"
    clock.advance(11)  # the Spark goes silent mid-problem
    policy.record_probe("desktop", ok=True)
    assert policy.active_id() == "desktop"
    policy.record_probe("spark", ok=True)  # the Spark recovers
    assert policy.active_id() == "desktop"  # ... but the problem stays where it is
    policy.problem_completed()
    assert policy.active_id() == "spark"


def test_sticky_backend_still_fails_over_when_it_dies(policy, clock):
    both_online(policy)
    policy.begin_problem()
    policy.move("desktop", 0)
    policy.begin_problem()
    assert policy.active_id() == "desktop"
    clock.advance(11)
    policy.record_probe("spark", ok=True)
    assert policy.active_id() == "spark"


def test_without_an_active_problem_recovery_switches_back_immediately(policy, clock):
    both_online(policy)
    clock.advance(11)
    policy.record_probe("desktop", ok=True)
    assert policy.active_id() == "desktop"
    policy.record_probe("spark", ok=True)
    assert policy.active_id() == "spark"


def test_request_failure_stops_trusting_the_backend_until_next_probe(policy):
    both_online(policy)
    policy.report_request_failure("spark")
    assert policy.active_id() == "desktop"
    policy.record_probe("spark", ok=True)
    assert policy.active_id() == "spark"


def test_unconfigured_backend_cannot_be_enabled_or_selected(clock):
    bare = BackendSpec("spark", "Spark", None, {})
    policy = RouterPolicy([bare, DESKTOP], clock=clock)
    assert policy.pollable_ids() == ["desktop"]
    with pytest.raises(ValueError, match="no base_url"):
        policy.set_enabled("spark", True)


def test_disabled_backend_is_skipped_and_not_polled(policy):
    both_online(policy)
    policy.set_enabled("spark", False)
    assert policy.active_id() == "desktop"
    assert policy.pollable_ids() == ["desktop"]


def test_move_rejects_out_of_range_positions(policy):
    with pytest.raises(ValueError):
        policy.move("spark", 5)


def test_duplicate_ids_are_rejected(clock):
    with pytest.raises(ValueError, match="unique"):
        RouterPolicy([SPARK, SPARK], clock=clock)


def test_snapshot_carries_latency_and_status(policy):
    both_online(policy, latency=42.0)
    snapshot = policy.snapshot()
    assert snapshot.active_id == "spark"
    assert [b.latency_ms for b in snapshot.backends] == [42.0, 90.0]


def test_poller_records_results_and_skips_away_backends(policy):
    probed: list[str] = []

    async def probe(spec: BackendSpec) -> ProbeResult:
        probed.append(spec.id)
        if spec.id == "desktop":
            raise RuntimeError("boom")  # a raising probe counts as no answer
        return ProbeResult(ok=True, latency_ms=12.0)

    poller = HealthPoller(policy, probe)
    asyncio.run(poller.poll_once())
    assert sorted(probed) == ["desktop", "spark"]
    assert policy.active_id() == "spark"
    assert policy.snapshot().backends[1].latency_ms is None

    probed.clear()
    policy.set_away_for_repair("spark", True)
    asyncio.run(poller.poll_once())
    assert probed == ["desktop"]


def test_poller_start_and_stop_are_clean(policy):
    async def scenario() -> int:
        calls = 0

        async def probe(spec: BackendSpec) -> ProbeResult:
            nonlocal calls
            calls += 1
            return ProbeResult(ok=True, latency_ms=1.0)

        poller = HealthPoller(policy, probe, interval_seconds=0.01)
        poller.start()
        await asyncio.sleep(0.05)
        await poller.stop()
        return calls

    assert asyncio.run(scenario()) >= 2


def test_yaml_specs_load_and_reject_bad_files(tmp_path):
    good = tmp_path / "backends.yaml"
    good.write_text(
        "backends:\n"
        "  - {id: spark, label: Spark, base_url: 'http://s:8000/v1', models: {tutor: a, ocr: b}}\n"
    )
    assert load_specs_from_yaml(good)[0].models == {"tutor": "a", "ocr": "b"}
    bad = tmp_path / "bad.yaml"
    bad.write_text("backends:\n  - {id: Spark!, label: x, models: {}}\n")
    with pytest.raises(ValueError, match="invalid backends file"):
        load_specs_from_yaml(bad)
    with pytest.raises(ValueError, match="invalid backends file"):
        load_specs_from_yaml(tmp_path / "missing.yaml")
