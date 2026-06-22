# 미니게이트 영업관리 대시보드 (GitHub Pages)

영업계약·예산·매출 데이터를 **GitHub Pages**에서 조회·분석하고, **온라인에서 직접 편집**할 수 있는 대시보드입니다.
데이터는 **CSV와 엑셀(.xlsx)** 둘 다 지원하며, 엑셀이 push되면 **GitHub Actions가 자동으로 CSV를 갱신**합니다.

## 빠른 시작

1. 이 저장소를 GitHub에 올립니다(공개 권장 — raw 직접 로드, CORS 없음).
2. **Settings → Pages → Build and deployment → Branch: `main` / `(root)`** 저장.
3. 잠시 후 `https://{owner}.github.io/{repo}/` 로 대시보드가 열립니다.
4. 화면 상단에 `owner` / `repo`를 입력하고 **"연결"** → 데이터가 표시됩니다.

## 폴더 구조

```
.
├─ index.html                  # 대시보드 (조회·분석·온라인 편집)
├─ data/
│  ├─ 미니게이트_영업계약관리.xlsx        # 엑셀 원본
│  ├─ 미니게이트_3개월예산추정.xlsx
│  ├─ 미니게이트_매출Forecast_Actual.xlsx
│  ├─ contracts.csv            # ↓ 자동 생성되는 CSV (대시보드가 읽음)
│  ├─ budget_summary.csv  / budget_detail.csv
│  └─ forecast_summary.csv / forecast_monthly.csv / forecast_quarterly.csv
├─ scripts/
│  └─ xlsx_to_csv.py           # 엑셀 → CSV 변환
├─ .github/workflows/
│  └─ xlsx-to-csv.yml          # 엑셀 push 시 CSV 자동 변환
└─ docs/                       # 가이드 문서
```

## 데이터 갱신 방법 (SharePoint 불필요)

### A. 온라인에서 직접 편집 (브라우저)
- 대시보드에서 **"온라인 편집"** → 표를 고치고 **"GitHub에 저장"**.
- GitHub **토큰**(Contents: Read/Write) 필요. 토큰은 브라우저에만 저장됩니다.

### B. 드래그&드롭 업로드 ⭐
- 로컬 Excel에서 작업한 `data/*.xlsx`를 대시보드 상단 **드롭 영역에 끌어다 놓기**.
- "엑셀+CSV 변환 업로드"를 선택하면 엑셀 원본과 CSV가 함께 커밋됩니다.
- 자세히: `docs/SharePoint없이_GitHub만으로_운영.md`.

### C. 엑셀을 직접 push (git)
- `data/*.xlsx`를 commit/push → **GitHub Actions가 자동으로 CSV 변환·커밋**.

### D. (선택) Excel 저장 시 자동 push
- SharePoint/OneDrive를 쓰는 경우만. `docs/PowerAutomate_GitHub_자동push.md` 참고.

## 데이터 형식 전환

대시보드 상단 **데이터 형식**에서 선택:
- **CSV**: 빠르고 가벼움, **온라인 편집 지원**(권장).
- **엑셀(.xlsx)**: 원본 그대로 읽음(편집은 로컬/Excel에서).

## 엑셀 구조 규칙 (유지 필요)

| 데이터 | 시트 | 헤더 키워드 |
|---|---|---|
| 계약 | `04_계약` | `계약번호` |
| 예산 | `00_예산_요약` / `01_예산_상세` | `대분류` / `세부 항목` |
| 매출 | `00_매출_대시보드` / `01_매출_월별` / `02_매출_분기별` | `세그먼트` |

시트명·헤더 라벨만 유지하면 행 추가/값 변경은 자유입니다.

## 보안

- 토큰은 절대 저장소에 커밋하지 마세요. 대시보드는 토큰을 브라우저(localStorage)에만 보관합니다.
- 민감정보(사업자번호·계좌)가 있으면 **비공개 저장소**를 쓰고, 조회 시에도 토큰으로 raw를 받도록 운영하세요(공개 raw는 토큰 없이 노출됨).
