"""Fixed, independent answer keys guard against changes to both prompts and graders."""

import pytest

from notebook_tutor.labs import EXERCISES, check

ANSWERS = {
    "rref": [["1", "1/2", "1.5"], ["0", "0", "0"]],
    "rank": [["1"]],
    "determinant": [["2"]],
    "inverse": [[".5", "-1/2"], ["-.5", "3/2"]],
    "eigenvalues": [["2", "-1", "2"]],
    "svd": [["1", "0", "3", "0", "0", "1"], ["0", "1", "0", "2", "1", "0"]],
    "tail": [["2/4"]],
    "expectation": [["91/6"]],
    "variance": [["0.75"]],
    "die": [[".167"]],
    "tie": [["0.13"]],
    "mean": [["6.8"]],
    "sample-variance": [["20/3"]],
    "triangle": [["1/2"]],
    "gradient": [["2xy+3y^2", "x^2+6xy"]],
    "jacobian": [["2x", "1"], ["y", "x"]],
    "hessian": [["2y", "2x+6y"], ["2x+6y", "6x"]],
    "growth": [["2e^{3x}"]],
    "acceleration": [["x^3+2x+4"]],
}


def test_catalog_matches_practice_cases(client):
    exercises = client.get("/api/v1/labs").json()
    assert {item["id"] for item in exercises} == set(ANSWERS)
    for item in exercises:
        assert "answer" not in item
        assert item["decimal_places"] == {"die": 3, "tie": 2}.get(item["id"])


@pytest.mark.parametrize(("name", "cells"), ANSWERS.items())
def test_every_answer_and_every_cell_mutation(name, cells):
    exercise = EXERCISES[name]
    assert check(exercise, cells)
    for i, row in enumerate(cells):
        for j in range(len(row)):
            changed = [r.copy() for r in cells]
            changed[i][j] = (
                "9e^{x}"
                if name == "growth"
                else "99999"
                if exercise.symbolic
                else "999999999/444444444"
            )
            assert not check(exercise, changed)


@pytest.mark.parametrize(
    ("name", "cells"),
    [
        ("rref", [["2", "1", "3"], ["0", "0", "0"]]),
        ("eigenvalues", [["-1", "-1", "2"]]),
        ("expectation", [["15.1666667"]]),
        ("tie", [["0.12"]]),
        ("tie", [["0.125"]]),
        ("die", [["1/6"]]),
        ("die", [["0.167001"]]),
        ("tail", [["50"]]),
    ],
)
def test_near_misses(name, cells):
    assert not check(EXERCISES[name], cells)


def test_svd_sign_pairs_and_non_svd_factorizations():
    exercise = EXERCISES["svd"]
    assert check(exercise, [["-1", "0", "3", "0", "0", "-1"], ["0", "1", "0", "2", "1", "0"]])
    # These reconstruct the original matrix but break a different SVD requirement.
    for invalid in [
        [["3", "0", "1", "0", "0", "1"], ["0", "2", "0", "1", "1", "0"]],
        [["1", "0", "1", "0", "0", "3"], ["0", "1", "0", "1", "2", "0"]],
        [["1", "0", "3", "0", "0", "1"], ["0", "-1", "0", "-2", "1", "0"]],
        [["0", "1", "2", "0", "1", "0"], ["1", "0", "0", "3", "0", "1"]],
        [["1", "0", "0", "3", "1", "0"], ["0", "1", "2", "0", "0", "1"]],
    ]:
        assert not check(exercise, invalid)


@pytest.mark.parametrize(
    "cells",
    [
        [],
        [[]],
        [[""]],
        [["0/0"]],
        [["1/00"]],
        [["1/2/3"]],
        [["3.0/2"]],
        [["1e-3"]],
        [["sin(0)"]],
        [["__import__('os')"]],
        [["1+0"]],
        [["NaN"]],
        [["1" * 10]],
        [["1" * 25]],
        [["0." + "0" * 10]],
        [[1]],
        [[True]],
        [["1", "0"]],
        [["1"], ["1", "2"]],
        [["1"] * 7],
        [["1"]] * 4,
    ],
)
def test_rejects_invalid_grammar_and_shape(client, cells):
    response = client.post("/api/v1/labs/rank/checks", json={"cells": cells})
    assert response.status_code == 422
    assert response.json()["error"]["code"] in {"INVALID_REQUEST", "VALIDATION_ERROR"}


def test_checks_route_and_server_owned_precision(client):
    path = "/api/v1/labs/tie/checks"
    assert client.post(path, json={"cells": [[".13"]]}).json() == {
        "correct": True,
        "message": "Correct.",
    }
    wrong = client.post(path, json={"cells": [[".12"]]}).json()
    assert wrong["correct"] is False
    assert wrong["message"] == EXERCISES["tie"].hint
    assert client.post(path, json={"cells": [[".125"]], "decimal_places": 3}).status_code == 422
    assert client.post("/api/v1/labs/fake/checks", json={"cells": [["1"]]}).status_code == 404


