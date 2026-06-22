# Excel 저장 → GitHub 자동 push (Power Automate)

> 목표: SharePoint/OneDrive의 엑셀이 수정·저장되면, Power Automate가 **GitHub Contents API**로
> 해당 파일을 자동 커밋(push)한다. 그러면 GitHub Actions가 CSV를 자동 변환하고, 대시보드가 갱신된다.

```
[엑셀 수정·저장] → Power Automate(파일 수정 트리거)
   → 파일 콘텐츠 가져오기 → Base64 인코딩 → GitHub API PUT(commit)
   → GitHub Actions(xlsx→csv) → 대시보드가 raw CSV 로드 → 자동 갱신
```

---

## 1. 사전 준비

1. **GitHub Personal Access Token** 발급
   - GitHub → Settings → Developer settings → **Fine-grained tokens**
   - Repository access: 해당 저장소만
   - Permissions → **Contents: Read and write**
   - 토큰 문자열 복사(한 번만 표시됨).
2. 대상 저장소/경로 확인: `owner`, `repo`, `branch`(main), 파일 경로 `data/<파일명>.xlsx`.

---

## 2. Power Automate 흐름 구성 (파일 1개당 1 흐름, 총 3개)

### 트리거
- **SharePoint — 파일이 만들어지거나 수정되는 경우** (또는 OneDrive 트리거)
- 라이브러리/폴더: 엑셀이 있는 위치.

### 액션 ① 파일 콘텐츠 가져오기
- **SharePoint — 파일 콘텐츠 가져오기** (Get file content)
- 출력: 파일 바이트.

### 액션 ② Base64 변환
- **작성(Compose)** 액션, 식:
  ```
  base64(body('파일_콘텐츠_가져오기'))
  ```

### 액션 ③ 현재 파일 sha 조회 (HTTP GET)
- **HTTP** 액션
  - Method: `GET`
  - URI: `https://api.github.com/repos/{owner}/{repo}/contents/data/{파일명}.xlsx?ref=main`
  - Headers:
    - `Authorization: token {YOUR_TOKEN}`
    - `Accept: application/vnd.github+json`
    - `User-Agent: minigate-flow`
- 다음 액션에서 `body('HTTP_GET')?['sha']` 로 sha 사용.
  - (최초 생성이라 파일이 없으면 404가 날 수 있음 → "구성: 오류 시 계속 실행" 또는 조건 분기로 sha 없이 PUT)

### 액션 ④ 커밋 (HTTP PUT)
- **HTTP** 액션
  - Method: `PUT`
  - URI: `https://api.github.com/repos/{owner}/{repo}/contents/data/{파일명}.xlsx`
  - Headers:
    - `Authorization: token {YOUR_TOKEN}`
    - `Accept: application/vnd.github+json`
    - `User-Agent: minigate-flow`
  - Body(JSON):
    ```json
    {
      "message": "auto: update xlsx from Excel @ @{utcNow()}",
      "content": "@{outputs('Compose_Base64')}",
      "sha": "@{body('HTTP_GET')?['sha']}",
      "branch": "main"
    }
    ```
  - 최초 생성(파일 없음)일 때는 `"sha"` 라인을 제거해야 한다. 조건 분기로 처리:
    - 파일 있음(sha 존재) → sha 포함 PUT
    - 파일 없음 → sha 제외 PUT

### 파일별 매핑

| 흐름 | 트리거 엑셀 | GitHub 경로 |
|---|---|---|
| 흐름A | 미니게이트_영업계약관리.xlsx | data/미니게이트_영업계약관리.xlsx |
| 흐름B | 미니게이트_3개월예산추정.xlsx | data/미니게이트_3개월예산추정.xlsx |
| 흐름C | 미니게이트_매출Forecast_Actual.xlsx | data/미니게이트_매출Forecast_Actual.xlsx |

---

## 3. 동작 순서 정리

1. 영업담당자가 SharePoint 엑셀 수정·저장.
2. Power Automate가 파일을 Base64로 GitHub에 PUT(commit).
3. `data/*.xlsx` 변경 감지 → **GitHub Actions(xlsx-to-csv.yml)** 가 CSV 자동 생성·커밋.
4. 대시보드(GitHub Pages)가 raw CSV를 폴링 주기마다 로드 → 자동 갱신.

---

## 4. 한글 파일명 주의

- URI의 파일명에 한글이 있으면 **URL 인코딩**이 필요할 수 있다.
  - 식: `encodeUriComponent('미니게이트_영업계약관리.xlsx')`
  - 또는 파일명을 영문(`contracts.xlsx` 등)으로 두고 `scripts/xlsx_to_csv.py`의 매핑을 맞추면 가장 안전.

---

## 5. 대안: Office Script로 CSV를 직접 push

엑셀 → CSV 변환을 GitHub Actions 대신 Excel 쪽에서 처리하고 싶다면:
- Office Script로 시트를 CSV 문자열로 만든 뒤(이전 단계의 export 스크립트 응용),
  Power Automate HTTP PUT으로 `data/contracts.csv` 등을 직접 커밋.
- 이 경우 GitHub Actions 변환이 불필요. 대신 흐름이 파일 수만큼 늘어난다.

---

## 6. 보안

- 토큰은 Power Automate **보안 입력**으로 처리하고, 최소 권한(Contents R/W, 해당 repo 한정)만 부여.
- 토큰 만료일을 설정하고 주기적으로 회전.
- 민감정보가 있으면 저장소를 **비공개**로 두고, 대시보드 조회도 토큰으로 raw를 받게 한다.
