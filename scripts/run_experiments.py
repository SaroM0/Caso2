#!/usr/bin/env python3
import re
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BIN_DIR = ROOT / "bin"
SRC = ROOT / "src" / "ReferenciaGenerator.java"
SIM_JAR = ROOT / "Simulador" / "simulador.jar"
JAVA17 = "java"
JAVA21 = "/usr/lib/jvm/java-21-openjdk-amd64/bin/java"

REF_DIR = ROOT / "data" / "referencias"
OUT_DIR = ROOT / "data" / "resultados"
PLOT_FAULT_DIR = OUT_DIR / "graficas" / "fallas"
PLOT_TIME_DIR = OUT_DIR / "graficas" / "tiempo"

MATRIX_SIZES = [8, 16, 128]
PAGE_SIZES = [64, 256, 1024]
FRAMES = [4, 8, 16]
POLICIES = ["FIFO", "FIFOModified", "LRU"]

SUMMARY_RE = re.compile(r"Total accesos\s+(\d+)\s+Total fallos\s+(\d+)")


def run_cmd(cmd, cwd=ROOT):
    completed = subprocess.run(cmd, cwd=cwd, check=True, text=True, capture_output=True)
    return completed.stdout


def compile_generator():
    BIN_DIR.mkdir(parents=True, exist_ok=True)
    run_cmd([JAVA17, "-version"])
    run_cmd(["javac", "-d", str(BIN_DIR), str(SRC)])


def generate_reference(size, page_size):
    REF_DIR.mkdir(parents=True, exist_ok=True)
    ref = REF_DIR / f"refs_{size}x{size}_tp{page_size}.txt"
    if ref.exists():
        return ref
    run_cmd(
        [
            JAVA17,
            "-cp",
            str(BIN_DIR),
            "ReferenciaGenerator",
            str(size),
            str(size),
            str(size),
            str(size),
            str(page_size),
            str(ref),
        ]
    )
    return ref


def read_nr(ref_path):
    with ref_path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("NR="):
                return int(line.split("=", 1)[1].strip())
    raise RuntimeError(f"No se encontro NR en {ref_path}")


def run_simulator(reference_file, frames, policy):
    cmd = [JAVA21, "-jar", str(SIM_JAR), str(reference_file), str(frames), policy]
    process = subprocess.Popen(
        cmd,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )

    total_accesses = None
    total_faults = None

    assert process.stdout is not None
    for line in process.stdout:
        match = SUMMARY_RE.search(line)
        if match:
            total_accesses = int(match.group(1))
            total_faults = int(match.group(2))

    ret = process.wait()
    if ret != 0:
        raise RuntimeError(f"Simulador fallo con codigo {ret} para {reference_file}, {frames}, {policy}")

    if total_accesses is None or total_faults is None:
        raise RuntimeError(f"No se pudo parsear salida del simulador para {reference_file}, {frames}, {policy}")

    return total_accesses, total_faults


def build_dataframe():
    rows = []
    for size in MATRIX_SIZES:
        for page_size in PAGE_SIZES:
            ref = generate_reference(size, page_size)
            nr = read_nr(ref)
            for frames in FRAMES:
                for policy in POLICIES:
                    total_accesses, faults = run_simulator(ref, frames, policy)
                    hits = nr - faults
                    fault_rate = faults / nr
                    total_time_ns = nr * 100 + faults * 8_000_000
                    rows.append(
                        {
                            "matrix_size": size,
                            "page_size": page_size,
                            "frames": frames,
                            "policy": policy,
                            "nr": nr,
                            "sim_total_accesses": total_accesses,
                            "page_faults": faults,
                            "successful_accesses": hits,
                            "fault_rate": fault_rate,
                            "fault_rate_percent": fault_rate * 100,
                            "estimated_time_ns": total_time_ns,
                            "estimated_time_ms": total_time_ns / 1_000_000,
                            "reference_file": str(ref.relative_to(ROOT)),
                        }
                    )
                    print(
                        f"OK size={size} tp={page_size} marcos={frames} pol={policy} "
                        f"fallos={faults} tasa={fault_rate:.4f}"
                    )

    df = pd.DataFrame(rows)
    df.sort_values(["matrix_size", "page_size", "frames", "policy"], inplace=True)
    return df


