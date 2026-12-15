## 자격증 / 어학

- 자격증 · 컴퓨터활용능력 1급 · 2025
- 자격증 · 한국사능력검정시험 1급 · 2026
- 어학 · TOEIC 840 · 2023
- 준비 중 · SQLD

## 프로젝트

### 1. MLB 타자 유형별 볼카운트 타격 성향 분석 - 스포츠AI활용실습 팀 프로젝트 (2026.06)

MLB 타자들을 유형별로 나누고, 볼카운트에 따라 타격 성향과 성과가 어떻게 달라지는지 분석했습니다.  
주제 기획부터 데이터 수집, 분석, 모델링 코드 작성까지 대부분을 맡아 진행했습니다.

- 2022~2024 시즌 MLB 타자 기록을 Baseball Savant에서 수집
- ISO, BB%, K%, BABIP, AVG를 기준으로 K-Means 클러스터링 → 단타형 / 밸런스형 / 장타형으로 분류
- 2023 시즌 Statcast 투구 데이터로 타자유리 / 중립 / 투수유리 카운트별 성향 비교
- 타자 유형, 볼카운트, 구종으로 안타 여부를 예측하는 Random Forest 모델 작성

결과 요약:

- 장타형은 타자유리 카운트에서 wOBA 0.572로 세 유형 중 가장 높았지만, 투수유리 카운트에서는 0.294로 크게 떨어짐
- 단타형은 모든 카운트에서 컨택률이 가장 높았음 (약 79~84%)
- 예측 모델의 변수 중요도는 볼카운트 구간 0.842, 구종 0.117, 타자 유형 0.041로, 타자 유형보다 볼카운트가 훨씬 큰 영향을 줌

![타자 유형별 피처 평균 막대그래프](images/mlb_clusters.png)  
*K-Means로 나눈 세 유형의 ISO, BB%, K%, BABIP, AVG 평균*

![타자 유형과 볼카운트별 스윙 비율, 컨택 비율, wOBA 히트맵](images/mlb_heatmap.png)  
*타자 유형 × 볼카운트별 스윙 비율, 컨택 비율, wOBA*

사용: Python, pandas, scikit-learn, pybaseball, matplotlib, seaborn  
코드: [github.com/uols2170065/mlb-batter-count-analysis](https://github.com/uols2170065/mlb-batter-count-analysis)

### 2. 끼리끼리 (KiriKiri) - 오픈소스SW 팀 프로젝트 (2026.03~06)

게임, 공부, 운동 등에서 같이 할 사람(파티원)을 모집하는 웹 서비스입니다.  
프론트엔드(Next.js)와 백엔드를 나눠 개발했고, 저는 백엔드를 맡아 API 대부분을 구현했습니다. (백엔드 저장소 커밋 53개 중 42개)

제가 구현한 것:

- 게시글 등록 / 조회 / 수정 / 삭제 REST API, 카테고리 필터링, 키워드 검색(제목, 분야, 모임명)
- Clerk 로그인(JWT) 연동 후 접근 권한 설정 - 비회원은 조회만, 로그인 사용자는 본인 글만 수정/삭제
- 파티 참여 신청 기능 - 신청, 신청자 목록 조회(작성자만), 수락
  - 본인 글 신청, 중복 신청, 정원 초과를 막는 검증
  - 수락할 때 트랜잭션 안에서 정원을 다시 확인하고 인원 수 증가
  - 수락된 사람에게만 오픈채팅 링크 공개
- 팀원이 만든 알림 기능을 합치고, 안 읽은 알림 수를 DB count 쿼리로 세도록 개선
- 게시글 삭제 시 외래키 제약 오류가 나던 문제 해결 (신청 내역을 먼저 삭제)
- 프론트엔드 타입에 맞춰 API 응답 DTO 정리, 전역 예외 처리, README와 API 문서 작성

사용: Java 17, Spring Boot 3.5, Spring Security, Spring Data JPA, MySQL 8.0, Clerk(JWT), Gradle, Git 협업(브랜치, PR, 충돌 해결)  
코드: [github.com/OSSWProject-Jo2/KiriKiri-Backend](https://github.com/OSSWProject-Jo2/KiriKiri-Backend)
