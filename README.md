# 불 꺼진 동네

**https://dark-towns.kwonth211.workers.dev**

시연 영상(42초): https://youtube.com/shorts/YRpt_YuIRgI

AI에게 여행지를 물으면 나오는 동네만 불이 켜진 한국 밤 지도예요.
꺼진 우리 동네를 찾아 줄을 당기면 아침이 오고, 그곳에 오래 산 나무나 탑이 나타나요.

| 답을 세는 중 | 지도 | 가까운 꺼진 동네 | 꺼진 동네 | 불을 켠 뒤 | 이웃들 | 질문 바꾸기 | 내 지도 |
|---|---|---|---|---|---|---|---|
| ![답을 세며 켜지는 지도](docs/shots/phone-1-count.jpg) | ![밤 지도](docs/shots/phone-2-map.jpg) | ![서울에서 가까운 꺼진 동네 세 곳](docs/shots/phone-8-near.jpg) | ![꺼진 영동](docs/shots/phone-3-dark.jpg) | ![천 살 은행나무](docs/shots/phone-4-light.jpg) | ![꺼진 동네의 이웃](docs/shots/phone-5-row.jpg) | ![질문마다 다른 지도](docs/shots/phone-6-ask.jpg) | ![친구가 켠 지도](docs/shots/phone-7-mine.jpg) |

![PC에서 본 지도](docs/shots/pc-1-map.jpg)

## 여는 법

```sh
pip install fonttools brotli
python3 scripts/build.py     # site/ 를 만든다
python3 scripts/serve.py     # http://127.0.0.1:4803
```

불이 켜진 화면이 바로 뜨는 주소: `/town/영동/#lit`. 공개 주소로 만들려면 `SITE_URL=https://내주소 python3 scripts/build.py`.

## 알게 된 것

GenRank.com이 2026년 12월 6일, 13일, 20일, 27일에 잰 여행 질문 14개의 AI 답 336편을 셌어요.

- 시·군 158곳 가운데 **37곳**은 이름도, 그곳에만 있는 명소도 한 번도 안 나왔어요.
- 그 37곳에 국가유산이 1,680점 있고, 나라가 지정한 것만 422점이에요.
- 가장 많이 나온 곳은 서울 199편, 제주 156편, 부산 124편, 경주 96편, 강릉 57편이에요.
- 동네마다 하나씩 고른 오래된 나무와 숲이 79곳인데, 이름이 나온 답은 **0편**이에요.

센 규칙과 틀리기 쉬운 경우는 [docs/count-check.md](docs/count-check.md)에 있어요.

## 쪽

| 주소 | 하는 일 |
|---|---|
| `/` | 오늘 켤 꺼진 동네(날마다 바뀜), 밤 지도, 동네 찾기, 다시 오면 지난번에 켠 동네와 새로 켜진 동네 알림, 출발하는 곳에서 가까운 꺼진 동네(길 찾기, 토요일 달력에 넣기), 질문마다 다른 지도 |
| `/town/…` 166쪽 | 불 켜기, 길 찾기, 달력에 넣기, 친구에게 보내기, 다녀왔어요 |
| `/dark/` `/all/` | 꺼진 동네 37곳, 전체 동네 |
| `/ask/…` 14쪽 | 질문마다 답에 나온 동네, GenRank 답 원문으로 가는 링크 |
| `/mine/` | 내가 켠 지도. 친구에게 주소로 보낼 수 있다 |
| `/how/` | 세는 법 |

화면 상태: `/?state=error`, `/?state=slow`, `/?state=empty`.

## 쓴 데이터

- GenRank API v2 `GET /questions/{slug}/results?language=ko&week=YYYY-MM-DD`. 만들 때만 부르고 브라우저는 부르지 않아요. 키는 환경 변수 `GENRANK_API_KEY` 나 `~/.config/genrank/key` 에서만 읽어요.
- 국가유산청 공개 API(열쇠 없음, 이용허락범위 제한 없음). 나이, 크기, 이야기의 근거예요. 그림은 사진 없이 모두 코드로 그려요.

새 주 더하기: `python3 scripts/update.py`. 저장소 변수 `WEEKLY=on` 과 비밀값 `GENRANK_API_KEY` 를 넣으면 월요일마다 저절로 돌아요(`.github/workflows/weekly.yml`). `methodology_version` 앞 숫자가 바뀐 주는 합치지 않아요. 꺼진 동네가 새로 켜지면 읽고 확인한 뒤에만 숫자가 바뀌어요.

## 시험

```sh
python3 tests/test_rules.py   # 세는 규칙, 합계, 새 주, 키 노출
python3 tests/browser.py      # 화면 6종, 누르는 흐름, 속도, 끊긴 주소
```

## 올리는 법

```sh
SITE_URL=https://dark-towns.kwonth211.workers.dev python3 scripts/build.py
cd deploy && npx wrangler@4 deploy
```

출처: GenRank.com, 국가유산청. 글꼴: Hahmlet, Pretendard (SIL OFL, `fonts/`).