def plot_faults(df):
    PLOT_FAULT_DIR.mkdir(parents=True, exist_ok=True)
    for size in MATRIX_SIZES:
        for page_size in PAGE_SIZES:
            subset = df[(df["matrix_size"] == size) & (df["page_size"] == page_size)]
            plt.figure(figsize=(8, 5))
            for policy in POLICIES:
                p = subset[subset["policy"] == policy].sort_values("frames")
                plt.plot(p["frames"], p["fault_rate_percent"], marker="o", label=policy)
            plt.title(f"Tasa de fallas - Matriz {size}x{size}, TP={page_size}")
            plt.xlabel("Numero de marcos")
            plt.ylabel("Tasa de fallas (%)")
            plt.grid(True, alpha=0.3)
            plt.legend()
            out = PLOT_FAULT_DIR / f"fallas_{size}x{size}_tp{page_size}.png"
            plt.tight_layout()
            plt.savefig(out, dpi=180)
            plt.close()


def plot_time(df):
    PLOT_TIME_DIR.mkdir(parents=True, exist_ok=True)
    for size in MATRIX_SIZES:
        for page_size in PAGE_SIZES:
            subset = df[(df["matrix_size"] == size) & (df["page_size"] == page_size)]
            plt.figure(figsize=(8, 5))
            for policy in POLICIES:
                p = subset[subset["policy"] == policy].sort_values("frames")
                plt.plot(p["frames"], p["estimated_time_ms"], marker="o", label=policy)
            plt.title(f"Tiempo estimado - Matriz {size}x{size}, TP={page_size}")
            plt.xlabel("Numero de marcos")
            plt.ylabel("Tiempo estimado (ms)")
            plt.grid(True, alpha=0.3)
            plt.legend()
            out = PLOT_TIME_DIR / f"tiempo_{size}x{size}_tp{page_size}.png"
            plt.tight_layout()
            plt.savefig(out, dpi=180)
            plt.close()


def export_tables(df):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUT_DIR / "resultados_81_escenarios.csv"
    xlsx_path = OUT_DIR / "resultados_81_escenarios.xlsx"
    stats_path = OUT_DIR / "resumen_metricas.csv"

    df.to_csv(csv_path, index=False)

    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="escenarios", index=False)

        pivot_faults = pd.pivot_table(
            df,
            values="page_faults",
            index=["matrix_size", "page_size", "frames"],
            columns=["policy"],
        )
        pivot_faults.to_excel(writer, sheet_name="fallos_pivot")

        pivot_time = pd.pivot_table(
            df,
            values="estimated_time_ms",
            index=["matrix_size", "page_size", "frames"],
            columns=["policy"],
        )
        pivot_time.to_excel(writer, sheet_name="tiempo_pivot")

    summary_rows = []
    for size in MATRIX_SIZES:
        for page_size in PAGE_SIZES:
            s = df[(df["matrix_size"] == size) & (df["page_size"] == page_size)]
            best = s.loc[s["page_faults"].idxmin()]
            worst = s.loc[s["page_faults"].idxmax()]
            summary_rows.append(
                {
                    "matrix_size": size,
                    "page_size": page_size,
                    "best_policy": best["policy"],
                    "best_frames": int(best["frames"]),
                    "best_faults": int(best["page_faults"]),
                    "worst_policy": worst["policy"],
                    "worst_frames": int(worst["frames"]),
                    "worst_faults": int(worst["page_faults"]),
                }
            )
    pd.DataFrame(summary_rows).to_csv(stats_path, index=False)


def main():
    compile_generator()
    df = build_dataframe()
    export_tables(df)
    plot_faults(df)
    plot_time(df)
    print("Resultados listos en data/resultados")


if __name__ == "__main__":
    main()
