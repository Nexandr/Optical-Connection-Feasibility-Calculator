import math

def calculate_rise_time(tx_ns,rx_ns,length_km,bit_rate_mbps,
                        dispersion_ps_nm_km,linewidth_nm,
                        modal_ns_km=0.0,fmt="NRZ"):
    if bit_rate_mbps<=0:
        raise ValueError("bit_rate_mbps must be greater than 0.")
    if length_km<0:
        raise ValueError("length_km cannot be negative.")
    if tx_ns<0 or rx_ns<0:
        raise ValueError("tx_ns and rx_ns cannot be negative.")
    if linewidth_nm<0 or modal_ns_km<0:
        raise ValueError("linewidth_nm and modal_ns_km cannot be negative.")

    fmt_normalized=fmt.strip().upper()
    if fmt_normalized=="NRZ":
        format_factor=0.7
    elif fmt_normalized=="RZ":
        format_factor=0.35
    else:
        raise ValueError(f"Unsupported modulation format '{fmt}'. Use 'NRZ' or 'RZ'.")

    chromatic_ns=(abs(dispersion_ps_nm_km)*length_km*linewidth_nm)/1000.0
    modal_ns=modal_ns_km*length_km
    fiber_ns=math.sqrt(chromatic_ns**2+modal_ns**2)
    system_ns=math.sqrt(tx_ns**2+fiber_ns**2+rx_ns**2)
    bit_period_ns=1000.0/bit_rate_mbps
    limit_ns=format_factor*bit_period_ns

    return {
        "fiber_ns":fiber_ns,
        "system_ns":system_ns,
        "limit_ns":limit_ns,
        "ok":system_ns<=limit_ns,
    }


if __name__=="__main__":
    examples=[
        {
            "name":"Example 1: 1310 nm SMF, 10 km, 1000 Mbps NRZ",
            "args":dict(tx_ns=0.20,rx_ns=0.25,length_km=10.0,bit_rate_mbps=1000.0,
                        dispersion_ps_nm_km=3.5,linewidth_nm=2.0,modal_ns_km=0.0,fmt="NRZ"),
            "expected":(0.070,0.32771939,0.700,True),
        },
        {
            "name":"Example 2: 1550 nm SMF, 20 km, 2500 Mbps RZ",
            "args":dict(tx_ns=0.05,rx_ns=0.06,length_km=20.0,bit_rate_mbps=2500.0,
                        dispersion_ps_nm_km=17.0,linewidth_nm=0.2,modal_ns_km=0.0,fmt="RZ"),
            "expected":(0.068,0.10355675,0.140,True),
        },
        {
            "name":"Example 3: 850 nm MMF, 2 km, 1000 Mbps NRZ",
            "args":dict(tx_ns=0.25,rx_ns=0.30,length_km=2.0,bit_rate_mbps=1000.0,
                        dispersion_ps_nm_km=80.0,linewidth_nm=1.0,modal_ns_km=0.50,fmt="NRZ"),
            "expected":(1.01271911,1.08540315,0.700,False),
        },
    ]
    for ex in examples:
        res=calculate_rise_time(**ex["args"])
        exp_fiber,exp_sys,exp_lim,exp_ok=ex["expected"]
        assert math.isclose(res["fiber_ns"],exp_fiber,abs_tol=1e-6),res
        assert math.isclose(res["system_ns"],exp_sys,abs_tol=1e-6),res
        assert math.isclose(res["limit_ns"],exp_lim,abs_tol=1e-6),res
        assert res["ok"] is exp_ok,res
        print(f"[PASS] {ex['name']} -> fiber={res['fiber_ns']:.4f} ns, system={res['system_ns']:.4f} ns, limit={res['limit_ns']:.4f} ns, ok={res['ok']}")
