# SimsimiChat 개발 계획

## 목표
- Simsimi API 기반 챗봇
- LLM 없이 ChromaDB 벡터 검색으로 과거 대화를 컨텍스트로 활용
- 단일 사용자, 24시간 지속 메모리

---

## 기술 스택

| 영역 | 기술 |
|------|------|
| 백엔드 | FastAPI |
| 프론트엔드 | Next.js (port 3000) |
| 메모리 | ChromaDB (로컬 persistent) |
| 임베딩 | sentence-transformers (로컬, API 불필요) |
| 언어감지 | lingua-language-detector |
| 배포 (프론트) | Vercel |
| 배포 (백엔드) | Render 또는 Railway (ChromaDB 영구 저장 필요) |

> **배포 주의**: ChromaDB는 파일 기반 persistent storage가 필요해서 백엔드는 Vercel serverless 불가. 별도 서버(Render/Railway) 필요.

---

## 아키텍처

```
[Next.js Frontend]
      ↕ HTTP
[FastAPI Backend]
      ↕
  [Simsimi API]
      ↕
  [ChromaDB]
```

---

## 메모리 설계

### 저장 데이터 (매 턴마다)
- `user_text`: 사용자 발화
- `simsimi_text`: 심심이 응답
- `language`: 감지된 언어 코드
- `timestamp`: Unix timestamp

### 컨텍스트 조합 방식 (LLM 없음)
1. 사용자 입력이 들어오면 ChromaDB에서 **가장 유사한 과거 교환 top-k** 검색
2. 검색 결과를 시간순 정렬 후 텍스트로 조합
3. 현재 입력 앞에 붙여서 Simsimi API로 전송

```
예시 utext:
"[이전 대화]
나: 오늘 뭐 먹었어?
심심이: 나는 밥을 먹었어~
나: 맛있었어?
심심이: 응 맛있었어!
[현재]
나: 내일은 뭐 먹을까?"
```

> Simsimi API `utext` 길이 제한 고려해 top-k는 3~5개로 제한 예정

---

## 구현 단계

### Phase 1 - 백엔드 기반
- [x] FastAPI 앱 구조 생성 (`backend/`) (완료)
- [x] ChromaDB 초기화 및 저장/검색 모듈 (완료)
- [x] Simsimi API 호출 + 컨텍스트 조합 로직 (완료)
- [x] `/chat` POST 엔드포인트 (완료)
- [x] CORS 설정 (완료)

### Phase 2 - 프론트엔드
- [x] Next.js 앱 생성 (`frontend/`) (완료)
- [x] 채팅 UI 컴포넌트 (완료)
- [x] 백엔드 `/chat` 연동 (완료)

### Phase 3 - 배포
- [ ] 백엔드 Render/Railway 배포
- [ ] 프론트엔드 Vercel 배포
- [ ] 환경변수 설정

---

## 디렉토리 구조 (목표)

```
simsimichat/
├── backend/
│   ├── main.py          # FastAPI 앱
│   ├── memory.py        # ChromaDB 저장/검색
│   └── sample_chat.py   # Simsimi API 호출 + CLI 겸용
├── frontend/
│   └── (Next.js)
├── .env
├── requirements.txt
└── plan.md
```

---

## 추가 고려사항
- ChromaDB 임베딩 모델 최초 실행 시 다운로드 발생 (약 80MB)
- Simsimi `utext` 최대 256자, 최소 1자 (컨텍스트 잘라내기 기준 확정)
- 세션 재시작 후에도 ChromaDB 파일이 유지되면 메모리 지속
