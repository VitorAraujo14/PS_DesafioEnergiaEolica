#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Plota Density adjusted wind speed (m/s) x Power (kW) para T2 e T3,
com filtros aplicados:
- 40 <= Wind direction (°) <= 100
- Blade angle (°) <= 5
- Power (kW) > 0

Mostra:
- Scatter plot para T2 e T3
- Linha de tendência linear (ajuste 1º grau) para cada usina
"""

import re
from pathlib import Path
from typing import Tuple, Dict, Optional
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


# ============== CONFIGURAÇÃO ==============
FILE_T2 = "Turbine_Data_Kelmarsh_2_2019-01-01_-_2020-01-01_229.csv"
FILE_T3 = "Turbine_Data_Kelmarsh_3_2019-01-01_-_2020-01-01_230.csv"

SAVE_FIG = True
FIG_NAME = "windspeed_vs_power_T2_T3_trend.png"


# ============== FUNÇÕES AUXILIARES ==============

def detect_header_and_sep(path: str, max_lines: int = 50) -> Tuple[int, str]:
    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        lines = [fh.readline() for _ in range(max_lines)]
    delims = [",", ";", "\t", "|"]
    for i, line in enumerate(lines):
        for d in delims:
            parts = line.strip().split(d)
            if len(parts) >= 5 and any(re.search(r"(power|wind|blade|speed|direction)", p, re.I) for p in parts):
                return i, d
    best_i, best_d, best_c = 0, ",", -1
    for i, line in enumerate(lines):
        for d in delims:
            c = line.count(d)
            if c > best_c:
                best_i, best_d, best_c = i, d, c
    return best_i, best_d


def load_csv(path: str) -> Tuple[pd.DataFrame, Dict]:
    header_idx, sep = detect_header_and_sep(path)
    for enc in ("utf-8", "utf-8-sig", "latin1"):
        try:
            df = pd.read_csv(path, engine="c", encoding=enc, sep=sep,
                             header=header_idx, low_memory=False)
            return df, {"encoding": enc, "sep": sep, "header_idx": header_idx}
        except Exception:
            try:
                df = pd.read_csv(path, engine="python", encoding=enc, sep=sep,
                                 header=header_idx)
                return df, {"encoding": enc, "sep": sep, "header_idx": header_idx}
            except Exception:
                continue
    raise RuntimeError(f"Falha ao ler {path}")


def _normalize(s: str) -> str:
    return re.sub(r"\s+", " ", str(s).strip().lower().replace("Â°", "°").replace("º", "°"))


def find_columns(df: pd.DataFrame) -> Dict[str, Optional[str]]:
    norm = {c: _normalize(c) for c in df.columns}
    m = {"blade": None, "power": None, "wind_speed": None, "wind_dir": None}

    for c, n in norm.items():
        if "blade angle" in n and "pitch position" in n:
            m["blade"] = c; break
    for c, n in norm.items():
        if "power" in n and "kw" in n:
            m["power"] = c; break
    for c, n in norm.items():
        if "density" in n and "adjusted" in n and "wind speed" in n:
            m["wind_speed"] = c; break
    for c, n in norm.items():
        if "wind direction" in n:
            m["wind_dir"] = c; break

    return m


def filter_dataframe(df: pd.DataFrame, m: Dict[str, str]) -> pd.DataFrame:
    d = df.copy()
    for key in m:
        if m[key] is not None:
            d[m[key]] = pd.to_numeric(d[m[key]], errors="coerce")

    mask = (
        (d[m["wind_dir"]].between(40, 100, inclusive="both")) &
        (d[m["blade"]] <= 5) &
        (d[m["power"]] > 0)
    )
    return d.loc[mask, [m["wind_speed"], m["power"]]].rename(
        columns={m["wind_speed"]: "Density adjusted wind speed (m/s)",
                 m["power"]: "Power (kW)"}
    )


# ============== PIPELINE & PLOT ==============

def prepare_series(path: str) -> pd.DataFrame:
    df, _ = load_csv(path)
    mapping = find_columns(df)
    return filter_dataframe(df, mapping)


def main():
    p2, p3 = Path(FILE_T2), Path(FILE_T3)
    data_t2 = prepare_series(str(p2))
    data_t3 = prepare_series(str(p3))

    plt.figure(figsize=(9, 6))

    # scatter
    plt.scatter(data_t2["Density adjusted wind speed (m/s)"],
                data_t2["Power (kW)"], s=10, alpha=0.3, label="T2 pontos")
    plt.scatter(data_t3["Density adjusted wind speed (m/s)"],
                data_t3["Power (kW)"], s=10, alpha=0.3, label="T3 pontos")

    # linha tendência T2
    x2 = data_t2["Density adjusted wind speed (m/s)"].values
    y2 = data_t2["Power (kW)"].values
    if len(x2) > 1:
        coef2 = np.polyfit(x2, y2, 1)
        poly2 = np.poly1d(coef2)
        xs = np.linspace(x2.min(), x2.max(), 200)
        plt.plot(xs, poly2(xs), "r-", lw=2, label="T2 tendência")

    # linha tendência T3
    x3 = data_t3["Density adjusted wind speed (m/s)"].values
    y3 = data_t3["Power (kW)"].values
    if len(x3) > 1:
        coef3 = np.polyfit(x3, y3, 1)
        poly3 = np.poly1d(coef3)
        xs = np.linspace(x3.min(), x3.max(), 200)
        plt.plot(xs, poly3(xs), "b-", lw=2, label="T3 tendência")

    plt.xlabel("Density adjusted wind speed (m/s)")
    plt.ylabel("Power (kW)")
    plt.title("Wind speed × Power — T2 vs T3")
    plt.grid(True, linestyle="--", linewidth=0.5, alpha=0.6)
    plt.legend()
    plt.tight_layout()

    if SAVE_FIG:
        plt.savefig(FIG_NAME, dpi=150)

    plt.show()


if __name__ == "__main__":
    main()
