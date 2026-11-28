import matplotlib.pyplot as plt
import streamlit as st
from validation_and_plots import plot_margin_vs_length,validate_inputs

USING_POWER_STUB=False
USING_RISE_STUB=False

try:
    from power_budget import calculate_power_margin
except ImportError:
    USING_POWER_STUB=True
    def calculate_power_margin(tx_dbm,rx_sens_dbm,length_km,fiber_loss_db_km,
                               n_splices,splice_loss_db,n_connectors,conn_loss_db,
                               safety_margin_db=0):
        return {"total_loss_db":7.70,"margin_db":20.30,"ok":True}

try:
    from rise_time import calculate_rise_time
except ImportError:
    USING_RISE_STUB=True
    def calculate_rise_time(tx_ns,rx_ns,length_km,bit_rate_mbps,
                            dispersion_ps_nm_km,linewidth_nm,modal_ns_km=0,fmt="NRZ"):
        return {"fiber_ns":0.070,"system_ns":0.328,"limit_ns":0.700,"ok":True}

PRESETS={
    "1310 nm SMF (Feasible)":{
        "length_km":10.0,"tx_dbm":0.0,"rx_sens_dbm":-28.0,
        "fiber_loss_db_km":0.35,"n_splices":2,"splice_loss_db":0.10,
        "n_connectors":2,"conn_loss_db":0.50,"safety_margin_db":3.0,
        "bit_rate_mbps":1000.0,"fmt":"NRZ","tx_ns":0.20,"rx_ns":0.25,
        "dispersion_ps_nm_km":3.5,"linewidth_nm":2.0,"modal_ns_km":0.0,
    },
    "Long-Haul SMF (Fails Power)":{
        "length_km":80.0,"tx_dbm":-3.0,"rx_sens_dbm":-28.0,
        "fiber_loss_db_km":0.35,"n_splices":10,"splice_loss_db":0.10,
        "n_connectors":2,"conn_loss_db":0.50,"safety_margin_db":3.0,
        "bit_rate_mbps":1000.0,"fmt":"NRZ","tx_ns":0.20,"rx_ns":0.25,
        "dispersion_ps_nm_km":3.5,"linewidth_nm":1.0,"modal_ns_km":0.0,
    },
    "850 nm MMF (Fails Rise Time)":{
        "length_km":2.0,"tx_dbm":-5.0,"rx_sens_dbm":-20.0,
        "fiber_loss_db_km":2.50,"n_splices":1,"splice_loss_db":0.10,
        "n_connectors":2,"conn_loss_db":0.50,"safety_margin_db":3.0,
        "bit_rate_mbps":1000.0,"fmt":"NRZ","tx_ns":0.25,"rx_ns":0.30,
        "dispersion_ps_nm_km":80.0,"linewidth_nm":1.0,"modal_ns_km":0.50,
    },
}

def apply_preset(preset_name):
    for k,v in PRESETS[preset_name].items():
        st.session_state[k]=v
    st.session_state["active_preset"]=preset_name

if "length_km" not in st.session_state:
    apply_preset("1310 nm SMF (Feasible)")

st.set_page_config(page_title="Link Budget Calculator",layout="wide")
st.title("Fiber Link Budget Calculator")

if USING_POWER_STUB or USING_RISE_STUB:
    st.warning("Some modules not found, running with stub values.")

st.write("Load a preset or enter values manually below:")
c1,c2,c3=st.columns(3)
c1.button("1310 nm SMF",on_click=apply_preset,args=("1310 nm SMF (Feasible)",))
c2.button("Long-Haul SMF",on_click=apply_preset,args=("Long-Haul SMF (Fails Power)",))
c3.button("850 nm MMF",on_click=apply_preset,args=("850 nm MMF (Fails Rise Time)",))

st.write("---")

length_km=st.number_input("Link Length (km)",min_value=0.0,step=1.0,format="%.2f",key="length_km")

col_power,col_rise=st.columns(2)

with col_power:
    st.subheader("Power Budget")
    tx_dbm=st.number_input("Tx Power (dBm)",step=0.5,format="%.2f",key="tx_dbm")
    rx_sens_dbm=st.number_input("Rx Sensitivity (dBm)",step=0.5,format="%.2f",key="rx_sens_dbm")
    fiber_loss_db_km=st.number_input("Fiber Loss (dB/km)",min_value=0.0,step=0.05,format="%.3f",key="fiber_loss_db_km")
    n_splices=st.number_input("No. of Splices",min_value=0,step=1,format="%d",key="n_splices")
    splice_loss_db=st.number_input("Loss/Splice (dB)",min_value=0.0,step=0.05,format="%.2f",key="splice_loss_db")
    n_connectors=st.number_input("No. of Connectors",min_value=0,step=1,format="%d",key="n_connectors")
    conn_loss_db=st.number_input("Loss/Connector (dB)",min_value=0.0,step=0.05,format="%.2f",key="conn_loss_db")
    safety_margin_db=st.number_input("Safety Margin (dB)",min_value=0.0,step=0.5,format="%.2f",key="safety_margin_db")

