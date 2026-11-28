import pytest
from power_budget import calculate_power_margin as power
from rise_time import calculate_rise_time as rise
from validation_and_plots import validate_inputs

CASES=[
    ("feasible_singlemode",(0,-28,10,0.35,2,0.1,2,0.5,0),
     (0.5,0.5,10,100,17,1,0,"NRZ"),23.3,0.17,0.73,7.0,True),
    ("feasible_multimode",(-10,-28,2,0.35,0,0,2,0.5,0),
     (2,2,2,100,0,0,1.0,"NRZ"),16.3,2.0,3.46,7.0,True),
    ("fails_power",(0,-28,100,0.35,20,0.1,2,0.5,0),
     (0.5,0.5,100,100,17,1,0,"NRZ"),-10.0,1.7,1.84,7.0,False),
    ("fails_risetime",(0,-28,50,0.35,0,0,2,0.5,0),
     (0.2,0.2,50,1000,17,1,0,"NRZ"),9.5,0.85,0.90,0.7,False),
    ("borderline_zero_margin",(0,-28,28,1.0,0,0,0,0,0),
     (0.5,0.5,28,100,0,0,0,"NRZ"),0.0,0.0,0.71,7.0,True),
]

@pytest.mark.parametrize("name,p_args,r_args,margin,fiber,system,limit,overall",
                         CASES,ids=[c[0] for c in CASES])
def test_case(name,p_args,r_args,margin,fiber,system,limit,overall):
    p,r=power(*p_args),rise(*r_args)
    assert p["margin_db"]==pytest.approx(margin,abs=0.01)
    assert r["fiber_ns"]==pytest.approx(fiber,abs=0.01)
    assert r["system_ns"]==pytest.approx(system,abs=0.01)
    assert r["limit_ns"]==pytest.approx(limit,abs=0.01)
    assert (p["ok"] and r["ok"]) is overall


def test_rz_limit_is_half_of_nrz():
    nrz=rise(0.5,0.5,10,100,17,1,0,"NRZ")["limit_ns"]
    rz=rise(0.5,0.5,10,100,17,1,0,"RZ")["limit_ns"]
    assert rz==pytest.approx(nrz/2)


GOOD=dict(tx_dbm=0,rx_sens_dbm=-28,fmt="NRZ",
          length_km=10,bit_rate_mbps=100,fiber_loss_db_km=0.35,
          n_splices=2,splice_loss_db=0.1,n_connectors=2,conn_loss_db=0.5,
          safety_margin_db=0,tx_ns=0.5,rx_ns=0.5,
          dispersion_ps_nm_km=17,linewidth_nm=1,modal_ns_km=0)

def test_valid_inputs_have_no_errors():
    assert validate_inputs(**GOOD)==[]

def test_negative_length_rejected():
    errs=validate_inputs(**{**GOOD,"length_km":-5})
    assert errs and "length" in errs[0].lower()

def test_zero_bit_rate_rejected():
    errs=validate_inputs(**{**GOOD,"bit_rate_mbps":0})
    assert errs and "bit rate" in errs[0].lower()
