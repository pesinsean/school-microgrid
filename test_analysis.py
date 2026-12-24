"""Checks the rebuilt numbers against the ones the team reported. Run: pytest"""
import pytest

from analysis import build

D = build()
F, C = D["facts"], D["cases"]


@pytest.mark.parametrize("key,want", [("outageHours", 745), ("outageEvents", 103), ("longestOutage", 343), ("extraNPC", 693411), ("unmetGridOnly", 64843), ("unmetGridOnlyJanuary", 33591)])
def test_facts(key, want):
    assert F[key] == want


def test_generator_serves_all_critical_load():
    assert F["unmetWithGenerator"] == pytest.approx(0, abs=1)


def test_price_of_resilience():
    assert F["extraPerYear"] == pytest.approx(39600, abs=50)
    assert F["extraPerOutageHour"] == pytest.approx(53, abs=0.5)


@pytest.mark.parametrize("group,i,key,want", [
    ("gen", 1, "battery", 21984), ("gen", 2, "battery", 717), ("gen", 3, "battery", -26119), ("gen", 3, "resilience", 1147912),
    ("gas", 0, "battery", 39008), ("gas", 2, "battery", 19064), ("gas", 0, "resilience", 645452), ("gas", 2, "resilience", 779737),
    ("disc", 0, "solar", 16403), ("disc", 3, "solar", 33866), ("disc", 0, "resilience", 773000), ("disc", 3, "resilience", 579000),
    ("solar", 0, "solar", 10305), ("solar", 1, "solar", 23680), ("solar", 2, "solar", 46118),
    ("solar", 3, "solar", -4445), ("solar", 4, "solar", 4930), ("solar", 5, "solar", 20618),
    ("battery", 0, "battery", -5653), ("battery", 1, "battery", 33376),
])
def test_sensitivities(group, i, key, want):
    assert C[group][i][key] == pytest.approx(want, abs=600 if key == "resilience" else 2)
