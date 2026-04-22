# Wanted Design System — 참조 가이드

> Wanted Lab(원티드랩)의 공식 디자인 시스템. Korean career platform (Wanted, Wanted Space, Wanted Gigs, Wanted OneID, AI Review, LaaS) 전반에 적용.  
> 소스 파일: `Wanted Design System/colors_and_type.css` · `Wanted Design System/assets/` · `Wanted Design System/preview/`

---

## 1. 브랜드 성격

| 항목 | 내용 |
|------|------|
| **언어** | 한국어 기본, 영어·일본어 지원 |
| **톤** | 차분하고 직접적, 유틸리티 우선. 시스템 문자열은 정중-격식체(—합니다), UI는 따뜻한 정중체(—해요) |
| **이모지** | 절대 사용 안 함. 아이콘, 색, 형태로 대체 |
| **숫자 형식** | 천 단위 구분: `5,000원`. 날짜: `2025. 11. 6.`. 기간: en-dash `2월 13일(화) – 4월 15일(수)` |
| **뱃지 케이싱** | `NEW`, `BETA`만 대문자 허용. 나머지 레이블은 PascalCase |
| **미학** | 페이퍼 화이트 + 코발트 블루 원 포인트. 텍스처 없음. 일러스트 없음. 둥근 모서리 강조 |

---

## 2. 폰트

### 패밀리

```css
--font-sans:    "Pretendard", "Pretendard JP", -apple-system, "Noto Sans KR", sans-serif;
--font-display: "Wanted Sans", "Pretendard", sans-serif;   /* 로고, 72px 히어로 한정 */
--font-mono:    "SF Mono", "JetBrains Mono", Menlo, Consolas, monospace;
```

- **Pretendard** — 9개 정적 OTF 가중치, `Wanted Design System/fonts/`에 내장
- **Pretendard JP** — 상용 라이선스 필요 (일본어 kana 고품질 필요 시)
- **Wanted Sans** — 워드마크 전용. 미제공 시 Pretendard로 폴백

### 가중치 파일 매핑

| weight | 이름 | 파일 |
|--------|------|------|
| 100 | Thin | `Pretendard-Thin.otf` |
| 200 | ExtraLight | `Pretendard-ExtraLight.otf` |
| 300 | Light | `Pretendard-Light.otf` |
| 400 | Regular | `Pretendard-Regular.otf` |
| 500 | Medium | `Pretendard-Medium.otf` |
| 600 | SemiBold | `Pretendard-SemiBold.otf` |
| 700 | Bold | `Pretendard-Bold.otf` |
| 800 | ExtraBold | `Pretendard-ExtraBold.otf` |
| 900 | Black | `Pretendard-Black.otf` |

> 실무 주력 가중치: **500 (본문), 600 (강조), 700 (제목)**. 800·900은 Display 전용.

---

## 3. 컬러 시스템

### 3.1 원자 컬러 (Atomic)

```
중립 (Neutral)
  --c-black      rgb(0,0,0)
  --c-white      rgb(255,255,255)
  --c-gray-50    #F7F7F8   (페이지 배경)
  --c-gray-100   #F4F4F5
  --c-gray-200   #DBDCDF
  --c-gray-300   #C2C4C8
  --c-gray-400   #AEB0B6
  --c-gray-500   #989BA2
  --c-gray-600   #70737C   (보더 기준색)
  --c-gray-700   #37383C
  --c-gray-800   #2E2F33
  --c-gray-900   #1B1C1E
  --c-gray-950   #171719   (기본 텍스트 베이스)

브랜드 (Brand Blue)
  --c-blue-50    #EAF2FE   (연한 배경)
  --c-blue-300   #3385FF
  --c-blue-500   #0066FF   ← 프라이머리 액션 (핵심)
  --c-blue-600   #005EEB   (hover)
  --c-blue-700   #005CEB   (pressed)

보조 (Accent)
  --c-violet-50  #F0ECFE
  --c-violet-500 #9747FF   (프리미엄, Accent/Plus)
  --c-violet-600 #6541F2
  --c-red-500    #FF4242   (위험/삭제/뱃지)
  --c-green-500  #00BF40   (성공/성장)
  --c-teal-500   #0098B2   (정보)
  --c-yellow-400 #FFE812   (카카오 전용)
```

