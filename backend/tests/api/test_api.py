"""HTTP contract: health shape, /check, /backends, error envelope, static frontend."""

import pytest
from fastapi.testclient import TestClient

from notebook_tutor.container import create_app
from notebook_tutor.router import ModelRole
from notebook_tutor.runner import InlineRunner


def check_body(kind="differentiate", expression="x^2 e^{3x}", steps=("2xe^{3x}+3x^2e^{3x}",)):
    return {
        "problem": {"kind": kind, "expression": expression, "variable": "x"},
        "steps_latex": list(steps),
    }


def test_health_shape_with_no_backend_online(client):
    body = client.get("/api/v1/health").json()
    assert body["status"] == "ok"
    assert body["router"]["active"] is None
    assert [b["id"] for b in body["router"]["backends"]] == ["spark", "desktop"]
    assert {"id", "label", "status", "latency_ms", "enabled", "away_for_repair"} <= set(
        body["router"]["backends"][0]
    )


def test_health_reports_active_backend_with_latency(client):
    policy = client.app.state.policy
    policy.record_probe("spark", ModelRole.TUTOR, ok=True, latency_ms=42.04)
    active = client.get("/api/v1/health").json()["router"]["active"]
    assert active == {"id": "spark", "label": "Spark", "latency_ms": 42.0}


def test_health_shows_fallback_when_spark_is_away(client):
    policy = client.app.state.policy
    policy.record_probe("spark", ModelRole.TUTOR, ok=True, latency_ms=40)
    policy.record_probe("desktop", ModelRole.TUTOR, ok=True, latency_ms=80)
    client.patch("/api/v1/backends/spark", json={"away_for_repair": True})
    router = client.get("/api/v1/health").json()["router"]
    assert router["active"]["id"] == "desktop"
    assert [b["status"] for b in router["backends"]] == ["away", "online"]


def test_check_happy_path_and_incorrect_with_counterexample(client):
    steps = ["2xe^{3x}+3x^2e^{3x}", "2xe^{3x}+x^2e^{3x}"]
    body = client.post("/api/v1/check", json=check_body(steps=steps)).json()
    assert [s["verdict"] for s in body["steps"]] == ["correct", "incorrect"]
    assert body["all_correct"] is False
    assert body["steps"][1]["counterexample"]["point"].keys() == {"x"}


def test_check_garbage_step_is_a_verdict_not_an_error(client):
    response = client.post("/api/v1/check", json=check_body(steps=["((", ""]))
    assert response.status_code == 200
    assert [s["verdict"] for s in response.json()["steps"]] == ["unparseable", "unparseable"]


def test_check_unreadable_problem_uses_the_error_envelope(client):
    response = client.post("/api/v1/check", json=check_body(expression="(("))
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "INVALID_PROBLEM" and set(error) == {"code", "message", "details"}


def test_check_validation_limits(client):
    too_long = client.post("/api/v1/check", json=check_body(steps=["x" * 501]))
    assert too_long.status_code == 422
    assert too_long.json()["error"]["code"] == "VALIDATION_ERROR"
    assert client.post("/api/v1/check", json=check_body(steps=[])).status_code == 422
    assert client.post("/api/v1/check", json=check_body(steps=["x"] * 31)).status_code == 422
    assert client.post("/api/v1/check", json=check_body(kind="nope")).status_code == 422


def test_list_and_patch_backends(client):
    listing = client.get("/api/v1/backends").json()
    assert [b["id"] for b in listing["backends"]] == ["spark", "desktop"]

    moved = client.patch("/api/v1/backends/desktop", json={"order": 0}).json()
    assert [b["id"] for b in moved["backends"]] == ["desktop", "spark"]

    disabled = client.patch("/api/v1/backends/spark", json={"enabled": False}).json()
    assert disabled["backends"][1]["enabled"] is False


def test_patch_backend_errors(client):
    missing = client.patch("/api/v1/backends/nope", json={"enabled": True})
    assert missing.status_code == 404 and missing.json()["error"]["code"] == "BACKEND_NOT_FOUND"
    assert client.patch("/api/v1/backends/spark", json={}).status_code == 422
    assert client.patch("/api/v1/backends/spark", json={"order": 9}).status_code == 422
    assert client.patch("/api/v1/backends/spark", json={"bogus": 1}).status_code == 422


def test_unconfigured_backend_cannot_be_enabled(settings):
    settings.spark_tutor_base_url = None
    settings.spark_ocr_base_url = None
    app = create_app(settings, check_runner=InlineRunner(), start_poller=False)
    with TestClient(app) as test_client:
        response = test_client.patch("/api/v1/backends/spark", json={"enabled": True})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_REQUEST"


def test_unknown_api_route_is_a_json_404(client):
    response = client.get("/api/v1/nope")
    assert response.status_code == 404 and "error" in response.json()


def test_root_returns_hint_when_frontend_is_not_built(client):
    assert client.get("/").json()["message"] == "frontend not built"


