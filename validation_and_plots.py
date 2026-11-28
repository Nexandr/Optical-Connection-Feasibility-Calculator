import math
from typing import Callable,List
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def _is_finite_number(value)->bool:
    return isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value)


def validate_inputs(tx_dbm,rx_sens_dbm,length_km,fiber_loss_db_km,
                    n_splices,splice_loss_db,n_connectors,conn_loss_db,
                    safety_margin_db,tx_ns,rx_ns,bit_rate_mbps,
                    dispersion_ps_nm_km,linewidth_nm,modal_ns_km,
                    fmt)->List[str]:
    errors:List[str]=[]
    numeric_fields={
        "Transmitter Power (dBm)":tx_dbm,
        "Receiver Sensitivity (dBm)":rx_sens_dbm,
        "Fiber Link Length (km)":length_km,
        "Fiber Attenuation (dB/km)":fiber_loss_db_km,
        "Number of Splices":n_splices,
        "Loss per Splice (dB)":splice_loss_db,
        "Number of Connectors":n_connectors,
        "Loss per Connector (dB)":conn_loss_db,
        "Safety Margin (dB)":safety_margin_db,
        "Transmitter Rise Time (ns)":tx_ns,
        "Receiver Rise Time (ns)":rx_ns,
        "Bit Rate (Mbps)":bit_rate_mbps,
        "Chromatic Dispersion (ps/(nm·km))":dispersion_ps_nm_km,
        "Source Spectral Linewidth (nm)":linewidth_nm,
        "Modal Dispersion (ns/km)":modal_ns_km,
    }
    for label,val in numeric_fields.items():
        if not _is_finite_number(val):
            errors.append(f"{label} must be a valid finite number.")
    if errors:
        return errors
    if length_km<0:
        errors.append("Fiber link length cannot be negative. Enter 0 km or greater.")
    if bit_rate_mbps<=0:
        errors.append("Bit rate must be greater than 0 Mbps.")
    if fiber_loss_db_km<0:
        errors.append("Fiber attenuation (dB/km) cannot be negative.")
    if n_splices<0 or int(n_splices)!=n_splices:
        errors.append("Number of splices must be a non-negative whole number.")
    if splice_loss_db<0:
        errors.append("Loss per splice (dB) cannot be negative.")
    if n_connectors<0 or int(n_connectors)!=n_connectors:
        errors.append("Number of connectors must be a non-negative whole number.")
    if conn_loss_db<0:
        errors.append("Loss per connector (dB) cannot be negative.")
    if safety_margin_db<0:
        errors.append("Safety margin (dB) cannot be negative.")
    if tx_ns<0:
        errors.append("Transmitter rise time (ns) cannot be negative.")
    if rx_ns<0:
        errors.append("Receiver rise time (ns) cannot be negative.")
    if linewidth_nm<0:
        errors.append("Source spectral linewidth (nm) cannot be negative.")
    if modal_ns_km<0:
        errors.append("Modal dispersion (ns/km) cannot be negative.")
    if not isinstance(fmt,str) or fmt.strip().upper() not in ("NRZ","RZ"):
        errors.append("Modulation format must be either 'NRZ' or 'RZ'.")
    return errors


def plot_margin_vs_length(calculate_power_margin_fn:Callable,tx_dbm,rx_sens_dbm,
                          length_km,fiber_loss_db_km,n_splices,splice_loss_db,
                          n_connectors,conn_loss_db,safety_margin_db=0.0)->plt.Figure:
    fixed_losses=n_splices*splice_loss_db+n_connectors*conn_loss_db+safety_margin_db
    available_fiber_budget=(tx_dbm-rx_sens_dbm)-fixed_losses
    max_feasible_km=None
    if fiber_loss_db_km>0 and available_fiber_budget>=0:
        max_feasible_km=available_fiber_budget/fiber_loss_db_km
    span_candidates=[20.0,length_km*1.5]
    if max_feasible_km is not None and max_feasible_km<500.0:
        span_candidates.append(max_feasible_km*1.25)
    max_length=max(span_candidates)
    if max_length<=0:
        max_length=20.0
    lengths=np.linspace(0.0,max_length,200)
    margins=np.array([
        calculate_power_margin_fn(
            tx_dbm=tx_dbm,rx_sens_dbm=rx_sens_dbm,length_km=float(L),
            fiber_loss_db_km=fiber_loss_db_km,n_splices=int(n_splices),
            splice_loss_db=splice_loss_db,n_connectors=int(n_connectors),
            conn_loss_db=conn_loss_db,safety_margin_db=safety_margin_db,
        )["margin_db"]
        for L in lengths
    ])
    current_res=calculate_power_margin_fn(
        tx_dbm=tx_dbm,rx_sens_dbm=rx_sens_dbm,length_km=float(length_km),
        fiber_loss_db_km=fiber_loss_db_km,n_splices=int(n_splices),
        splice_loss_db=splice_loss_db,n_connectors=int(n_connectors),
        conn_loss_db=conn_loss_db,safety_margin_db=safety_margin_db,
    )
    current_margin=current_res["margin_db"]
    fig,ax=plt.subplots(figsize=(8.5,4.5),dpi=110)
    ax.plot(lengths,margins,color="#1f77b4",linewidth=2.2,label="Power Margin (dB)")
    ax.fill_between(lengths,margins,0,where=(margins>=0),interpolate=True,
                    color="#2ca02c",alpha=0.12,label="Feasible (>= 0 dB)")
    ax.fill_between(lengths,margins,0,where=(margins<0),interpolate=True,
                    color="#d62728",alpha=0.12,label="Infeasible (< 0 dB)")
    ax.axhline(0.0,color="#d62728",linestyle="--",linewidth=1.6,label="0 dB limit")
    if max_feasible_km is not None and 0<=max_feasible_km<=max_length:
        ax.axvline(max_feasible_km,color="#7f7f7f",linestyle=":",linewidth=1.2)
        ax.scatter([max_feasible_km],[0.0],color="#444444",zorder=5,s=45)
        ax.annotate(f"Max L ≈ {max_feasible_km:.1f} km",xy=(max_feasible_km,0.0),
                    xytext=(8,10),textcoords="offset points",fontsize=8.5,color="#333333")
    point_color="#2ca02c" if current_res["ok"] else "#d62728"
    ax.scatter([length_km],[current_margin],color=point_color,edgecolors="black",
               linewidths=0.9,s=75,zorder=6,
               label=f"Current Link ({length_km:.1f} km, {current_margin:.2f} dB)")
    ax.set_title("Power Margin vs. Link Length",fontsize=12,fontweight="bold",pad=10)
    ax.set_xlabel("Link Length (km)",fontsize=10)
    ax.set_ylabel("Power Margin (dB)",fontsize=10)
    ax.grid(True,linestyle="--",alpha=0.35)
    ax.legend(loc="best",fontsize=8.5,framealpha=0.9)
    fig.tight_layout()
    return fig
