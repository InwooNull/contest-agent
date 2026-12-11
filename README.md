<div align="center">

# contest-agent

**공모전 찾기부터 제출까지 도와주는 Claude Code 에이전트**

<img src="https://img.shields.io/badge/Claude%20Code-agent-D97757" alt="Claude Code" />
<img src="https://img.shields.io/badge/Claude-Pro%20%2F%20Max%20구독만-D97757" alt="Claude subscription only" />
<img src="https://img.shields.io/badge/HWP%20%2F%20HWPX-지원-1E88E5" alt="HWP support" />
<img src="https://img.shields.io/badge/Node.js-LTS-339933?logo=nodedotjs&logoColor=white" alt="Node.js" />

[빠른 시작](#빠른-시작) · [이렇게 말하면 됩니다](#이렇게-말하면-됩니다) · [6단계 흐름](#6단계-흐름) · [설치 자세히](#설치-자세히)

</div>

---

분야에 상관없이 공모전 준비를 돕습니다. 공모전을 찾고, 요강을 읽고, 아이디어를 내고, 기획서를 쓰고, 모의 심사를 받고, 제출 서류까지 만듭니다.
**Claude 구독(Pro/Max)만으로 동작합니다.** 유료 API나 유료 서비스는 쓰지 않습니다.

## 빠른 시작

1. [Node.js](https://nodejs.org) LTS 버전 설치
2. 이 저장소를 받아서 Claude Code로 열기
   ```bash
   git clone https://github.com/InwooNull/contest-agent
   cd contest-agent
   claude
   ```
3. "이 폴더를 신뢰하시겠습니까?"에서 신뢰를 누르고, 플러그인 설치 제안이 뜨면 설치
4. 바로 말로 시키기: `12월 마감 대학생 IT 공모전 찾아줘`

## 이렇게 말하면 됩니다

스킬과 서브에이전트는 상황에 맞게 알아서 불려 나옵니다.

```
IT나 아이디어 분야로 12월 안에 마감하는 대학생 공모전 찾아줘. 개인으로 할 거야.
이 공모전 시작하자: https://www.wevity.com/...
배경 조사하고 아이디어 후보 4개 뽑아줘.
2번 아이디어로 기획서 초안 써주고 심사위원들한테 채점받아서 고쳐줘.
제출 체크리스트랑 마감 역산 일정 만들어줘.
```

직접 부르고 싶으면 `/rubric-parser`처럼 슬래시 명령으로도 됩니다.

## 6단계 흐름

| 단계 | 스킬 | 하는 일 |
|:-:|---|---|
| 1 | `contest-scout` | 조건에 맞는 공모전 찾고 추천 |
| 2 | `rubric-parser` | 요강을 읽고 심사 기준과 배점 정리 |
| 3 | `idea-generator` | 심사 기준에서 거꾸로 생각해 아이디어 내기 |
| 4 | `proposal-writer` | 기획서, 대본 등 초안 쓰기 |
| 5 | `judge` / `judge-codex` | 심사위원 역할로 배점대로 채점 |
| 6 | `submission-manager` | 서류 PDF 만들기, 서명, 접수, 결과 확인 |

공모전마다 `contests/<이름>/` 폴더가 생기고 진행 상황, 요강 분석, 아이디어, 초안, 채점 결과, 제출본이 차례로 쌓입니다. 이 폴더는 git에 올라가지 않습니다.

<details>
<summary>공모전 폴더 예시</summary>

```
contests/2026-관광데이터/
├── 00_진행상황.md        현재 단계, 내 결정, 다음 할 일
├── 00_공고/              공고문, 요강, 첨부 양식
├── rubric.json           요강 분석 결과
├── 01_리서치.md          배경 자료, 지난 수상작 (출처 포함)
├── 02_아이디어.md        아이디어 후보와 선택
├── 03_초안.md            초안 (03_초안_v2.md …)
├── 04_심사결과.md        채점 결과 요약
├── 05_제출체크리스트.md
├── 06_영상/              영상 제출물이 있을 때만
└── 08_제출/              서류 PDF, 폼 문구, 최종본, 접수 캡처
```

</details>

## 주요 기능

- **한글 문서**: 한글 프로그램 없이 `.hwp`, `.hwpx` 요강을 읽고 심사 기준 표를 뽑습니다. 지정 양식은 복사본에 채워 넣습니다. (hwp-mcp)
- **제출 서류**: 채운 양식을 PDF로 바꾸고 `(서명)` 자리에 서명 이미지를 넣습니다. 프린터 설정이 필요 없습니다. (`tools/`)
- **교차 심사**: Claude가 쓴 글을 Claude만 채점하면 후할 수 있어서, OpenAI Codex에게도 같은 기준으로 채점을 맡깁니다. 둘 다 지적한 약점부터 고칩니다. (선택)
- **영상 제작**: 영상 제출물이 있으면 Remotion으로 코드 기반 영상을 만듭니다. (선택)
- **접수 자동화**: Claude in Chrome으로 구글폼, 드라이브, 메일 접수를 내 크롬 계정으로 진행합니다. 제출 버튼 직전에 멈추고, "제출"이라고 말해야 접수합니다. (선택)
- **기억**: 공모전이 끝날 때마다 결과와 반복된 약점을 `contests/_나의_공모전_노트.md`에 쌓고, 다음 공모전에서 먼저 읽습니다.

## 설치 자세히

<details>
<summary>연결되는 도구 전체 목록</summary>

| 종류 | 이름 | 하는 일 | 설치 |
|---|---|---|---|
| 직접 만든 스킬 | contest-scout 외 4개 | 공모전 6단계 | 포함됨 |
| 서브에이전트 | researcher, judge | 조사, 모의 심사 | 포함됨 |
| 서브에이전트 | judge-codex | Codex로 교차 채점 | 선택 |
| 공용 스크립트 | `tools/` | HWP→PDF, 서명, 입력 글 대조 | `pip install pymupdf pillow` |
| 공식 스킬 | document-skills | PDF·Word·PPT·Excel 읽고 만들기 | 자동 |
| 공식 스킬 | example-skills | 포스터, 웹 데모 등 | 자동 |
| MCP | Playwright | 공모전 사이트 읽기 | 자동 (Node.js 필요) |
| MCP | hwp-mcp | 한글 문서 읽기·채우기 | 자동 (Node.js 필요) |
| MCP | Notion | 일정·체크리스트 | 선택 |
| 브라우저 확장 | Claude in Chrome | 로그인이 필요한 접수 | 선택 |
| 외부 스킬 | Remotion | 영상 제작 | 선택 |

</details>

<details>
<summary>플러그인 설치 제안이 안 뜰 때</summary>

```
/plugin marketplace add anthropics/skills
/plugin install document-skills@anthropic-agent-skills
/plugin install example-skills@anthropic-agent-skills
```

공식 스킬은 라이선스 때문에 폴더에 복사하지 않고 `settings.json`에서 플러그인으로 연결합니다.

</details>

<details>
<summary>선택 기능 설치</summary>

- **제출 서류 도구**: Python 3와 `pip install pymupdf pillow`. PDF 변환에는 Edge나 Chrome을 씁니다. 서명 이미지는 `contests/_서명/`, 인적 사항은 `contests/사람정보/`에 둡니다 (git에 안 올라감).
- **교차 심사**: [Codex CLI](https://github.com/openai/codex) 설치 후 `codex login`. 없으면 judge 결과만으로 진행합니다.
- **영상**: 폴더에서 `npx skills add remotion-dev/skills`. 처음 쓸 때 `/remotion-license`로 조건을 확인하세요. 공모전이 AI 영상을 금지하면 쓰지 않습니다.
- **Claude in Chrome**: 크롬 웹스토어에서 Claude 확장 설치 후 Claude Code와 연결.
- **Notion**: Claude Code에서 `/mcp` → notion → 브라우저 로그인. 안 쓰면 `.mcp.json`에서 지워도 됩니다.

설치 확인은 `/mcp`(연결된 MCP)와 `/plugin`(설치된 플러그인)으로 합니다.
hwp-mcp가 실패로 보이면 처음 내려받는 중일 수 있으니 `/mcp`에서 다시 연결해 보세요.

</details>

## 사용량 아끼기

- 서브에이전트는 한 번에 하나씩 돌립니다.
- 쓰기 → 채점 → 고치기는 최대 2번까지만 합니다.
- 공고 PDF를 `contests/<폴더>/00_공고/`에 직접 넣어 두면 웹 검색이 줄어듭니다.
- 한도에 자주 걸리면 judge, researcher의 `model:`을 `haiku`로 바꿔 보세요.

## 고쳐 쓰기

| 바꾸고 싶은 것 | 파일 |
|---|---|
| 에이전트 규칙 | `CLAUDE.md` |
| 단계별 방법 | `.claude/skills/*/SKILL.md` |
| 심사위원, 조사원 | `.claude/agents/*.md` |
| 분야 전문가 추가 | `.claude/agents/`에 새 파일 |