def test_static_frontend_with_spa_fallback_and_api_precedence(settings, tmp_path):
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<html>app</html>")
    (dist / "assets" / "a.js").write_text("console.log(1)")
    (tmp_path / "secret.txt").write_text("nope")
    settings.frontend_dist_dir = dist
    app = create_app(settings, check_runner=InlineRunner(), start_poller=False)
    with TestClient(app) as test_client:
        assert "app" in test_client.get("/").text
        assert test_client.get("/assets/a.js").text == "console.log(1)"
        assert "app" in test_client.get("/some/client/route").text  # SPA fallback
        assert test_client.get("/api/v1/health").json()["status"] == "ok"  # API wins
        assert test_client.get("/api/v1/nope").status_code == 404
        assert "nope" not in test_client.get("/..%2fsecret.txt").text  # no traversal
        assert "nope" not in test_client.get("/%2e%2e/secret.txt").text


def test_check_end_to_end_through_the_real_sandbox(settings):
    """Real worker process: a bad problem must not poison the next requests (F1)."""
    from notebook_tutor.runner import SandboxRunner
    from notebook_tutor.verifier.sandbox import VerifierSandbox

    runner = SandboxRunner(VerifierSandbox(step_timeout_seconds=5))
    app = create_app(settings, check_runner=runner, start_poller=False)
    with TestClient(app) as test_client:
        bad = test_client.post("/api/v1/check", json=check_body(expression=r"\foo{"))
        assert bad.status_code == 422 and bad.json()["error"]["code"] == "INVALID_PROBLEM"
        for steps, expected in [
            (["2x e^{3x} + x^2 e^{3x}", "xe^{3x}(2+3x)"], ["incorrect", "correct"]),
            (["xe^{3x}(2+3x)"], ["correct"]),
            (["x"], ["incorrect"]),
        ]:
            body = test_client.post("/api/v1/check", json=check_body(steps=steps)).json()
            assert [s["latex"] for s in body["steps"]] == steps
            assert [s["verdict"] for s in body["steps"]] == expected


@pytest.mark.parametrize("variable", ["e", "i", "C", "d", "xy", "1", ""])
def test_reserved_or_malformed_variables_are_rejected(client, variable):
    body = check_body()
    body["problem"]["variable"] = variable
    response = client.post("/api/v1/check", json=body)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_all_correct_is_false_while_a_derivative_is_pending(client):
    body = client.post(
        "/api/v1/check",
        json=check_body(expression="x^2", steps=[r"\frac{d}{dx}(x^2)", "2x"]),
    ).json()
    assert [s["verdict"] for s in body["steps"]] == ["correct", "correct"]
    assert body["steps"][0]["pending_derivative"] is True
    assert body["all_correct"] is False


def test_variable_missing_from_the_problem_is_invalid_problem(client):
    response = client.post("/api/v1/check", json=check_body(expression="t^2", steps=["2t"]))
    assert response.status_code == 422 and response.json()["error"]["code"] == "INVALID_PROBLEM"


def test_steps_carry_a_stable_machine_readable_reason(client):
    body = client.post(
        "/api/v1/check",
        json=check_body(
            expression="x^2 e^{3x}",
            steps=["2xe^{3x}+3x^2e^{3x}", "2xe^{3x}+x^2e^{3x}", "2x3", "x \\- 1"],
        ),
    ).json()
    assert [(s["verdict"], s["reason"]) for s in body["steps"]] == [
        ("correct", None),
        ("incorrect", "not_equivalent"),
        ("unparseable", "ambiguous_notation"),
        ("unparseable", "unsupported_notation"),
    ]


def test_solve_reasons_over_the_api(client):
    body = {
        "problem": {"kind": "solve", "expression": "x^2 = 4", "variable": "x"},
        "steps_latex": ["x = 2", "x = 2, x = -2, x = \\sqrt{-3}", "1 = 0", "0 = 0"],
    }
    steps = client.post("/api/v1/check", json=body).json()["steps"]
    assert [s["reason"] for s in steps] == [
        "missing_roots",
        "not_real",
        "contradiction",
        "identity",
    ]


def test_health_reports_per_role_status_and_keeps_the_pill_fields(client):
    policy = client.app.state.policy
    policy.record_probe("spark", ModelRole.TUTOR, ok=True, latency_ms=42.04)
    policy.record_probe(
        "spark",
        ModelRole.OCR,
        ok=False,
        detail="model 'paddleocr-vl-1.8' is not loaded (serving: x)",
    )
    policy.record_probe("desktop", ModelRole.TUTOR, ok=True, latency_ms=80)
    policy.record_probe("desktop", ModelRole.OCR, ok=True, latency_ms=20)
    router = client.get("/api/v1/health").json()["router"]
    # the fields the frontend pill already reads are unchanged
    assert router["active"] == {"id": "spark", "label": "Spark", "latency_ms": 42.0}
    assert [(b["id"], b["status"]) for b in router["backends"]] == [
        ("spark", "online"),
        ("desktop", "online"),
    ]
    spark = router["backends"][0]
    assert spark["roles"]["tutor"] == {"status": "online", "latency_ms": 42.0, "detail": None}
    assert spark["roles"]["ocr"]["detail"].startswith("model 'paddleocr-vl-1.8' is not loaded")
    assert spark["endpoints"]["ocr"] == {
        "base_url": "http://spark.invalid:8001/v1",
        "model": "paddleocr-vl-1.8",
    }
    assert router["active_roles"] == {"tutor": "spark", "ocr": "desktop"}  # OCR failed over alone
    backends = client.get("/api/v1/backends").json()
    assert backends["active_roles"] == {"tutor": "spark", "ocr": "desktop"}
    assert set(backends["backends"][0]["roles"]) == {"tutor", "ocr"}
