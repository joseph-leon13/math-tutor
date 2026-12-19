"""Per-role endpoint settings: names, defaults, one key per machine, old variables gone."""

from notebook_tutor.container import default_backend_specs
from notebook_tutor.core.config import Settings
from notebook_tutor.router import ModelRole

TUTOR, OCR = ModelRole.TUTOR, ModelRole.OCR


def test_defaults_are_the_served_model_names_with_no_urls():
    specs = {s.id: s for s in default_backend_specs(Settings(_env_file=None))}
    assert specs["spark"].endpoints[TUTOR].model == "qwen3.6-35b-a3b"
    assert specs["spark"].endpoints[OCR].model == "paddleocr-vl-1.8"
    assert specs["desktop"].endpoints[TUTOR].model == "gemma-4-12b-it"
    assert specs["desktop"].endpoints[OCR].model == "paddleocr-vl-1.8"
    assert all(not e.configured for s in specs.values() for e in s.endpoints.values())
    assert all(not s.has_endpoint for s in specs.values())


def test_env_vars_configure_each_role_and_one_key_per_machine(monkeypatch):
    for name, value in {
        "TUTOR_SPARK_TUTOR_BASE_URL": "http://spark.example:8000/v1",
        "TUTOR_SPARK_OCR_BASE_URL": "http://spark.example:8001/v1",
        "TUTOR_SPARK_API_KEY": "spark-key",
        "TUTOR_DESKTOP_TUTOR_BASE_URL": "http://desk.example:8080/v1",
        "TUTOR_DESKTOP_TUTOR_MODEL": "custom-gemma",
    }.items():
        monkeypatch.setenv(name, value)
    specs = {s.id: s for s in default_backend_specs(Settings(_env_file=None))}
    spark, desktop = specs["spark"], specs["desktop"]
    assert spark.endpoints[TUTOR].base_url == "http://spark.example:8000/v1"
    assert spark.endpoints[OCR].base_url == "http://spark.example:8001/v1"
    assert spark.api_key == "spark-key"
    assert desktop.endpoints[TUTOR].model == "custom-gemma"
    assert desktop.endpoints[OCR].base_url is None  # that role stays unconfigured
    assert desktop.api_key is None
    assert desktop.has_endpoint


def test_the_old_single_base_url_variables_are_gone(monkeypatch):
    monkeypatch.setenv("TUTOR_SPARK_BASE_URL", "http://old.example/v1")
    monkeypatch.setenv("TUTOR_DESKTOP_BASE_URL", "http://old.example/v1")
    settings = Settings(_env_file=None)
    assert not hasattr(settings, "spark_base_url") and not hasattr(settings, "desktop_base_url")
    assert not any(s.has_endpoint for s in default_backend_specs(settings))
