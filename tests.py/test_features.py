from src.features import extract_features


def make_match(blue_win=True):
    participants = [
        {"participantId": i, "teamId": 100 if i <= 5 else 200}
        for i in range(1, 11)
    ]
    teams = [
        {"teamId": 100, "win": blue_win},
        {"teamId": 200, "win": not blue_win},
    ]
    return {"info": {"participants": participants, "teams": teams}}


def make_timeline(gold_blue=1000, gold_red=1000, events=None, event_frames=5):
    frames = [{"events": [], "participantFrames": {}} for _ in range(11)]
    frames[10]["participantFrames"] = {
        str(i): {
            "totalGold": gold_blue if i <= 5 else gold_red,
            "xp": 0,
            "level": 1,
            "minionsKilled": 0,
            "jungleMinionsKilled": 0,
        }
        for i in range(1, 11)
    }
    if events is not None:
        frames[event_frames]["events"] = events

    return {"info": {"frames": frames}}


def test_gold_diff():
    features = extract_features(make_match(), make_timeline(gold_blue=1500, gold_red=1000))
    assert features["gold_diff"] == 2500

def test_blue_win_label():
    features = extract_features(make_match(blue_win=True), make_timeline(gold_blue=1500, gold_red=1000))
    assert features["blue_win"] == 1

def test_red_win_label():
    features = extract_features(make_match(blue_win=False), make_timeline(gold_blue=1500, gold_red=1000))
    assert features["blue_win"] == 0

def test_kills_diff():
    events = [
        {"type": "CHAMPION_KILL", "timestamp": 300000, "killerId": 1},
        {"type": "CHAMPION_KILL", "timestamp": 400000, "killerId": 2},
    ]
    features = extract_features(make_match(), make_timeline(events=events, event_frames=5))
    assert features["kills_diff"] == 2

def test_event_after_cutoff_ignored():
    events = [
            {"type": "CHAMPION_KILL", "timestamp": 700000, "killerId": 1},

        ]
    features = extract_features(make_match(), make_timeline(events=events, event_frames=10))
    assert features["kills_diff"] == 0


