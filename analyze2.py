
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# ============================================================
# НАСТРОЙКИ
# ============================================================

OUTPUT_DIR = "analysis_fig"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Все экспериментальные файлы
csv_files = {
    # 100 пользователей
    "base_100": "info/base_100.csv",
    "warmup_100": "info/worm_up_100.csv",
    "caching_100": "info/caching_100.csv",
    "threading_100": "info/thread_100.csv",
    "combo_100": "info/combo_100.csv",

    # 300 пользователей
    "base_300": "info/base_300.csv",
    "warmup_300": "info/worm_up_300.csv",
    "caching_300": "info/caching_300.csv",
    "threading_300": "info/tread_300.csv",
    "combo_300": "info/combo_300.csv",

    # 300 пользователей, 10 минут
    "base_300_10min": "info/10min_base_300.csv",
    "warmup_300_10min": "info/10min_worm_up_300.csv",
    "caching_300_10min": "info/10min_caching_300.csv",
    "threading_300_10min": "info/10min_tread_300.csv",
    "combo_300_10min": "info/10min_combo_300.csv",

    # 500 пользователей
    "base_500": "info/base_500.csv",
    "warmup_500": "info/worm_up_500.csv",
    "caching_500": "info/caching_500.csv",
    "threading_500": "info/thread_500.csv",
    "combo_500": "info/combo_500.csv",

    # 700 пользователей
    "base_700": "info/base_700.csv",
    "warmup_700": "info/worm_up_700.csv",
    "caching_700": "info/caching_700.csv",
    "threading_700": "info/thread_700.csv",
    "combo_700": "info/combo_700.csv",
}

method_names = {
    "base": "Base",
    "warmup": "Warm-up",
    "caching": "Caching",
    "threading": "Threading",
    "combo": "Combo",
}

colors = {
    "Base": "#d62728",
    "Warm-up": "#2ca02c",
    "Caching": "#ff7f0e",
    "Threading": "#1f77b4",
    "Combo": "#9467bd",
}

# ============================================================
# ЧТЕНИЕ И ОБРАБОТКА CSV
# ============================================================

results = []

for key, filename in csv_files.items():

    if not os.path.exists(filename):
        print(f"[SKIP] Файл не найден: {filename}")
        continue

    try:
        df = pd.read_csv(filename)

        if "Name" not in df.columns:
            print(f"[ERROR] Нет колонки Name: {filename}")
            continue

        row_data = df[df["Name"] == "/hash"]

        if row_data.empty:
            print(f"[ERROR] Endpoint /hash не найден: {filename}")
            continue

        row = row_data.iloc[0]

        # Определяем метод
        method_key = key.split("_")[0]
        method = method_names[method_key]

        # Определяем количество пользователей
        load = int(key.split("_")[1])

        # Длительность теста
        duration = "10 min" if "10min" in key else "Standard"

        request_count = row["Request Count"]
        failure_count = row["Failure Count"]

        error_rate = (
            failure_count / request_count * 100
            if request_count > 0 else 0
        )

        results.append({
            "ID": key,
            "Method": method,
            "Users": load,
            "Duration": duration,
            "Requests": request_count,
            "Failures": failure_count,
            "RPS": row["Requests/s"],
            "Avg": row["Average Response Time"],
            "P50": row["50%"],
            "P95": row["95%"],
            "P99": row["99%"],
            "P99.9": row["99.9%"],
            "Max": row["100%"],
            "Error Rate": error_rate,
        })

        print(f"[OK] {filename}")

    except Exception as e:
        print(f"[ERROR] {filename}: {e}")

# ============================================================
# ОБЩАЯ ТАБЛИЦА
# ============================================================

df_results = pd.DataFrame(results)

if df_results.empty:
    raise RuntimeError("Нет данных для анализа. Проверь пути к CSV.")

df_results = df_results.sort_values(
    by=["Users", "Method", "Duration"]
)

print("\n" + "=" * 120)
print("COMPLETE EXPERIMENTAL RESULTS")
print("=" * 120)

print(df_results.to_string(index=False))

print("=" * 120)

df_results.to_csv(
    f"{OUTPUT_DIR}/all_experiments.csv",
    index=False
)

# ============================================================
# НАСТРОЙКА ГРАФИКОВ
# ============================================================

plt.style.use("seaborn-v0_8-whitegrid")
sns.set_palette("husl")

metrics = {
    "RPS": "Throughput (Requests per Second)",
    "Avg": "Average Response Time (ms)",
    "P50": "Median Latency (P50, ms)",
    "P95": "95th Percentile Latency (ms)",
    "P99": "99th Percentile Latency (ms)",
    "P99.9": "99.9th Percentile Latency (ms)",
    "Max": "Maximum Response Time (ms)",
    "Error Rate": "Error Rate (%)",
}

# ============================================================
# 1. СРАВНЕНИЕ ВСЕХ ЭКСПЕРИМЕНТОВ
# ============================================================

