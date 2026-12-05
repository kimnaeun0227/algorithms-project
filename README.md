# Convex Hull 알고리즘 성능 비교

Jarvis March, Graham Scan, Andrew's Monotone Chain을 독립적으로 구현하고 네 가지 점 분포에서 실행시간과 orientation용 cross product 호출 횟수를 비교하는 프로젝트입니다. 내장 convex hull 함수는 사용하지 않습니다.

## 알고리즘 및 복잡도

모든 알고리즘은 입력에서 중복점을 제거하고, 같은 직선 위의 중간점은 hull에서 제외하여 양 끝점만 반환합니다. hull은 반시계 방향으로 반환하며, 꼭짓점이 두 개 이하인 경우에는 정렬된 끝점만 반환합니다. Cross product 호출 횟수에는 알고리즘의 방향 판정이 포함되며, Graham Scan에서는 극각 정렬 중의 방향 판정도 포함됩니다.

아래 복잡도에서 `n`은 입력의 서로 다른 점 수, `h`는 hull 꼭짓점 수입니다. 입력의 중복 제거 및 정렬 비용을 포함하고, 출력 공간은 별도로 표시합니다.

| 알고리즘 | 시간 복잡도 | 추가 공간 복잡도 | 구현 방식 |
|---|---:|---:|---|
| Jarvis March | `O(n log n + n h)`, 최악 `O(n²)` | `O(n)` (출력 `O(h)` 별도) | 중복 제거·정렬 후 hull의 각 꼭짓점에서 모든 점을 후보로 검사합니다. |
| Graham Scan | `O(n log n)` | `O(n)` (출력 `O(h)` 별도) | 기준점에 대한 극각 정렬 후, 회전 방향이 왼쪽이 아닌 점을 스택에서 제거합니다. |
| Andrew's Monotone Chain | `O(n log n)` | `O(n)` (출력 `O(h)` 별도) | 사전식 정렬 후 아래쪽·위쪽 hull을 각각 구성하고 합칩니다. |

각 구현은 결과 hull과 cross product 호출 횟수를 함께 반환합니다. Cross product 횟수는 실제 실행된 방향 판정 수이며, 입력 정렬의 비교 횟수나 시간 복잡도 자체를 뜻하지는 않습니다.

## 프로젝트 구조

```text
src/
  convex_hull.py       세 알고리즘 및 공통 결과 형식
  data_generator.py    재현 가능한 네 종류의 점 데이터
tests/
  test_convex_hull.py  알려진 결과 및 알고리즘 간 일치 테스트
benchmark.py           성능 측정 및 CSV 저장
visualize.py           CSV 그래프와 hull 시각화 생성
results/               개별 실행 및 조건별 평균 CSV
figures/               비교 그래프 및 hull 시각화 PNG
requirements.txt       그래프 생성 의존성
```

## 실험 조건

- 분포: Random(정사각형 균등), Circular(단위원 위), Interior-concentrated(중심에 가까운 원판), Grid(정사각 격자)
- 기본 입력 크기: 100, 1,000, 5,000, 10,000
- 각 분포·크기 조건 반복 횟수: 10회
- 데이터 조건 수: `4 × 4 × 10 = 160`
- 알고리즘 실행 수: `160 × 3 = 480`
- 고정 기본 seed: `2026`. 분포, 입력 크기, 반복 번호로부터 각 데이터의 seed를 정합니다.
- 매 반복에서 생성한 동일한 점 목록을 세 알고리즘에 전달합니다.
- 시간은 알고리즘 호출 전후의 `time.perf_counter()`로 측정합니다. 데이터 생성, 정확성 비교, CSV 저장 및 그래프 생성 시간은 측정 구간에서 제외됩니다.
- 결과의 `runtime_ms`는 실행별 밀리초, `stddev_runtime_ms`는 표본 표준편차입니다. 반복이 1회인 경우 표준편차는 0입니다.
- `per_run.csv`에는 실행별 hull 꼭짓점 수를 저장하고, `summary.csv`에는 각 반복의 서로 다른 입력을 반영한 평균 꼭짓점 수(`mean_hull_vertices`)를 저장합니다.

## 설치와 실행

