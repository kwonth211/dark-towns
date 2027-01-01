# 센 방법과 확인

확인한 날 2027-01-01. 읽은 것은 이 사이트를 만든 AI 에이전트(Claude)이고, 사람이 다시 읽지는 않았다.

## 무엇을 셌나

| 질문 | 답 |
|---|---|
| [국내 관광 명소 추천해 줘](https://www.genrank.com/ko-kr/q/travel-attractions-best-general) | 24 |
| [비 오는 날 가기 좋은 실내 명소 추천해 줘](https://www.genrank.com/ko-kr/q/travel-attractions-best-general-2) | 24 |
| [야경 예쁜 명소 어디야?](https://www.genrank.com/ko-kr/q/travel-attractions-best-general-3) | 24 |
| [데이트하기 좋은 명소 추천해 줘](https://www.genrank.com/ko-kr/q/travel-attractions-best-general-4) | 24 |
| [가족이 가기 좋은 명소는?](https://www.genrank.com/ko-kr/q/attractions-families-ko) | 24 |
| [꼭 가봐야 할 문화 명소는?](https://www.genrank.com/ko-kr/q/cultural-landmarks-must-see-destinations-ko) | 24 |
| [국내 해수욕장 추천해 줘](https://www.genrank.com/ko-kr/q/travel-beaches-best-general) | 24 |
| [사람 덜 붐비는 한적한 해수욕장 어디야?](https://www.genrank.com/ko-kr/q/travel-beaches-best-general-2) | 24 |
| [국내 섬 여행지 추천해 줘](https://www.genrank.com/ko-kr/q/travel-islands-best-general) | 24 |
| [단풍 구경하기 좋은 산 추천해 줘](https://www.genrank.com/ko-kr/q/travel-mountains-best-general) | 24 |
| [겨울 눈꽃 산행하기 좋은 산 어디야?](https://www.genrank.com/ko-kr/q/travel-mountains-best-general-2) | 24 |
| [국내 유네스코 세계유산 중에 가볼 만한 곳 추천해 줘](https://www.genrank.com/ko-kr/q/travel-unesco-best-general) | 24 |
| [요즘 뜨는 여행지 어디야?](https://www.genrank.com/ko-kr/q/travel-best-general) | 24 |
| [국내 박물관 중에 가볼 만한 곳 추천해 줘](https://www.genrank.com/ko-kr/q/cultural-best-general-8) | 24 |

합계 336편. 주마다 AI 여섯, 12월 6일·13일·20일·27일. 측정 방법 번호는 7.0, 7.1, 7.2, 7.3. 8.0부터는 합치지 않는다.

## 규칙

1. 답에 시·군 이름이 있으면 그 동네 1편. 여러 번 나와도 1편이다. 주소(URL)는 빼고 센다.
2. 한 동네에만 있는 명소(피아골은 구례, 천관산은 장흥)는 동네 이름이 없어도 센다. 목록은 `scripts/towns.py` 의 `PLUS`.
3. 여러 동네에 걸친 산(지리산, 덕유산, 팔공산, 함백산, 천왕봉)은 어느 동네로도 세지 않는다.

## 꺼진 37곳

의정부 부천 평택 동두천 남양주 오산 군포 연천 철원 옥천 영동 증평 진천 괴산 음성 계룡 금산 홍성 김제 완주 임실 광양 곡성 강진 영암 진도 구미 상주 의성 성주 칠곡 예천 봉화 의령 함양 달성 군위

## 눈으로 읽은 것

- 처음 규칙으로 꺼진 41곳의 이름 글자가 들어간 자리 37개를 모두 읽었다. 전부 다른 말이었다: 김포공항, 계룡산 연천봉, 소금산, 구례포, 양주 장흥면, 한강진역, 비진도, 양두구미재, 남해 상주은모래비치, 국가유산청.
- 동네 이름이 없는 줄 3,642개에서 장소 이름을 뽑아 읽었다. 이때 피아골·화엄사·노고단(구례), 라베니체·태산패밀리파크(김포), 천관산(장흥), 중산리(산청)를 찾아 네 곳을 켜진 동네로 바꿨다. 41곳이 37곳이 됐다.
- 위치를 모르던 이름 80여 개는 앞뒤 글을 읽었다. 무아마운틴파크(청도), 타조마을·벼꽃피는마을·희가든(파주)은 검색으로 위치를 찾았다.

## 틀리기 쉬운 경우

- "물의 정원" 4편은 남양주가 아니라 원주 뮤지엄 산 이야기다.
- "백련사" 1편은 강진이 아니라 무주 덕유산의 절이다.
- "관광공사도"에 사도, "대중문화"에 중문이 들어 있다. 규칙에서 뺐고 `tests/test_rules.py` 가 지킨다.
- 한탄강, 대청호처럼 여러 동네에 걸친 강과 호수는 세지 않아서 연천, 철원, 옥천은 꺼져 있다.
- 명소 목록은 사람이 아는 만큼만 완전하다. 빠진 명소가 있으면 꺼진 곳이 더 줄 수 있다.

## 나무와 유산

국가유산청 목록 13,309건에서 동네마다 하나를 골랐다. 이야기 166개는 `scripts/story_check.py` 로 숫자와 낱말을 원문과 맞췄다. 꺼진 37곳 가운데 16곳의 이웃이 나무다. 나무의 키와 둘레 비율은 기록대로 그렸고, 가지 모양은 지어낸 것이다.

동네마다 고른 166개 가운데 나무와 숲은 79곳이다. 이 이름이 나온 답은 336편 중 0편이다. 나무 이름으로 찾고, 지명만으로도 다시 찾았다. 지명이 걸린 것은 화엄사(구례)와 속리산(보은)뿐이고, 둘 다 나무 이야기가 아니었다. 79곳에 없는 담양 관방제림, 태백산 주목 군락, 아산 곡교천 은행나무길은 답에 나온다. `tests/test_rules.py` 의 `test_tree` 가 지킨다.