for metric, title in metrics.items():

    plt.figure(figsize=(17, 8))

    plot_df = df_results.copy()

    bar_colors = [
        colors[m] for m in plot_df["Method"]
    ]

    bars = plt.bar(
        plot_df["ID"],
        plot_df[metric],
        color=bar_colors
    )

    plt.title(title, fontsize=16, pad=20)
    plt.ylabel(title, fontsize=12)
    plt.xlabel("Experimental Configuration", fontsize=12)

    plt.xticks(rotation=65, ha="right")
    plt.grid(axis="y", alpha=0.3)

    for bar in bars:
        height = bar.get_height()

        if pd.notna(height):
            plt.text(
                bar.get_x() + bar.get_width() / 2,
                height,
                f"{height:.2f}",
                ha="center",
                va="bottom",
                fontsize=7
            )

    plt.tight_layout()

    plt.savefig(
        f"{OUTPUT_DIR}/{metric.lower().replace(' ', '_')}_all.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

# ============================================================
# 2. СРАВНЕНИЕ МЕТОДОВ ПРИ РАЗНОЙ НАГРУЗКЕ
# ============================================================

for metric in ["RPS", "Avg", "P95", "P99", "Error Rate"]:

    plt.figure(figsize=(13, 7))

    sns.lineplot(
        data=df_results[df_results["Duration"] == "Standard"],
        x="Users",
        y=metric,
        hue="Method",
        style="Method",
        markers=True,
        dashes=False,
        linewidth=2.5,
        markersize=9,
        palette=colors
    )

    plt.title(
        f"{metrics[metric]} vs Number of Users",
        fontsize=15
    )

    plt.xlabel("Number of Concurrent Users")
    plt.ylabel(metrics[metric])

    plt.xticks([100, 300, 500, 700])
    plt.grid(alpha=0.3)
    plt.legend(title="Optimization Method")

    plt.tight_layout()

    plt.savefig(
        f"{OUTPUT_DIR}/{metric.lower()}_scalability.png",
        dpi=300
    )

    plt.close()

# ============================================================
# 3. СРАВНЕНИЕ 500 И 700 ПОЛЬЗОВАТЕЛЕЙ
# ============================================================

high_load = df_results[
    df_results["Users"].isin([500, 700])
]

for metric in ["RPS", "Avg", "P95", "P99", "Max"]:

    plt.figure(figsize=(12, 7))

    sns.barplot(
        data=high_load,
        x="Method",
        y=metric,
        hue="Users",
        errorbar=None
    )

    plt.title(
        f"{metrics[metric]}: 500 vs 700 Users",
        fontsize=15
    )

    plt.ylabel(metrics[metric])
    plt.xlabel("Optimization Method")

    plt.tight_layout()

    plt.savefig(
        f"{OUTPUT_DIR}/{metric.lower()}_500_vs_700.png",
        dpi=300
    )

    plt.close()

# ============================================================
# 4. КОРРЕЛЯЦИОННАЯ МАТРИЦА
# ============================================================

corr_columns = [
    "Users",
    "Requests",
    "RPS",
    "Avg",
    "P50",
    "P95",
    "P99",
    "P99.9",
    "Max",
    "Error Rate",
]

corr_matrix = df_results[corr_columns].corr(
    method="spearman"
)

plt.figure(figsize=(12, 9))

sns.heatmap(
    corr_matrix,
    annot=True,
    cmap="coolwarm",
    center=0,
    fmt=".2f",
    square=True,
    linewidths=0.5
)

plt.title(
    "Spearman Correlation Matrix",
    fontsize=16,
    pad=20
)

plt.tight_layout()

plt.savefig(
    f"{OUTPUT_DIR}/correlation_heatmap.png",
    dpi=300
)

plt.close()

# ============================================================
# 5. ИТОГОВЫЕ РЕЗУЛЬТАТЫ
# ============================================================

print("\n" + "=" * 80)
print("BEST RESULTS BY LOAD")
print("=" * 80)

for users in sorted(df_results["Users"].unique()):

    subset = df_results[
        (df_results["Users"] == users) &
        (df_results["Duration"] == "Standard")
    ]

    if subset.empty:
        continue

    print(f"\nLOAD: {users} USERS")

    best_latency = subset.loc[subset["Avg"].idxmin()]
    best_rps = subset.loc[subset["RPS"].idxmax()]
    best_p99 = subset.loc[subset["P99"].idxmin()]

    print(
        f"Best Average Latency: "
        f"{best_latency['Method']} ({best_latency['Avg']:.2f} ms)"
    )

    print(
        f"Best Throughput: "
        f"{best_rps['Method']} ({best_rps['RPS']:.2f} RPS)"
    )

    print(
        f"Best P99: "
        f"{best_p99['Method']} ({best_p99['P99']:.2f} ms)"
    )

print("\n" + "=" * 80)
print(f"Analysis completed. Results saved to: {os.path.abspath(OUTPUT_DIR)}")
print("=" * 80)