Python 3.10 이상을 권장합니다.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python benchmark.py --output-dir results/final
python visualize.py --results-dir results/final --output-dir figures/final
```

최종 benchmark는 각 실행의 진행 상황을 터미널에 출력하고, 실행별 결과를 `results/final/per_run.csv`, 조건별 평균을 `results/final/summary.csv`에 저장합니다. 시각화는 분포별 실행시간 그래프, cross product 횟수 그래프 및 1,000개 점의 실제 hull 시각화를 300 DPI PNG로 `figures/final/`에 저장합니다. 예비 실행 결과는 `results/preview/` 및 `figures/preview/`에 따로 보존합니다.

전체 실험 전에 작은 예비 실행을 하려면 다음과 같이 실행할 수 있습니다. 예비 결과는 전체 결과를 덮어쓰지 않습니다.

```bash
python benchmark.py --sizes 100 200 --repeats 1 --output-dir results/preview
python visualize.py --results-dir results/preview --output-dir figures/preview
```

실험 옵션은 `python benchmark.py --help`, 시각화 옵션은 `python visualize.py --help`에서 확인할 수 있습니다. 10,000개 점의 Circular 데이터에서 Jarvis March는 hull 크기에 비례하는 반복 스캔을 수행하므로 전체 실험은 오래 걸릴 수 있으며, 실행 중 조건별·알고리즘별 진행 상황을 표시합니다.

## 최종 실험 결과

2026년 12월 5일, 기본 seed `2026`으로 네 분포 × 네 입력 크기 × 10회 반복을 수행했습니다. 총 160개 입력 데이터 각각에 세 알고리즘을 실행하여 480회 측정했고, 매 입력에서 세 hull 꼭짓점 집합이 일치함을 확인했습니다. 아래는 각 크기 10회 평균 중 `n=10,000` 결과입니다. `h`와 cross product 호출 수는 반복 평균이며, 시간 단위는 ms입니다.

| 분포 | 평균 hull 꼭짓점 `h` | Jarvis March (ms / cross 호출) | Graham Scan (ms / cross 호출) | Andrew's Monotone Chain (ms / cross 호출) |
|---|---:|---:|---:|---:|
| Random | 24.1 | 81.359 / 240,952 | 51.068 / 128,500 | 16.828 / 39,966 |
| Circular | 10,000.0 | 29,500.957 / 99,980,000 | 25.498 / 57,956 | 12.586 / 29,993 |
| Interior-concentrated | 46.3 | 170.303 / 462,907 | 47.580 / 114,865 | 16.019 / 39,945 |
| Grid | 4.0 | 16.602 / 39,992 | 36.995 / 88,921 | 16.127 / 39,596 |

측정값은 이론적 복잡도와 다음과 같이 대응합니다.

- Jarvis March의 실제 cross 호출 수는 hull 크기의 영향을 크게 받았습니다. Circular에서는 `n=100`일 때 `h=100`, 평균 9,800회였고, `n=10,000`에서는 `h=10,000`, 평균 99,980,000회로 늘었습니다. 평균 실행시간도 5.439 ms에서 29,500.957 ms(약 5,424배)로 증가해 `O(nh)`와 최악 `O(n²)` 동작이 드러났습니다.
- 반대로 Grid는 `n=100`과 `n=10,000`에서 평균 hull 꼭짓점 수가 모두 4였습니다. Jarvis cross 호출은 392회에서 39,992회(약 102배), 시간은 0.281 ms에서 16.602 ms(약 59배)로 증가했습니다. 입력 크기는 100배 늘었지만 hull이 작아 원형 분포와 같은 제곱 성장은 나타나지 않았습니다.
- Random의 평균 hull 크기는 13.0개에서 24.1개로, Interior-concentrated는 10.4개에서 46.3개로 늘었습니다. 이에 따라 Jarvis cross 호출은 각각 1,274회에서 240,952회, 1,019회에서 462,907회로 늘어 `O(nh)`의 hull 의존성이 관찰됐습니다.
- Graham Scan과 Andrew's Monotone Chain은 네 분포 모두에서 `n=10,000` 기준 수만~십여만 회의 cross 판정을 사용했고, Circle에서 9,998만 회를 사용한 Jarvis와 달리 입력 분포에 따른 제곱 수준 증가는 없었습니다. 이 구현에서 Andrew는 네 분포의 가장 큰 입력에서 12.586–16.828 ms로 가장 빨랐습니다. Graham의 극각 정렬 비교도 cross 호출 계수에 포함되므로 Andrew보다 호출 수가 많을 수 있습니다.
- 이 수치는 해당 실행 환경의 관측값이며, 특히 작은 입력의 시간은 고정 비용과 시스템 부하의 영향을 받습니다. 복잡도 설명은 점근적 이론값이고, cross 호출 수는 측정한 방향 판정 횟수입니다.

최종 실행별 원자료와 집계는 `results/final/per_run.csv`, `results/final/summary.csv`에 저장되어 있습니다. 최종 CSV에서 만든 분포별 실행시간·cross 호출 그래프와 대표 hull 시각화는 `figures/final/`에 있습니다. 예비 결과는 `results/preview/`, `figures/preview/`에 별도로 유지합니다.