### 3.2 시맨틱 컬러 (Semantic) — Light mode 기본

```
배경 (Background)
  --bg-base       white          페이지 기본 배경
  --bg-subtle     #F7F7F8        섹션·카드 뒤 배경
  --bg-muted      rgba(112,115,124,.05)  호버 레이어
  --bg-elevated   white          플로팅 카드·모달
  --bg-inverse    #171719        다크 역전 표면

  --bg-primary          #0066FF  (프라이머리 버튼 배경)
  --bg-primary-hover    #005EEB
  --bg-primary-subtle   #EAF2FE  (연한 프라이머리 배경)
  --bg-danger           #FF4242
  --bg-success          #00BF40

전경/텍스트 (Foreground)
  --fg-strong      #000000               제목
  --fg-normal      #171719               본문
  --fg-neutral     rgba(46,47,51,.88)    2차 본문
  --fg-alternative rgba(55,56,60,.61)    캡션·보조
  --fg-assistive   rgba(55,56,60,.28)    비활성·플레이스홀더
  --fg-on-primary  white                 버튼 위 텍스트
  --fg-inverse     white                 역전 표면 위 텍스트

  --fg-primary  #0066FF   링크·선택
  --fg-danger   #FF4242
  --fg-success  #00BF40
  --fg-info     #0098B2
  --fg-accent   #9747FF

선/보더 (Line)
  --line-subtle   rgba(112,115,124,.16)  카드 기본 테두리
  --line-normal   rgba(112,115,124,.22)  일반 구분선
  --line-strong   rgba(112,115,124,.40)  강조 구분선
  --line-inverse  rgba(255,255,255,.18)  다크 표면 위

오버레이 (Overlay)
  --overlay-dim   rgba(0,0,0,.40)        모달 스크림
```

### 3.3 다크 모드

`<html data-theme="dark">` 또는 `.dark` 클래스로 활성화.

```
--bg-base       rgb(20,25,30)
--bg-subtle     #1B1C1E
--bg-elevated   #1B1C1E
--fg-strong     white
--fg-normal     rgba(255,255,255,.92)
--fg-neutral    rgba(255,255,255,.72)
--fg-alternative rgba(255,255,255,.52)
--fg-assistive  rgba(255,255,255,.28)
--line-subtle   rgba(255,255,255,.10)
--line-normal   rgba(255,255,255,.16)
--line-strong   rgba(255,255,255,.28)
```

---

## 4. 타이포그래피

CSS 클래스로 바로 사용 가능 (`colors_and_type.css` 로드 후).

### Display — 마케팅/히어로 헤드라인

| 클래스 | size / lh | tracking | 용도 |
|--------|-----------|----------|------|
| `.ds-display-2xl` | 72px / 1.25 | -2.7% | 최상위 히어로 |
| `.ds-display-xl` | 56px / 1.286 | -3.2% | 대형 섹션 제목 |
| `.ds-display-lg` | 36px / 1.334 | -2.7% | 페이지 제목 (= h1) |

### Title — UI 섹션 헤드

| 클래스 | size / lh | tracking | 용도 |
|--------|-----------|----------|------|
| `.ds-title-xl` | 28px / 1.358 | -2.4% | 모달/드로어 제목 (= h2) |
| `.ds-title-lg` | 24px / 1.334 | -2.3% | 카드 그룹 제목 (= h3) |
| `.ds-title-md` | 20px / 1.40 | -1.0% | 섹션 소제목 (= h4) |
| `.ds-title-sm` | 18px / 1.445 | — | 리스트 헤더 |

### Label — 버튼·탭·레이블 (weight 700)

| 클래스 | size / lh | tracking |
|--------|-----------|----------|
| `.ds-label-lg` | 17px / 1.412 | — |
| `.ds-label-md` | 16px / 1.50 | +0.6% |
| `.ds-label-sm` | 14px / 1.429 | +1.5% |
| `.ds-label-xs` | 12px / 1.334 | +2.5% |

### Body — 본문 (weight 500)

| 클래스 | size / lh | tracking |
|--------|-----------|----------|
| `.ds-body-lg` | 16px / 1.50 | +0.6% |
| `.ds-body-md` | 15px / 1.467 | +1.0% |
| `.ds-body-sm` | 14px / 1.429 | +1.5% |

