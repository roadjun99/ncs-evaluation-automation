---
name: viz-style-guide
description: 한국어 차트·대시보드 시각화 스타일 표준. matplotlib·plotly 한국어 폰트 설정, 색상 팔레트, 축·라벨·캡션 규칙, 시청자(학습자/강사/기관)별 차트 구성을 제공한다. visualization-analyst와 viz-reviewer가 사용. 모든 시각화 산출물에 반드시 적용.
---

# viz-style-guide

## 한국어 폰트 설정

### matplotlib
```python
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# Windows: "Malgun Gothic", macOS: "AppleGothic", Linux: "NanumGothic"
import platform
FONT = {"Windows": "Malgun Gothic", "Darwin": "AppleGothic", "Linux": "NanumGothic"}[platform.system()]
plt.rcParams["font.family"] = FONT
plt.rcParams["axes.unicode_minus"] = False  # 마이너스 깨짐 방지
plt.rcParams["font.size"] = 11
plt.rcParams["axes.titlesize"] = 14
plt.rcParams["axes.labelsize"] = 12
```

### plotly
```python
import plotly.io as pio
pio.templates["ncs_kr"] = pio.templates["plotly_white"].update(
    layout=dict(font=dict(family="Malgun Gothic, AppleGothic, NanumGothic", size=12))
)
pio.templates.default = "ncs_kr"
```

## 색상 팔레트

### 기본 (정성적)
| 용도 | 색상 코드 |
|------|----------|
| 만족도 1 (긍정 최상) | `#1F77B4` (파랑) |
| 학습 1 | `#1F77B4` |
| 학습 2 | `#FF7F0E` (주황) |
| 학습 3 | `#2CA02C` (녹색) |
| 강조/Alert | `#D62728` (빨강) |
| 보조/회색 | `#7F7F7F` |

### 순차형 (만족도·성취도 5단계)
- ColorBrewer Blues 또는 YlOrRd 사용
- 1점(낮음): 연한 회청 → 5점(높음): 진한 청

### 발산형 (긍·부정 동시)
- 빨강 ←→ 파랑 (RdBu_r)
- 중립값 명확히 0 또는 중앙

### 접근성
- 색맹 안전성: viridis 또는 ColorBrewer Set2 권장
- 흑백 인쇄 대비: 색 + 패턴(빗금·점)도 함께 사용

## 차트 유형 매핑

| 분석 대상 | 권장 차트 |
|----------|----------|
| 단일 도메인 분포 | 가로 막대 + 평균선 |
| 도메인별 비교 | 그룹 막대 (도메인 = 카테고리, 그룹 = 학습 단계) |
| 5점 Likert 분포 | 누적 가로 막대(diverging) |
| 종단 변화(L1→L3) | 선 그래프 + 점 마커, x축 학습 단계 |
| 만족도-성취도 관계 | 산점도 + 회귀선, r 표시 |
| 응답자 특성 | 도넛(2~3개) 또는 가로 막대(4개 이상) |

## 라벨·캡션 규칙

### 제목
- 명사구로 끝남: "학습 단계별 만족도 평균" (○) / "학습 단계별 만족도 평균은 어떠한가" (×)
- 부제로 표본 크기·기간 명시: `(N=30, 2026-04~05)`

### 축
- 단위 명시: `평균 점수(1~5)`, `응답 비율(%)`
- 5점 Likert 축: 1~5 정수 눈금, 0과 6은 표시하지 않음
- 마이너스 표기 시 `axes.unicode_minus = False` 필수

### 데이터 라벨
- 막대 끝에 평균값 소수점 둘째 자리 표기 (예: `4.12`)
- 표본 < 10일 때 모든 차트에 `※ 표본 작음(n<10), 해석 주의` 캡션

### 캡션 (차트 하단)
- 출처: `자료: 본 훈련과정 학습자 응답 (N=30, 2026-04)`
- 결측 처리: `결측 5% 평균 대체 후 분석`
- 검정 결과: `* p<.05, ** p<.01, *** p<.001`

## 시청자별 대시보드 구성

### 학습자용 (개인 1페이지)
- 본인 성취도 점수 + 동기 대비 위치 (백분위)
- 도메인별 강·약점 레이더 차트
- 다음 학습 단계 권장 사항 (텍스트)

### 강사용 (3~4페이지)
1. 학급 만족도 도메인별 분포
2. 성취도 분포 + 하위 30% 식별
3. 만족도-성취도 산점도
4. 자유응답 키워드 클라우드(또는 빈도 표)

### 기관용 (요약 1페이지 + 첨부)
1. 핵심 KPI 카드 (만족도 평균, 성취도 평균, 응답률, α)
2. 학습 단계 종단 변화 선 그래프
3. 집단 비교 효과크기 막대

## 발표 자료 제약 (CLAUDE.md 7분 룰)
- 핵심 차트 **3개**만 별도 표시
- 슬라이드당 차트 1개 + 한국어 헤드라인 1문장
- 헤드라인은 "결론" 형식: "학습 2에서 성취도가 가장 낮음" (○) / "학습 2 성취도 분포" (×)

## 산출 파일 형식
- HTML 대시보드: 인터랙티브, plotly + tailwind 또는 inline CSS
- PNG 정적 차트: 매트플롯립, dpi=150, 한국어 폰트 임베딩
- 차트 파일명: `chart_{viewer}_{topic}_{learning_unit}.png` 형식
- 출력 경로: `output/h2/dashboards/`, `output/h2/charts/`

## 품질 체크 (viz-reviewer가 사용)
- [ ] 한국어 폰트 정상 렌더링 (글자 깨짐 없음)
- [ ] 마이너스 부호 정상 표시
- [ ] 축·범례·캡션 한국어 일관성
- [ ] 색맹 안전성 확인 (viridis or ColorBrewer Set2 우선)
- [ ] 차트당 메시지 1개 (정보 과적재 금지)
- [ ] 표본 < 10 시 경고 캡션 포함
- [ ] 데이터 출처·기간·N 명시
