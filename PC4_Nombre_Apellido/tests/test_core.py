import pytest

from core import gestures, phases, scoring
from core.geometry import circle_hit, clamp, hand_to_screen_x, smooth
from core.records import load_best, save_best


# ---------- gestos ----------

def test_weapon_from_gesture_maps_mediapipe_category():
    weapon = gestures.weapon_from_gesture("Closed_Fist", 0.9)
    assert weapon is not None and weapon.label == "PUÑO"


def test_weapon_from_gesture_rejects_low_confidence():
    assert gestures.weapon_from_gesture("Open_Palm", 0.2) is None


def test_weapon_from_gesture_ignores_unused_gestures():
    assert gestures.weapon_from_gesture("ILoveYou", 0.99) is None
    assert gestures.weapon_from_gesture(None, 1.0) is None


def test_stabilizer_needs_consecutive_frames_to_switch():
    palm = gestures.weapon_by_key("hielo")
    state = gestures.GestureState()
    for _ in range(gestures.FRAMES_TO_SWITCH - 1):
        state = gestures.stabilize(state, palm)
    assert state.active is None
    state = gestures.stabilize(state, palm)
    assert state.active == "hielo"


def test_stabilizer_ignores_single_noisy_frame():
    palm, fist = gestures.weapon_by_key("hielo"), gestures.weapon_by_key("fuego")
    state = gestures.GestureState()
    for _ in range(5):
        state = gestures.stabilize(state, palm)
    state = gestures.stabilize(state, fist)
    assert state.active == "hielo"


def test_stabilizer_releases_after_hand_disappears():
    palm = gestures.weapon_by_key("hielo")
    state = gestures.GestureState()
    for _ in range(5):
        state = gestures.stabilize(state, palm)
    for _ in range(gestures.FRAMES_TO_RELEASE - 1):
        state = gestures.stabilize(state, None)
    assert state.active == "hielo"
    state = gestures.stabilize(state, None)
    assert state.active is None


def test_stabilizer_does_not_mutate_previous_state():
    original = gestures.GestureState()
    gestures.stabilize(original, gestures.weapon_by_key("rayo"))
    assert original == gestures.GestureState()


# ---------- fases ----------

@pytest.mark.parametrize("elapsed, expected", [(0, 0), (59.9, 0), (60, 1), (150, 2), (299, 3)])
def test_phase_index_for_five_minute_game(elapsed, expected):
    assert phases.phase_index_at(elapsed) == expected


def test_phases_scale_with_shorter_duration():
    assert phases.phase_index_at(12, duration_s=60) == 1
    assert phases.phase_index_at(59, duration_s=60) == 3


def test_phase_rejects_invalid_duration():
    with pytest.raises(ValueError):
        phases.phase_index_at(10, duration_s=0)


def test_difficulty_increases_each_phase():
    spawn = [p.spawn_every_s for p in phases.PHASES]
    assert spawn == sorted(spawn, reverse=True)
    assert phases.phase_at(280).weapon_count == len(gestures.WEAPONS)


# ---------- puntaje ----------

def test_combo_multiplier_grows_and_caps():
    assert scoring.combo_multiplier(0) == 1
    assert scoring.combo_multiplier(5) == 2
    assert scoring.combo_multiplier(500) == scoring.MAX_COMBO_MULTIPLIER


def test_register_hit_adds_points_with_phase_bonus():
    score = scoring.register_hit(scoring.Score(), phase_multiplier=2)
    assert score.points == 200 and score.combo == 1 and score.hits == 1


def test_ground_impact_and_deflect_reset_combo():
    score = scoring.Score(combo=7, best_combo=7)
    assert scoring.register_ground_impact(score).combo == 0
    assert scoring.register_deflect(score).combo == 0
    assert scoring.register_deflect(score).best_combo == 7


def test_shield_break_penalty_never_goes_negative():
    score = scoring.register_shield_break(scoring.Score(points=200))
    assert score.points == 0 and score.shields_broken == 1


def test_gesture_accuracy():
    assert scoring.gesture_accuracy(scoring.Score()) == 0.0
    assert scoring.gesture_accuracy(scoring.Score(hits=3, deflected=1)) == 75.0


@pytest.mark.parametrize("points, rank", [(0, "C"), (14999, "C"), (15000, "B"), (30000, "A"), (45000, "S")])
def test_rank_for(points, rank):
    assert scoring.rank_for(points) == rank


# ---------- geometría ----------

def test_hand_to_screen_x_uses_margins():
    assert hand_to_screen_x(0.0, 1000) == 0
    assert hand_to_screen_x(0.5, 1000) == pytest.approx(500)
    assert hand_to_screen_x(1.0, 1000) == 1000


def test_smooth_and_clamp():
    assert smooth(0, 10, 0.5) == 5
    assert smooth(0, 10, 3) == 10
    assert clamp(-1, 0, 1) == 0


def test_circle_hit():
    assert circle_hit(0, 0, 5, 8, 0, 5)
    assert not circle_hit(0, 0, 1, 10, 0, 1)


# ---------- récord ----------

def test_records_roundtrip(tmp_path):
    path = tmp_path / "records.json"
    assert load_best(path) == 0
    assert save_best(path, 1200) == 1200
    assert save_best(path, 900) == 1200
    assert load_best(path) == 1200


def test_records_survive_corrupt_file(tmp_path):
    path = tmp_path / "records.json"
    path.write_text("{no es json", encoding="utf-8")
    assert load_best(path) == 0