### Caption — 보조 텍스트 (weight 500, fg-alternative)

| 클래스 | size / lh | tracking |
|--------|-----------|----------|
| `.ds-caption-lg` | 13px / 1.385 | +1.9% |
| `.ds-caption-md` | 12px / 1.334 | +2.5% |
| `.ds-caption-sm` | 11px / 1.273 | +3.1% |

### Mono
| 클래스 | size / lh |
|--------|-----------|
| `.ds-mono-sm` | 12px / 1.40 |

> **규칙:** 제목 계열(Display·Title)은 tracking 음수(타이트), 본문 계열(Body·Label·Caption)은 양수(여유). 전자는 weight 700, 후자 본문은 500.

---

## 5. 스페이싱

4px 기반 배수 스케일.

| 토큰 | 값 | 주 용도 |
|------|----|---------|
| `--space-1` | 2px | 극소 갭 |
| `--space-2` | 4px | 아이콘 내부 패딩 |
| `--space-3` | 8px | 컴포넌트 내부 소형 갭 |
| `--space-4` | 12px | 버튼 상하 패딩 |
| `--space-5` | 16px | 표준 컴포넌트 패딩 |
| `--space-6` | 20px | — |
| `--space-7` | 24px | 카드 패딩, 섹션 내부 간격 |
| `--space-8` | 32px | 섹션 간격 |
| `--space-9` | 48px | 큰 섹션 |
| `--space-10` | 64px | 페이지 레벨 여백 |
| `--space-11` | 96px | 대형 영역 |
| `--space-12` | 128px | 최대 수직 리듬 |

**컴포넌트 가터:** 8 / 16 / 24px.  
**레이아웃 캔버스:** 데스크톱 max-width 1280px, 모바일 390px.

---

## 6. 모서리 반경 (Border Radius)

| 토큰 | 값 | 사용처 |
|------|----|--------|
| `--radius-xs` | 4px | 태그 배경, 소형 뱃지 |
| `--radius-sm` | 8px | 체크박스, 소형 아이콘 컨테이너 |
| `--radius-md` | 12px | 버튼(기본), 인풋, 선택 칩 |
| `--radius-lg` | 16px | 카드(모바일), 드롭다운 |
| `--radius-xl` | 24px | 카드(데스크톱 소형) |
| `--radius-2xl` | 32px | 대형 카드, 시트 |
| `--radius-3xl` | 64px | 최대 컨테이너, 섹션 프레임 |
| `--radius-full` | 9999px | 필 버튼, 아바타, 스위치 |

---

## 7. 그림자 (Shadow)

모두 `rgba(23,23,23, α)` 기반. 컬러 그림자 없음.

| 토큰 | 값 | 사용처 |
|------|----|--------|
| `--shadow-xs` | `0 1px 2px rgba(23,23,23,.06)` | 인풋 미세 부각 |
| `--shadow-sm` | `0 2px 6px rgba(23,23,23,.07)` | 드롭다운 |
| `--shadow-md` | `0 4px 16px rgba(23,23,23,.08)` | 팝오버 |
| `--shadow-lg` | `0 12px 32px rgba(23,23,23,.10)` | 플로팅 카드 |
| `--shadow-xl` | `0 24px 48px rgba(23,23,23,.12)` | 모달 |

기본 카드: 그림자 없음(테두리 사용). Elevated 카드: `--shadow-lg`.

---

## 8. 컴포넌트 스펙

### 8.1 버튼 (Button)

```css
/* 공통 */
font: 700 16px/1 var(--font-sans);
letter-spacing: .006em;
border: 0;
cursor: pointer;
padding: 12px 20px;       /* medium */
border-radius: 12px;

/* 사이즈 */
.sm  → padding: 8px 14px;  font-size: 14px; border-radius: 10px;
.lg  → padding: 16px 24px; font-size: 17px; border-radius: 14px;
.pill → border-radius: 9999px;
```

| 변형 | background | color | 비고 |
|------|------------|-------|------|
| **primary** | `#0066FF` | `#fff` | 주요 액션 |
| **primary-hover** | `#005EEB` | `#fff` | |
| **secondary** | `#F4F4F5` | `#171719` | 보조 액션 |
| **outline** | transparent | `#171719` | border: `1px solid rgba(112,115,124,.22)` |
| **danger** | `#FF4242` | `#fff` | 삭제/위험 |
| **disabled** | `#0066FF` | `#fff` | `opacity: 0.4; pointer-events: none` |