@pytest.mark.parametrize(
    ("name", "latex"),
    [
        ("inverse", r"\[\begin{bmatrix}\frac{1}{2}&-\frac{1}{2}\\-0.5&1.5\end{bmatrix}\]"),
        ("rref", r"\begin{pmatrix}1&1/2&3/2\\0&0&0\end{pmatrix}"),
        ("determinant", "2"),
        ("rank", "1"),
        ("eigenvalues", "(2,−1,2)"),
        ("svd", "[1,0;0,1] | [3,0;0,2] | [0,1;1,0]"),
        ("tail", r"\frac{1}{2}"),
        ("expectation", r"\dfrac{91}{6}"),
        ("variance", "0.75"),
        ("tie", ".13"),
        ("die", ".167"),
        ("mean", "34/5"),
        ("sample-variance", r"\frac{20}{3}"),
        ("triangle", "1/2"),
        ("gradient", r"\begin{matrix}y(2x+3y)&x(x+6y)\end{matrix}"),
        ("jacobian", r"\begin{bmatrix}2x&1\\y&x\end{bmatrix}"),
        ("hessian", "2y,2x+6y;2(x+3y),6x"),
        ("growth", r"y(x) = 2\exp(3x)"),
        ("growth", r"2e^{3x}"),
        ("acceleration", "y=x³+4+2x"),
    ],
)
def test_ink_latex(client, name, latex):
    checked = client.post(f"/api/v1/labs/{name}/checks", json={"latex": latex})
    assert checked.status_code == 200, checked.text
    assert checked.json()["correct"]


@pytest.mark.parametrize(
    ("name", "latex"),
    [
        ("growth", "2e^{4x}"),
        ("growth", "4e^{3x}"),
        ("growth", "2e^{3x+1}"),
        ("growth", "2e^{3x+x^2}"),
        ("acceleration", "x^3+2x"),
        ("acceleration", "x^3+4"),
        ("acceleration", "2x^3+2x+4"),
        ("gradient", "x^2+6xy,2xy+3y^2"),
        ("jacobian", "2x,y;1,x"),
        ("sample-variance", "5"),
        ("mean", "7"),
        ("triangle", "1"),
        ("tie", "0.125"),
    ],
)
def test_incorrect_ink(client, name, latex):
    checked = client.post(f"/api/v1/labs/{name}/checks", json={"latex": latex})
    assert checked.status_code == 200
    assert not checked.json()["correct"]


@pytest.mark.parametrize(
    ("name", "latex"),
    [
        ("rank", r"\begin{bmatrix}1\end{pmatrix}"),
        ("inverse", "1/2 -1/2; -1/2 3/2"),
        ("gradient", "3x,1/0"),
        ("determinant", "2=5"),
        ("tail", r"\frac{2}{0}"),
        ("growth", "2e^3x"),
        ("growth", "2e^{3x} junk"),
        ("growth", "y'=2e^{3x}"),
        ("acceleration", "(x+x)^5"),
        ("acceleration", "x^999999999"),
        ("acceleration", "x^{1/2}"),
        ("acceleration", "y=x^3+2x+4+0/y"),
        ("acceleration", "x" * 501),
        ("jacobian", "2x,1;z,x"),
        ("growth", "2e^{3x+1/x}"),
        ("hessian", "2y,2x+6y;2x+6y,6x,0"),
        ("gradient", "2xy+3y^2,__import__('os')"),
    ],
)
def test_uncertain_ink_is_not_graded(client, name, latex):
    response = client.post(f"/api/v1/labs/{name}/checks", json={"latex": latex})
    assert response.status_code == 422, response.text


def test_no_conflicting_lab_answers(client):
    assert (
        client.post("/api/v1/labs/rank/checks", json={"latex": "1", "cells": [["1"]]}).status_code
        == 422
    )


@pytest.mark.parametrize(
    ("latex", "status"),
    [
        (r"\left[\begin{array}{ccc}1&\frac{1}{2}&1.5\\0&0&0\end{array}\right]", 200),
        (r"\left[\begin{matrix}1&1/2&1.5\\0&0&0\end{matrix}\right)", 422),
        (r"\begin{array}{cc}1&1/2&1.5\\0&0&0\end{array}", 422),
    ],
)
def test_ocr_arrays(client, latex, status):
    response = client.post("/api/v1/labs/rref/checks", json={"latex": latex})
    assert response.status_code == status
    if status == 200:
        assert response.json()["correct"]
