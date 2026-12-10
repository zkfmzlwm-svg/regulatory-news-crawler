# regulatory-news-crawler

해외 주요 의약품 규제 뉴스를 수집 → 화면에서 원하는 기사만 체크 → 한국어 요약으로 정리해주는 **데스크톱 프로그램**.
API 키나 별도 서버 없이, `python app.py` 하나로 바로 창이 뜨는 개별 프로그램 형태로 동작합니다.

현재 버전: **v0.13** (변경 내역은 [CHANGELOG.md](CHANGELOG.md))

## 버전 관리

- 0.1 → 0.2 → 0.3 … 순으로 올리며, **공식 사용 전까지는 0.x** 로 운영합니다.
- 버전 값은 `src/__init__.py` 의 `__version__` 한 곳에서 관리합니다 (프로그램 창 제목, `python main.py --version`, Release 이름에 반영).
- 버전을 올릴 때: `__version__` 수정 + `CHANGELOG.md` 에 항목 추가.

## 동작 흐름

1. 기사 수집 : `config/sources.yaml` 에 등록된 사이트(FDA, EMA, MHRA, Health Canada, TGA, WHO, RAPS, FDA Map, NMPA(중국) 뉴스·의약품 공고·뉴스레터, PMDA·MHLW(일본), ICH(뉴스·가이드라인), EC(유럽 집행위원회), PIC/S, APIC, GMPAI(국내 가이드라인 한글판 개정 소식) 등 기본 제공 + 직접 추가한 사이트)에서 **수집 실행 시점 기준 최근 21일(3주) 이내 발행된 기사**만 수집해 로컬 DB(`data/articles.db`)에 저장 (발행일을 알 수 없는 기사는 제외하지 않고 포함)
   - 일부 사이트(FDA What's New, RAPS, Endpoints, GMP Compliance)는 목록에 최근 몇십 건만 보여줘서, 오래 수집하지 않으면 그 사이 기사가 빠질 수 있습니다. 이런 경우 수집 결과에 `⚠ … 사이 기사는 빠졌을 수 있음` 으로 표시되니 **며칠에 한 번(FDA 는 가능하면 매일) 수집**하세요. 한 번 수집한 기사는 DB 에 계속 남습니다.
2. 목록 표에서 원하는 기사의 '선택' 칸을 클릭해 체크
3. 체크한 기사만 원문을 가져와 요약 생성 (md/txt/docx 파일로 저장 + 화면에도 표시)

## 설치

```bash
pip install -r requirements.txt
```

Windows의 python.org 배포판에는 tkinter(GUI 라이브러리)가 기본 포함되어 있어 추가 설치가 필요 없습니다.
(Linux에서 `ModuleNotFoundError: No module named 'tkinter'` 가 나오면 `sudo apt install python3-tk` 로 설치)

## 실행하기

```bash
python app.py
```

바로 프로그램 창이 뜹니다. 브라우저나 서버가 필요 없습니다.

- 상단 툴바: "🔄 기사 수집" 버튼, 키워드 검색, 출처 필터, "요약 안 한 것만" / "신규만" 필터, "사이트 관리"
- 표의 **'선택' 칸을 클릭**해 요약할 기사를 고르고(다시 클릭하면 해제), **제목을 더블클릭**하면 원문이 브라우저로 열립니다
  - 표 맨 위 '선택' 제목을 누르면 지금 화면에 보이는 기사 전체 선택/해제, "선택 모두 해제" 버튼으로 초기화
  - 검색어·출처를 바꿔도 앞서 고른 기사는 선택된 채로 남으므로, 여러 번 검색해서 모은 뒤 한 번에 요약할 수 있습니다 (목록에 안 보이는 선택 건수는 아래에 표시)
- 제목은 **제목(원문)** / **제목(국문)** 두 칸으로 표시됩니다. 국문 제목은 무료 번역으로 제목만 단순 번역한 것이며, 처음 보이는 기사는 잠시 뒤 채워집니다 (키워드 검색은 국문 제목도 찾음)
- 수집 직후 새로 들어온 기사는 **노란색**으로 표시되고, "신규만" 을 체크하면 신규 기사만 볼 수 있습니다
- 기사 목록과 결과창 사이 경계선을 마우스로 끌어 크기를 조절할 수 있습니다
- 요약 버튼 세 가지 (**모두 API 키가 필요 없습니다**):
  - **🤖 Claude 요약 (구독)** — 내 PC 의 Claude Code 로 본문을 읽고 핵심 3~5줄 + 시사점으로 재구성한 한국어 요약 (아래 [Claude 요약 설정](#claude-요약-설정) 참고)
  - **🌍 번역 요약 (무료)** — Google 번역(비공식)으로 문장을 한국어로 번역
  - **🆓 단순 요약 (영어)** — 번역 없이 원문 문장을 그대로 추출
- **개별 웹페이지 요약**: 상단 "웹페이지 주소" 칸에 URL을 넣고 "🌍 이 페이지 번역 요약" 또는 "🆓 이 페이지 요약 (영어)" 를 누르면, 수집 목록에 없는 페이지도 본문을 바로 요약 (Enter = 번역 요약)
- 요약 결과가 창 안에 바로 표시되고, "📋 결과 복사"(메일·문서에 붙여넣기), "📁 다른 이름으로 저장"(md/txt/docx), "📂 저장 폴더 열기" 버튼 제공
- "사이트 관리" 버튼으로 등록된 사이트 확인, 사용/중지 전환(더블클릭), 삭제, RSS 사이트 추가

## 터미널(CLI)로 사용하기

화면 없이 스크립트/자동화로 쓰고 싶을 때는 `main.py` 를 씁니다.

```bash
# 1) 기사 수집 (기본: 최근 21일 이내 발행분)
python main.py crawl
python main.py crawl --days 7    # 기간 변경 (0 이면 기간 제한 없음)

# 2) 목록 확인 (번호, 체크상태, 날짜, 출처, 제목)
python main.py list
python main.py list --source "FDA - Press Announcements" --keyword biosimilar

# 3) 원하는 기사 체크 (콤마/범위 지원)
python main.py check 1,3,5-8

# 4) 체크된 기사 요약 생성
python main.py summarize                  # 기본값: 무료 번역(한국어)
python main.py summarize --mode simple    # 번역 없이 원문 문장만 추출
python main.py summarize --mode claude    # Claude Code(구독)로 한국어 요약
# 특정 파일로 저장
python main.py summarize --output output/my_summary.md
```

요약이 끝나면 대상 기사의 체크는 자동 해제되고 `요약됨` 표시가 붙습니다(`--keep-checked` 로 유지 가능).

`app.py`(화면)와 `main.py`(터미널)는 같은 데이터(`data/articles.db`)를 공유하므로 섞어서 써도 됩니다.

## 내가 지정하는 사이트 추가하기

화면에서: "사이트 관리" 버튼 → 이름/태그/RSS URL 입력 후 "추가".

터미널에서, RSS가 있는 사이트:

```bash
python main.py add-source --name "My Site" --url "https://example.com/rss.xml" --type rss
```

RSS가 없는 사이트는 목록 페이지의 CSS 선택자를 지정해 스크래핑합니다:

```bash
python main.py add-source --name "My Site" --url "https://example.com/news" --type html \
  --item-selector "div.news-item" \
  --title-selector "h2.title a" \
  --date-selector "span.date"
```

`config/sources.yaml` 을 직접 열어 수정해도 됩니다.

목록이 여러 쪽으로 나뉜 사이트는 url 에 `{page}` 를 넣고 `pages`(최대 쪽수), `page_start`(첫 쪽 번호, 기본 1)를 지정하면
수집 기간(21일)보다 오래된 기사가 나올 때까지 쪽을 넘겨가며 수집합니다 (예: Health Canada 설정 참고).
첫 쪽만 주소 규칙이 다른 사이트(`news.html`, `news_2.html` …)는 `first_page_url` 에 첫 쪽 주소를 따로 적습니다 (예: NMPA 설정 참고).

## 요약 서식

각 기사는 아래 형태로 정리됩니다.

```
1. [FDA] FDA Approves New Generic Drug Pathway Rule
- (번역되었거나 원문 그대로인) 문장 불릿...
- 링크: URL
```

- 번호, `[태그]`(출처), 제목(원문 영문 그대로), 마지막 `- 링크:` 줄은 프로그램이 자동으로 채웁니다.
- 본문 불릿은 선택한 모드에 따라 채워집니다. 단순 추출·무료 번역은 원문 문장을 그대로(또는 번역해서) 나열하고, Claude 요약은 내용을 재구성해 핵심 3~5줄과 `- 시사점:` 줄을 씁니다.
- `config/summary_format.yaml` 의 `output_format: md | txt | docx` 로 저장 형식을 바꿀 수 있습니다.

## Claude 요약 설정

**🤖 Claude 요약 (구독)** 은 내 PC 에 설치된 [Claude Code](https://code.claude.com/docs) 를 실행해 요약합니다.
API 키 없이 본인 Claude 구독(Pro/Max 등) 로그인으로 동작하고, 사용량은 구독 한도에서 차감됩니다.

1. Claude Code 설치 (Windows PowerShell):
   ```powershell
   irm https://claude.ai/install.ps1 | iex
   ```
2. 명령 프롬프트에서 `claude` 를 한 번 실행해 본인 Claude 계정으로 로그인
3. 이 프로그램에서 기사를 고르고 **🤖 Claude 요약 (구독)** 클릭

- 기사 3건씩 동시에 요약하며, 기사당 10~20초 정도 걸립니다. 너무 긴 본문은 앞 3만 자만 보냅니다.
- `ANTHROPIC_API_KEY` 환경변수가 있어도 쓰지 않습니다 (API 과금 대신 구독 로그인 사용).
- Claude 는 파일 읽기·웹 검색 없이 프로그램이 가져온 기사 본문만 보고 요약합니다.
- `config/summary_format.yaml` 의 `claude_model` 로 모델(sonnet/opus/haiku)을, `claude_prompt` 로 요약 지시문을 바꿀 수 있습니다.
- 회사 PC 에서 개인 Claude 계정을 쓰는 것이 사내 보안 규정에 맞는지는 미리 확인하세요 (보내는 내용은 공개된 뉴스 원문입니다).

## 다른 사람과 공유하기

이 프로그램은 서버 없이 각자의 컴퓨터에서 실행하는 방식입니다. 다른 사람에게 전달하려면:

1. 이 저장소를 공유(또는 GitHub 링크 전달)
2. 상대방이 `pip install -r requirements.txt` 후 `python app.py` 실행

가장 쉬운 방법: GitHub 저장소의 **Releases** 에서 최신 `regulatory-news-crawler.exe` 를 내려받으면 됩니다.
기본 브랜치에 변경이 머지될 때마다 GitHub Actions(`.github/workflows/build-exe.yml`)가 Windows 에서 자동으로 빌드해 Releases 에 올립니다.
(작업 브랜치에 push 하면 빌드 확인만 하고 Releases 에는 올리지 않습니다. 그 exe 는 Actions 실행 결과의 Artifacts 에서 받을 수 있습니다)
(Actions 탭 > "Build Windows EXE" > "Run workflow" 로 수동 빌드도 가능)

직접 빌드하려면 [PyInstaller](https://pyinstaller.org/) 를 씁니다.
Windows PowerShell 에서 저장소 폴더로 이동한 뒤 (한 줄로 입력):

```powershell
pip install pyinstaller
pyinstaller --onefile --windowed --name regulatory-news-crawler --add-data "config;config" --collect-data trafilatura --collect-data justext --collect-all curl_cffi app.py
```

- `dist\regulatory-news-crawler.exe` 가 생성되며, 이 파일 하나만 전달하면 더블클릭으로 실행됩니다.
- 처음 실행하면 exe 옆에 `config/`(사이트 목록·서식), `data/`(수집한 기사 DB), `output/`(요약 파일) 폴더가 자동으로 생깁니다. 사이트 목록을 바꾸려면 exe 옆 `config/sources.yaml` 을 수정하세요.
- 새 버전 exe 로 바꾸면 기본 제공 사이트의 주소·설정이 기존 `config/sources.yaml` 에 자동으로 반영됩니다(v0.6~). 사용/중지 설정과 직접 추가한 사이트는 그대로 유지되고, 바뀌기 전 파일은 `config/sources.yaml.bak` 으로 남습니다. 기본 사이트의 주소를 직접 고쳐 쓰고 있었다면 새 기본값으로 덮어써지니 참고하세요.
- `--add-data`, `--collect-data`, `--collect-all curl_cffi` 옵션을 빼면 기본 설정이 빠지거나 본문 추출 라이브러리가 동작하지 않아 요약이 실패하니 꼭 포함하세요.

## 참고

- 이 프로그램은 API 키나 결제 등록이 전혀 필요 없습니다. "🌍 번역 요약"은 무료 번역 엔드포인트(Google 비공식 2곳 → MyMemory)를 차례로 시도하며, 하나가 차단되면 자동으로 다음 것을 씁니다. 모두 실패하면 해당 기사만 원문 + "(번역 실패)"로 표시되고 나머지는 정상 처리됩니다.
- "기사 수집"이 끝나면 아래 결과창에 **사이트별 수집 결과**(✔ 성공 건수 / ✖ 실패 사유 / △ 0건 / ⚠ 누락 가능 구간)가 표시됩니다. 한 사이트가 막혀도 나머지는 정상 수집됩니다.
- FDA·TGA 는 봇 차단(Akamai)이 있어 `curl_cffi` 로 실제 브라우저처럼 접속합니다. `pip install -r requirements.txt` 로 꼭 함께 설치하세요(없으면 FDA·TGA 가 HTTP 401/403 으로 실패).
- MHLW(일본 후생노동성)는 영문 사이트가 없어 일본어 새 소식 중 의약품 관련 제목만 수집합니다. 번역 요약에서는 일본어 제목을 번역해 첫 줄에 붙이고, 단순 요약(영어)에서는 일본어 문장이 그대로 나옵니다. MHLW RSS 이용 조건상 받은 정보를 홈페이지·메일매거진으로 재배포하는 것은 금지되어 있습니다.
- NMPA(중국) 뉴스레터는 1~2달에 한 번 나오는 PDF 라 평소에는 △ '기간 내 기사 없음' 이 정상입니다. PDF 안의 글자가 그림(외곽선)으로 되어 있어 본문 요약은 되지 않고, 요약하면 링크에서 직접 확인하라는 안내만 나옵니다.
- FiercePharma 기사 본문과 Endpoints 기사 본문은 각각 Cloudflare 차단·유료 구독벽 때문에 가져올 수 없어, RSS 에 있는 짧은 요약문으로 대신 요약됩니다.
- ✖ 실패나 △ 0건이 계속되는 사이트는 주소가 바뀌었거나 구조가 맞지 않는 것이니, `config/sources.yaml` 의 URL(또는 html 선택자)을 갱신하세요. 사이트별 결과를 알려주시면 고칠 수 있습니다.