### 8.2 인풋 (Input)

```css
font: 500 16px/1.4 var(--font-sans);
letter-spacing: .006em;
border: 1px solid rgba(112,115,124,.22);
background: #fff;
color: #171719;
padding: 13px 14px;
border-radius: 12px;
outline: none;

/* Focus */
border-color: #0066FF;
box-shadow: 0 0 0 3px rgba(0,102,255,.12);

/* Error */
border-color: #FF4242;
box-shadow: 0 0 0 3px rgba(255,66,66,.12);
```

- **라벨:** `font: 700 13px/1; color: var(--fg-strong); letter-spacing: .019em`
- **도움말/에러 메시지:** `font: 500 12px/1.3; color: var(--fg-alternative)` / 에러 시 `#FF4242`

### 8.3 카드 (Card)

```css
/* 기본 */
background: #fff;
border: 1px solid rgba(112,115,124,.16);
border-radius: 16px;
padding: 18px;

/* Elevated (플로팅) */
border-color: transparent;
box-shadow: 0 12px 32px rgba(23,23,23,.10);

/* Flush (썸네일 상단 이미지) */
padding: 0;
overflow: hidden;
```

카드 내부 구조 예시:
```
[로고 36×36 radius-10] [회사명·위치 caption]
[h4 포지션명 17px/700]
[태그 chip 모음]
```

### 8.4 칩 / 뱃지 (Chip & Badge)

```css
/* 필터 칩 */
font: 700 13px/1 var(--font-sans);
letter-spacing: .019em;
padding: 8px 12px;
border-radius: 9999px;
border: 1px solid rgba(112,115,124,.22);
background: #fff;
color: #171719;

/* 선택(on) */
background: #171719; color: #fff; border-color: #171719;

/* Primary 칩 */
background: #EAF2FE; color: #005EEB; border-color: transparent;
```

```css
/* 뱃지 */
font: 700 11px/1 var(--font-sans);
letter-spacing: .031em;
padding: 4px 8px;
border-radius: 6px;
text-transform: uppercase;

.b-new     → background: #FF4242; color: #fff;
.b-beta    → background: #9747FF; color: #fff;
.b-success → background: #E6F8EC; color: #00923A;
.b-info    → background: #E0F3F7; color: #006B80;
```

### 8.5 토글 / 폼 컨트롤

**스위치 (Switch)**
```css
width: 44px; height: 26px;
background: #DBDCDF; border-radius: 9999px;
/* 썸 */
width: 20px; height: 20px; border-radius: 9999px;
background: #fff; box-shadow: 0 2px 4px rgba(0,0,0,.15);
/* on */
background: #0066FF; thumb left: 21px (off: 3px)
transition: background .15s, left .15s;
```

**체크박스 (Checkbox)**
```css
width: 22px; height: 22px;
border: 1.5px solid #C2C4C8; border-radius: 6px;
/* on */
background: #0066FF; border-color: #0066FF;
/* 체크마크: stroke 흰색 SVG polyline */
```

**라디오 (Radio)**
```css
width: 22px; height: 22px;
border: 1.5px solid #C2C4C8; border-radius: 9999px;
/* on */
border-color: #0066FF;
::after { inset: 4px; border-radius: 9999px; background: #0066FF; }
```

---

## 9. 인터랙션 상태

| 상태 | 규칙 |
|------|------|
| **Hover** | 배경 5–10% 어둡게 (`#0066FF → #005EEB`). 중립 표면은 `rgba(112,115,124,.05)` 오버레이 |
| **Pressed** | `opacity: 0.9` + `transform: scale(0.98)` (모바일 카드 탭) |
| **Disabled** | `opacity: 0.4; pointer-events: none` |
| **Focus** | 파란 outline ring: `box-shadow: 0 0 0 3px rgba(0,102,255,.12)` |
| **Error** | 빨간 ring: `box-shadow: 0 0 0 3px rgba(255,66,66,.12)` |

---

## 10. 애니메이션

