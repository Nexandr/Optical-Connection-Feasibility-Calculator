from power_budget import calculate_power_margin as f


def test_a_feasible():
    assert f(0,-28,10,0.35,2,0.1,2,0.5)=={"total_loss_db":4.7,"margin_db":23.3,"ok":True}


def test_b_with_safety_margin():
    assert f(-3,-28,50,0.35,10,0.1,2,0.5,3)=={"total_loss_db":22.5,"margin_db":2.5,"ok":True}


def test_c_fails():
    assert f(0,-28,100,0.35,20,0.1,2,0.5)=={"total_loss_db":38.0,"margin_db":-10.0,"ok":False}


def test_borderline_exactly_zero():
    r=f(0,-28,28,1.0,0,0,0,0)
    assert r["margin_db"]==0 and r["ok"] is True


def test_negative_length_raises():
    try:
        f(0,-28,-1,0.35,0,0,0,0)
    except ValueError:
        return
    raise AssertionError("expected ValueError")


if __name__=="__main__":
    for name,fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("PASS",name)
