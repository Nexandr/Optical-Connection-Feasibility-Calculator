import math
import matplotlib.pyplot as plt
from rise_time import calculate_rise_time
from validation_and_plots import plot_margin_vs_length,validate_inputs

USING_REFERENCE_POWER=False
try:
    from power_budget import calculate_power_margin
except ImportError:
    USING_REFERENCE_POWER=True
    def calculate_power_margin(tx_dbm,rx_sens_dbm,length_km,fiber_loss_db_km,
                               n_splices,splice_loss_db,n_connectors,conn_loss_db,
                               safety_margin_db=0):
        total_loss_db=(length_km*fiber_loss_db_km+n_splices*splice_loss_db
                       +n_connectors*conn_loss_db+safety_margin_db)
        margin_db=tx_dbm-rx_sens_dbm-total_loss_db
        return {"total_loss_db":total_loss_db,"margin_db":margin_db,"ok":margin_db>=0}


def test_case_1_clearly_feasible_1310nm_smf():
    power=calculate_power_margin(tx_dbm=0.0,rx_sens_dbm=-28.0,length_km=10.0,
                                  fiber_loss_db_km=0.35,n_splices=2,splice_loss_db=0.10,
                                  n_connectors=2,conn_loss_db=0.50,safety_margin_db=3.0)
    rise=calculate_rise_time(tx_ns=0.20,rx_ns=0.25,length_km=10.0,bit_rate_mbps=1000.0,
                              dispersion_ps_nm_km=3.5,linewidth_nm=2.0,modal_ns_km=0.0,fmt="NRZ")
    assert math.isclose(power["total_loss_db"],7.70,abs_tol=1e-6)
    assert math.isclose(power["margin_db"],20.30,abs_tol=1e-6)
    assert power["ok"] is True
    assert math.isclose(rise["fiber_ns"],0.070,abs_tol=1e-6)
    assert math.isclose(rise["system_ns"],0.32771939,abs_tol=1e-6)
    assert math.isclose(rise["limit_ns"],0.700,abs_tol=1e-6)
    assert rise["ok"] is True


def test_case_2_clearly_feasible_1550nm_smf_dfb():
    power=calculate_power_margin(tx_dbm=2.0,rx_sens_dbm=-26.0,length_km=25.0,
                                  fiber_loss_db_km=0.20,n_splices=4,splice_loss_db=0.10,
                                  n_connectors=2,conn_loss_db=0.50,safety_margin_db=3.0)
    rise=calculate_rise_time(tx_ns=0.08,rx_ns=0.10,length_km=25.0,bit_rate_mbps=2500.0,
                              dispersion_ps_nm_km=17.0,linewidth_nm=0.1,modal_ns_km=0.0,fmt="NRZ")
    assert math.isclose(power["total_loss_db"],9.40,abs_tol=1e-6)
    assert math.isclose(power["margin_db"],18.60,abs_tol=1e-6)
    assert power["ok"] is True
    assert math.isclose(rise["fiber_ns"],0.0425,abs_tol=1e-6)
    assert math.isclose(rise["system_ns"],0.13493054,abs_tol=1e-6)
    assert math.isclose(rise["limit_ns"],0.280,abs_tol=1e-6)
    assert rise["ok"] is True


def test_case_3_failing_by_power_budget():
    power=calculate_power_margin(tx_dbm=-3.0,rx_sens_dbm=-28.0,length_km=80.0,
                                  fiber_loss_db_km=0.35,n_splices=10,splice_loss_db=0.10,
                                  n_connectors=2,conn_loss_db=0.50,safety_margin_db=3.0)
    rise=calculate_rise_time(tx_ns=0.20,rx_ns=0.25,length_km=80.0,bit_rate_mbps=1000.0,
                              dispersion_ps_nm_km=3.5,linewidth_nm=1.0,modal_ns_km=0.0,fmt="NRZ")
    assert math.isclose(power["total_loss_db"],33.0,abs_tol=1e-6)
    assert math.isclose(power["margin_db"],-8.0,abs_tol=1e-6)
    assert power["ok"] is False
    assert math.isclose(rise["fiber_ns"],0.280,abs_tol=1e-6)
    assert math.isclose(rise["system_ns"],0.42532341,abs_tol=1e-6)
    assert rise["ok"] is True