```css
/* 대부분의 UI 전환 */
transition: 150ms–200ms cubic-bezier(0.4, 0, 0.2, 1);

/* 모달·드로어 */
transition: 300ms cubic-bezier(0.4, 0, 0.2, 1);
```

- 바운스 없음, 패럴랙스 없음
- 페이드(opacity) + 단순 translate만 사용
- 스위치 thumb: `transition: left .15s, background .15s`

---

## 11. 아이콘 시스템

- **총 93개** SVG, `Wanted Design System/assets/icons/`
- **크기:** 24×24px 기준 (Small 변형 16×16)
- **컬러:** `currentColor` 사용 → CSS `color` 값으로 색상 제어
- **변형:** 기본(outline) + `*-fill` (솔리드)
- **이모지·유니코드 아이콘 절대 금지**

주요 아이콘 카테고리:
```
내비게이션: apps, compass, list
알림: bell, bell-plus, bell-fill
콘텐츠: bookmark, bubble, camera, document, image, quote
상태: circle-check, circle-close, circle-exclamation, circle-info
시간: clock, calendar, history, hourglass
액션: write, share, download, upload, trash, refresh, copy, link
AI: sparkle, magic-wand, bulb
화살표: chevron-*, close, close-thick
커머스: coins, tag, crown, medal, certificate
소셜: mail, chat, share-ios, external-link
```

사용법:
```html
<img src="Wanted Design System/assets/icons/sparkle.svg" 
     style="width:24px;height:24px;color:#0066FF" />
```
또는 SVG를 인라인으로 삽입 후 `fill="currentColor"` 적용.

---

## 12. CSS 변수 빠른 참조

```css
/* 링크 로드 */
<link rel="stylesheet" href="Wanted Design System/colors_and_type.css" />

/* 자주 쓰는 조합 */
color: var(--fg-normal);
background: var(--bg-base);
border: 1px solid var(--line-subtle);
border-radius: var(--radius-lg);
box-shadow: var(--shadow-lg);
font-family: var(--font-sans);
```

---

## 13. 빠른 스니펫

### 프라이머리 버튼
```html
<button style="
  background: var(--bg-primary);
  color: var(--fg-on-primary);
  border: 0;
  padding: 12px 20px;
  border-radius: var(--radius-md);
  font: 700 16px/1 var(--font-sans);
  letter-spacing: 0.006em;
  cursor: pointer;
">지원하기</button>
```

### 기본 카드
```html
<div style="
  background: var(--bg-base);
  border: 1px solid var(--line-subtle);
  border-radius: var(--radius-lg);
  padding: 18px;
">...</div>
```

### 인풋 필드
```html
<input style="
  font: 500 16px/1.4 var(--font-sans);
  border: 1px solid var(--line-normal);
  border-radius: var(--radius-md);
  padding: 13px 14px;
  outline: none;
  width: 100%;
" placeholder="검색어를 입력하세요" />
```

### 필터 칩
```html
<span style="
  font: 700 13px/1 var(--font-sans);
  padding: 8px 12px;
  border-radius: var(--radius-full);
  border: 1px solid var(--line-normal);
  background: var(--bg-base);
  color: var(--fg-normal);
">서울</span>
```

---

## 14. 파일 구조 참조

```
Wanted Design System/
├── colors_and_type.css          ← CSS 변수 + 타이포 클래스 (메인 토큰 파일)
├── assets/
│   ├── icons/*.svg              ← 93개 아이콘 (24px, currentColor)
│   └── logos/                   ← Wanted 로고 SVG/PNG
├── fonts/
│   └── Pretendard-*.otf         ← 9개 가중치
└── preview/
    ├── comp-buttons.html        ← 버튼 컴포넌트
    ├── comp-inputs.html         ← 인풋 컴포넌트
    ├── comp-cards.html          ← 카드 컴포넌트
    ├── comp-chips.html          ← 칩/뱃지
    ├── comp-toggles.html        ← 스위치/체크박스/라디오
    ├── colors-brand.html        ← 브랜드 컬러
    ├── colors-semantic.html     ← 시맨틱 컬러
    ├── type-display.html        ← 디스플레이 타입
    ├── type-body.html           ← 바디/레이블/캡션 타입
    ├── spacing-scale.html       ← 스페이싱 스케일
    ├── spacing-radii.html       ← 모서리 반경
    └── spacing-shadows.html     ← 그림자
```