with col_rise:
    st.subheader("Rise Time Budget")
    bit_rate_mbps=st.number_input("Bit Rate (Mbps)",min_value=1.0,step=100.0,format="%.2f",key="bit_rate_mbps")
    fmt=st.selectbox("Format",options=["NRZ","RZ"],key="fmt")
    tx_ns=st.number_input("Tx Rise Time (ns)",min_value=0.0,step=0.05,format="%.3f",key="tx_ns")
    rx_ns=st.number_input("Rx Rise Time (ns)",min_value=0.0,step=0.05,format="%.3f",key="rx_ns")
    dispersion_ps_nm_km=st.number_input("Chromatic Dispersion (ps/nm/km)",min_value=0.0,step=0.5,format="%.2f",key="dispersion_ps_nm_km")
    linewidth_nm=st.number_input("Source Linewidth (nm)",min_value=0.0,step=0.1,format="%.2f",key="linewidth_nm")
    modal_ns_km=st.number_input("Modal Dispersion (ns/km)",min_value=0.0,step=0.1,format="%.3f",key="modal_ns_km")

st.write("---")

if st.button("Calculate",type="primary"):
    errs=validate_inputs(tx_dbm=tx_dbm,rx_sens_dbm=rx_sens_dbm,length_km=length_km,
                         fiber_loss_db_km=fiber_loss_db_km,n_splices=n_splices,
                         splice_loss_db=splice_loss_db,n_connectors=n_connectors,
                         conn_loss_db=conn_loss_db,safety_margin_db=safety_margin_db,
                         tx_ns=tx_ns,rx_ns=rx_ns,bit_rate_mbps=bit_rate_mbps,
                         dispersion_ps_nm_km=dispersion_ps_nm_km,linewidth_nm=linewidth_nm,
                         modal_ns_km=modal_ns_km,fmt=fmt)
    if errs:
        for e in errs:
            st.error(e)
        st.stop()

    try:
        power_res=calculate_power_margin(tx_dbm=tx_dbm,rx_sens_dbm=rx_sens_dbm,
                                         length_km=length_km,fiber_loss_db_km=fiber_loss_db_km,
                                         n_splices=int(n_splices),splice_loss_db=splice_loss_db,
                                         n_connectors=int(n_connectors),conn_loss_db=conn_loss_db,
                                         safety_margin_db=safety_margin_db)
        rise_res=calculate_rise_time(tx_ns=tx_ns,rx_ns=rx_ns,length_km=length_km,
                                      bit_rate_mbps=bit_rate_mbps,dispersion_ps_nm_km=dispersion_ps_nm_km,
                                      linewidth_nm=linewidth_nm,modal_ns_km=modal_ns_km,fmt=fmt)
    except ValueError as e:
        st.error(f"Error: {e}")
        st.stop()

    both_ok=power_res["ok"] and rise_res["ok"]
    if both_ok:
        st.success("Link is FEASIBLE")
    else:
        failed=[]
        if not power_res["ok"]:
            failed.append("Power Budget")
        if not rise_res["ok"]:
            failed.append("Rise Time Budget")
        st.error(f"Link FAILED: {', '.join(failed)}")

    st.write("**Results:**")
    st.write(f"Total Optical Loss: **{power_res['total_loss_db']:.2f} dB**")
    st.write(f"Power Margin: **{power_res['margin_db']:.2f} dB** ({'PASS' if power_res['ok'] else 'FAIL'})")
    st.write(f"Fiber Rise Time: **{rise_res['fiber_ns']:.3f} ns**")
    st.write(f"System Rise Time: **{rise_res['system_ns']:.3f} ns** (limit: {rise_res['limit_ns']:.3f} ns) ({'PASS' if rise_res['ok'] else 'FAIL'})")

    st.subheader("Power Margin vs Link Length")
    fig=plot_margin_vs_length(calculate_power_margin_fn=calculate_power_margin,
                               tx_dbm=tx_dbm,rx_sens_dbm=rx_sens_dbm,length_km=length_km,
                               fiber_loss_db_km=fiber_loss_db_km,n_splices=int(n_splices),
                               splice_loss_db=splice_loss_db,n_connectors=int(n_connectors),
                               conn_loss_db=conn_loss_db,safety_margin_db=safety_margin_db)
    st.pyplot(fig)
    plt.close(fig)