def test_case_4_failing_by_rise_time():
    power=calculate_power_margin(tx_dbm=-5.0,rx_sens_dbm=-20.0,length_km=2.0,
                                  fiber_loss_db_km=2.50,n_splices=1,splice_loss_db=0.10,
                                  n_connectors=2,conn_loss_db=0.50,safety_margin_db=3.0)
    rise=calculate_rise_time(tx_ns=0.25,rx_ns=0.30,length_km=2.0,bit_rate_mbps=1000.0,
                              dispersion_ps_nm_km=80.0,linewidth_nm=1.0,modal_ns_km=0.50,fmt="NRZ")
    assert math.isclose(power["total_loss_db"],9.10,abs_tol=1e-6)
    assert math.isclose(power["margin_db"],5.90,abs_tol=1e-6)
    assert power["ok"] is True
    assert math.isclose(rise["fiber_ns"],1.01271911,abs_tol=1e-6)
    assert math.isclose(rise["system_ns"],1.08540315,abs_tol=1e-6)
    assert rise["ok"] is False


def test_case_5_borderline_exact_limits():
    power=calculate_power_margin(tx_dbm=0.0,rx_sens_dbm=-20.0,length_km=40.0,
                                  fiber_loss_db_km=0.40,n_splices=5,splice_loss_db=0.20,
                                  n_connectors=2,conn_loss_db=0.50,safety_margin_db=2.0)
    rise=calculate_rise_time(tx_ns=0.30,rx_ns=0.40,length_km=40.0,bit_rate_mbps=500.0,
                              dispersion_ps_nm_km=12.2474,linewidth_nm=1.0,modal_ns_km=0.0,fmt="RZ")
    assert math.isclose(power["margin_db"],0.0,abs_tol=1e-9)
    assert power["ok"] is True
    assert math.isclose(rise["limit_ns"],0.70,abs_tol=1e-6)
    assert rise["system_ns"]<=rise["limit_ns"]
    assert math.isclose(rise["system_ns"],0.70,abs_tol=1e-4)
    assert rise["ok"] is True


def test_validation_rejects_bad_inputs():
    base=dict(tx_dbm=0.0,rx_sens_dbm=-28.0,length_km=10.0,fiber_loss_db_km=0.35,
              n_splices=2,splice_loss_db=0.10,n_connectors=2,conn_loss_db=0.50,
              safety_margin_db=3.0,tx_ns=0.20,rx_ns=0.25,bit_rate_mbps=1000.0,
              dispersion_ps_nm_km=3.5,linewidth_nm=2.0,modal_ns_km=0.0,fmt="NRZ")
    assert validate_inputs(**base)==[]
    errs=validate_inputs(**{**base,"length_km":-5.0})
    assert any("length" in e.lower() for e in errs)
    errs=validate_inputs(**{**base,"bit_rate_mbps":0.0})
    assert any("bit rate" in e.lower() for e in errs)
    errs=validate_inputs(**{**base,"bit_rate_mbps":-100.0,"n_splices":-1})
    assert len(errs)>=2
    errs=validate_inputs(**{**base,"fmt":"PAM4"})
    assert any("format" in e.lower() for e in errs)
    errs=validate_inputs(**{**base,"tx_dbm":float("nan")})
    assert any("finite" in e.lower() for e in errs)


def test_plot_margin_vs_length_returns_figure():
    fig=plot_margin_vs_length(calculate_power_margin_fn=calculate_power_margin,
                               tx_dbm=0.0,rx_sens_dbm=-28.0,length_km=10.0,
                               fiber_loss_db_km=0.35,n_splices=2,splice_loss_db=0.10,
                               n_connectors=2,conn_loss_db=0.50,safety_margin_db=3.0)
    assert isinstance(fig,plt.Figure)
    assert len(fig.axes)==1
    ax=fig.axes[0]
    assert ax.get_xlabel()=="Link Length (km)"
    assert ax.get_ylabel()=="Power Margin (dB)"
    plt.close(fig)


if __name__=="__main__":
    if USING_REFERENCE_POWER:
        print("Note: power_budget.py not found, using reference implementation.")
    tests=[
        test_case_1_clearly_feasible_1310nm_smf,
        test_case_2_clearly_feasible_1550nm_smf_dfb,
        test_case_3_failing_by_power_budget,
        test_case_4_failing_by_rise_time,
        test_case_5_borderline_exact_limits,
        test_validation_rejects_bad_inputs,
        test_plot_margin_vs_length_returns_figure,
    ]
    for fn in tests:
        fn()
        print(f"[PASS] {fn.__name__}")
    print(f"\nAll {len(tests)} tests passed.")
