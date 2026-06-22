"""
data/ 폴더의 엑셀 파일을 대시보드용 CSV로 변환합니다.
GitHub Actions(xlsx-to-csv.yml)에서 자동 실행되며, 로컬에서도 동일하게 동작합니다.

엑셀의 핵심 시트만 CSV로 추출하고, 수식은 계산된 캐시값으로 저장합니다.
(Excel/Excel Online에서 저장한 .xlsx는 캐시값을 포함하므로 data_only로 읽힙니다.)
"""
from openpyxl import load_workbook
import csv, os, sys

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

# (엑셀파일, [(시트, 출력CSV), ...])
EXPORTS = {
    "미니게이트_영업계약관리.xlsx": [("04_계약", "contracts.csv")],
    "미니게이트_3개월예산추정.xlsx": [
        ("00_예산_요약", "budget_summary.csv"),
        ("01_예산_상세", "budget_detail.csv"),
    ],
    "미니게이트_매출Forecast_Actual.xlsx": [
        ("00_매출_대시보드", "forecast_summary.csv"),
        ("01_매출_월별", "forecast_monthly.csv"),
        ("02_매출_분기별", "forecast_quarterly.csv"),
    ],
}


def fmt(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return str(v)
    return v


def convert():
    converted = 0
    for xlsx, sheets in EXPORTS.items():
        path = os.path.join(DATA_DIR, xlsx)
        if not os.path.exists(path):
            print(f"[skip] {xlsx} 없음")
            continue
        wb = load_workbook(path, data_only=True)
        for sheet, out in sheets:
            if sheet not in wb.sheetnames:
                print(f"[warn] {xlsx} 에 시트 {sheet} 없음")
                continue
            ws = wb[sheet]
            out_path = os.path.join(DATA_DIR, out)
            with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                for r in range(1, ws.max_row + 1):
                    row = [fmt(ws.cell(r, c).value) for c in range(1, ws.max_column + 1)]
                    if all(x == "" for x in row):
                        continue
                    w.writerow(row)
            print(f"[ok] {out}")
            converted += 1
    print(f"완료: {converted}개 CSV 생성")


if __name__ == "__main__":
    convert()
