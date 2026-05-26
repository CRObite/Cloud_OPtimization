import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import numpy as np

# ------------------- НАСТРОЙКИ -------------------
# Папка для сохранения графиков
OUTPUT_DIR = "analysis_fig"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Список всех файлов (имена должны точно совпадать с твоими)
csv_files = {
    "base_100": "info/base_100.csv",
    "worm_up_100": "info/worm_up_100.csv",
    "caching_100": "info/caching_100.csv",
    "thread_100": "info/thread_100.csv",
    "combo_100": "info/combo_100.csv",

    "base_300": "info/base_300.csv",
    "worm_up_300": "info/worm_up_300.csv",
    "tread_300": "info/tread_300.csv",
    "caching_300": "info/caching_300.csv",
    "combo300": "info/combo_300.csv",

    "10min_base_300": "info/10min_base_300.csv",
    "10min_worm_up_300": "info/10min_worm_up_300.csv",
    "10min_tread_300": "info/10min_tread_300.csv",
    "10min_caching_300": "info/10min_caching_300.csv",
    "10min_combo_300": "info/10min_combo_300.csv",
}

# Названия версий для графиков
version_names = {
    "base_100": "Базовая (100)",
    "worm_up_100": "Warm-up (100)",
    "caching_100": "Кэширование (100)",
    "thread_100": "Потоки (100)",
    "combo_100": "Комбо (100)",

    "base_300": "Базовая (300)",
    "worm_up_300": "Warm-up (300)",
    "tread_300": "Потоки (300)",
    "caching_300": "Кэширование (300)",
    "combo300": "Комбо (300)",

    "10min_base_300": "Базовая (300, 10мин)",
    "10min_worm_up_300": "Warm-up (300, 10мин)",
    "10min_tread_300": "Потоки (300, 10мин)",
    "10min_caching_300": "Кэширование (300, 10мин)",
    "10min_combo_300": "Комбо (300, 10мин)",
}

# Цвета для каждой версии
colors = {
    "Базовая": "#d62728",
    "Warm-up": "#2ca02c",
    "Потоки": "#1f77b4",
    "Кэширование": "#ff7f0e",
    "Комбо": "#9467bd",
}

# ------------------- ЧТЕНИЕ ДАННЫХ -------------------
results = []

for key, filename in csv_files.items():
    if not os.path.exists(filename):
        print(f"Файл не найден: {filename}")
        continue
    
    df = pd.read_csv(filename)
    row = df[df["Name"] == "/hash"].iloc[0]
    
    load = 100 if "100" in key else 300
    duration = "10мин" if "10min" in key else "5мин"
    
    results.append({
        "Версия": key,
        "Название": version_names[key],
        "Нагрузка": load,
        "Длительность": duration,
        "RPS": round(row["Requests/s"], 2),
        "Ошибок %": round(row["Failure Count"] / row["Request Count"] * 100, 2),
        "P50": int(row["50%"]),
        "P95": int(row["95%"]),
        "P99": int(row["99%"]),
        "P99.9": int(row["99.9%"]),
        "Max": int(row["100%"]),
    })

df_results = pd.DataFrame(results)

# ------------------- КОНСОЛЬНАЯ ТАБЛИЦА -------------------
print("\n" + "="*100)
print("ПОЛНОЕ СРАВНЕНИЕ ВСЕХ ЭКСПЕРИМЕНТОВ")
print("="*100)
print(df_results.to_string(index=False))
print("="*100 + "\n")

# ------------------- ГРАФИКИ -------------------
plt.style.use('seaborn-v0_8-bright')
sns.set_palette("husl")

metrics = ["RPS", "Ошибок %", "P50", "P95", "P99", "P99.9", "Max"]
titles = {
    "RPS": "Пропускная способность (RPS)",
    "Ошибок %": "Процент ошибок (%)",
    "P50": "Медианная задержка (P50, мс)",
    "P95": "95-й перцентиль (P95, мс)",
    "P99": "99-й перцентиль (P99, мс)",
    "P99.9": "99.9-й перцентиль (P99.9, мс)",
    "Max": "Максимальная задержка (холодный старт, мс)",
}

for metric in metrics:
    plt.figure(figsize=(14, 7))
    bars = plt.bar(df_results["Название"], df_results[metric], 
                   color=[colors.get(v.split()[0], "#808080") for v in df_results["Название"]])
    plt.title(titles[metric], fontsize=16, pad=20)
    plt.ylabel(titles[metric].split("(")[0], fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.grid(axis='y', alpha=0.3)
    
    # Подписываем значения над столбцами
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                 f'{height}', ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/{metric.lower()}_comparison.png", dpi=300, bbox_inches='tight')
    plt.close()

# ------------------- КОРРЕЛЯЦИОННАЯ МАТРИЦА -------------------
corr_data = df_results.copy()
corr_data["Load_num"] = corr_data["Нагрузка"]
corr_data["Version_num"] = corr_data["Версия"].astype("category").cat.codes

corr_matrix = corr_data[["RPS", "Ошибок %", "P50", "P95", "P99", "P99.9", "Max", "Load_num", "Version_num"]].corr()

plt.figure(figsize=(10, 8))
sns.heatmap(corr_matrix, annot=True, cmap="coolwarm", center=0, fmt=".2f",
            square=True, linewidths=.5, cbar_kws={"shrink": .8})
plt.title("Корреляционная матрица метрик производительности", fontsize=16, pad=20)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/correlation_heatmap.png", dpi=300, bbox_inches='tight')
plt.close()

print(f"Все графики сохранены в папку: {os.path.abspath(OUTPUT_DIR)}")
print("Готово! Вставляй в работу — будет шикарно!")