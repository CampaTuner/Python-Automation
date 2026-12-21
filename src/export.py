from pathlib import Path
import pandas as pd

def export_dataframes(dataframes, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    exported = []
    for name, df in dataframes.items():
        path = output_dir / f"{name}.csv"
        df.to_csv(path, index=False, encoding="utf-8-sig")
        exported.append(path)
        print(f"Exported: {path}")
    return exported

def export_quality_reports(reports, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, report in reports.items():
        report.to_csv(output_dir / f"{name}_quality_report.csv", index=False)
