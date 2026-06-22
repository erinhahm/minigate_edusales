# GitHub Pages 배포 가이드 (영업관리 대시보드)

> 이 폴더(`github_repo`) 전체를 GitHub 저장소로 올려 **GitHub Pages**로 배포하고,
> CSV/엑셀 직접 로드 + 온라인 편집 + Excel 자동 push까지 동작시키는 전체 절차입니다.

---

## 0. 구조 한눈에 보기

```
엑셀(.xlsx) ──push──▶ GitHub 저장소(data/)
                         │
              GitHub Actions: 엑셀→CSV 자동 변환
                         │
                    data/*.csv
                         │  raw.githubusercontent.com (공개=CORS 없음)
                         ▼
        GitHub Pages: index.html (조회·분석·온라인편집)
                         ▲
              온라인 편집 → GitHub API commit (토큰)
```

---

## 1. 저장소 만들고 올리기

### 방법 A — 웹 UI(가장 쉬움)
1. GitHub에서 **New repository** 생성(예: `sales-dashboard`). 공개(Public) 권장.
2. **Add file → Upload files** 로 이 폴더의 내용을 통째로 업로드
   (`index.html`, `data/`, `scripts/`, `.github/`, `README.md`, `docs/`).
3. Commit.

### 방법 B — git CLI
```bash
cd github_repo
git init
git add .
git commit -m "init: 영업관리 대시보드"
git branch -M main
git remote add origin https://github.com/{owner}/{repo}.git
git push -u origin main
```

---

## 2. GitHub Pages 켜기

1. 저장소 **Settings → Pages**.
2. **Build and deployment → Source: Deploy from a branch**.
3. **Branch: `main`**, 폴더 **`/(root)`** 선택 → Save.
4. 1~2분 후 상단에 게시 URL이 표시됩니다: `https://{owner}.github.io/{repo}/`.

---

## 3. 대시보드 사용

1. 게시 URL을 엽니다.
2. 상단에 **owner / repo / branch(main) / data 경로(data)** 입력.
3. **데이터 형식**: CSV(권장) 또는 엑셀 선택.
4. **연결** → 계약/예산/매출 탭에 데이터 표시.
5. **설정 저장**을 누르면 다음 방문 시 자동 연결.

> 공개 저장소면 토큰 없이 조회됩니다(raw 직접 로드, CORS 없음).

---

## 4. 온라인 편집 켜기 (선택)

1. GitHub → Settings → Developer settings → **Fine-grained tokens** 발급
   (해당 repo, **Contents: Read and write**).
2. 대시보드 상단 **편집용 토큰**에 붙여넣고 **토큰 기억**.
3. 표에서 **"온라인 편집"** → 값 수정 → **"GitHub에 저장"** → 커밋.
4. 수십 초 후 **새로고침**으로 반영 확인.

> 토큰은 브라우저(localStorage)에만 저장되며 어디에도 전송되지 않습니다(GitHub API 제외).

---

## 5. 엑셀 자동화 (선택)

- **엑셀 push 시 CSV 자동 변환**: `.github/workflows/xlsx-to-csv.yml` 이 이미 포함되어 있어,
  `data/*.xlsx`를 수정·push하면 자동으로 CSV가 갱신됩니다(Actions 권한: 기본 제공).
- **Excel 저장 시 자동 push**: `docs/PowerAutomate_GitHub_자동push.md` 절차로 구성.

---

## 6. CSV vs 엑셀 선택 가이드

| 항목 | CSV | 엑셀(.xlsx) |
|---|---|---|
| 로딩 속도 | 빠름 | 보통 |
| 온라인 편집 | ✅ 지원 | ✖ (로컬/Excel에서) |
| 원본 보존 | 변환본 | 원본 그대로 |
| 권장 | 일상 조회·편집 | 서식 포함 원본 보관 |

> 보통은 CSV로 운영하고, 엑셀 원본은 `data/`에 함께 보관하면 됩니다.

---

## 7. 자주 묻는 점

**Q. 비공개 저장소도 되나요?**
→ 됩니다. 단 raw 로드에 토큰이 필요합니다. 민감정보가 있으면 비공개 + 토큰 운영을 권장합니다.

**Q. 반영이 느려요.**
→ GitHub raw/Pages는 캐시가 있어 수십 초~1분 지연될 수 있습니다. 대시보드는 매 요청에 `?t=`를 붙여 캐시를 우회합니다.

**Q. 한글 파일명이 깨져요.**
→ 대시보드는 자동으로 URL 인코딩합니다. Power Automate에서는 `encodeUriComponent`를 사용하거나 파일명을 영문으로 두세요.

**Q. 여러 명이 편집하면?**
→ GitHub가 sha로 충돌을 감지합니다. 저장 실패 시 새로고침 후 다시 시도하세요(최신 sha 기준 재커밋).
