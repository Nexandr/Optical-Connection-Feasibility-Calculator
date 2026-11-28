_TOL=1e-9

def calculate_power_margin(tx_dbm,rx_sens_dbm,length_km,fiber_loss_db_km,
                           n_splices,splice_loss_db,n_connectors,
                           conn_loss_db,safety_margin_db=0):
    for name,value in (("length_km",length_km),
                        ("fiber_loss_db_km",fiber_loss_db_km),
                        ("n_splices",n_splices),
                        ("splice_loss_db",splice_loss_db),
                        ("n_connectors",n_connectors),
                        ("conn_loss_db",conn_loss_db),
                        ("safety_margin_db",safety_margin_db)):
        if value<0:
            raise ValueError(f"{name} must not be negative (got {value})")
    total_loss=(length_km*fiber_loss_db_km
                +n_splices*splice_loss_db
                +n_connectors*conn_loss_db
                +safety_margin_db)
    margin=tx_dbm-rx_sens_dbm-total_loss
    return {
        "total_loss_db":round(total_loss,2),
        "margin_db":round(margin,2),
        "ok":margin>=-_TOL,
    }
