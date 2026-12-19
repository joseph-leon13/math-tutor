"""Course previews, independent diagnostics and privacy for numerical assignments."""

import pytest

from notebook_tutor.curriculum.catalog import SKILLS, variant
from notebook_tutor.curriculum.stats_model import ScalarLesson
from notebook_tutor.schemas.study import course_for

API = "/api/v1/"


def test_all_skills_have_safe_course_previews(client):
    for skill in SKILLS:
        assert bool(course_for(skill.id)) == isinstance(skill, ScalarLesson)
        preview = client.get(API + "courses/lessons/" + skill.id)
        assert preview.status_code == 200
        assert preview.json()["example"] == skill.example
        assert not {"problem", "answer", "hints", "predict"}.intersection(preview.json())
    assert client.get(API + "courses/lessons/unknown").status_code == 404
    assert client.get(API + "statistics/lessons/ml.dataset").status_code == 404


@pytest.mark.parametrize(("prefix", "size"), [("ml", 13), ("nn", 9)])
def test_placement_unlocks_only_its_course(client, prefix, size):
    lessons = [s for s in SKILLS if course_for(s.id) == prefix]
    assert len(lessons) == size
    first, second = lessons[:2]
    board = client.get(API + "study").json()
    expected = board["course_placements"]
    assert expected == {"stats": "stats.mean", "ml": "ml.dataset", "nn": "nn.pixels"}
    assert client.post(API + "sessions", json={"skill_id": second.id}).status_code == 422
    for n, level in [(2, 1), (9, 3)]:
        session = client.post(
            API + "sessions", json={"skill_id": first.id, "mode": "placement"}
        ).json()
        assert session["difficulty"] == level
        assert session["problem"]["expression"] == "x"
        assert not session["hints"]
        _, answer = variant(first, n)
        path = API + "sessions/" + session["id"]
        step = client.post(path + "/steps", json={"latex": answer}).json()
        assert step["is_final"] and step["verdict"] == "correct"
    updated = client.get(API + "study").json()
    expected[prefix] = second.id
    assert updated["course_placements"] == expected
    assert updated["placement_id"] == board["placement_id"]
    assert next(s for s in updated["skills"] if s["id"] == first.id)["mastered"]
    assert client.post(API + "sessions", json={"skill_id": second.id}).status_code == 201


@pytest.mark.parametrize("skill", ["ml.dataset", "nn.pixels"])
def test_practice_rejects_wrong_answers_without_exposing_target(client, skill):
    session = client.post(API + "sessions", json={"skill_id": skill}).json()
    path = API + "sessions/" + session["id"]
    checked = client.post(path + "/steps", json={"latex": "x=-999"}).json()
    assert checked["verdict"] == "incorrect"
    assert checked["parsed_latex"] is None and checked["counterexample"] is None
    assert client.get(path).json()["problem"]["expression"] == "x"


def test_matrix_update_averages_two_examples():
    skill = next(s for s in SKILLS if s.id == "nn.matrix_update")
    # (9/20 * 1/2 - 1/5 * 1/4) / 2 = 7/80
    assert variant(skill, 9)[1] == r"x=\frac{87}{80}"
