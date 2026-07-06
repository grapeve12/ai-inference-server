# PROJECT_CONSTITUTION.md

# AI Inference Server 프로젝트 개발 헌법

> 이 문서는 프로젝트의 개발 철학, 아키텍처 원칙, 기술 선택 기준 및 개발 규칙을 정의한다.
>
> 프로젝트에 참여하는 모든 개발자(본인 포함)와 AI 도구(ChatGPT, Codex CLI, GitHub Copilot 등)는 새로운 기능을 구현하거나 구조를 변경하기 전에 반드시 이 문서를 따른다.

---

# 1. 프로젝트 목표

이 프로젝트는 FastAPI 기반의 비동기 AI 추론 서버를 구현하며 백엔드 시스템 설계와 아키텍처를 학습하기 위한 프로젝트이다.

목표는 단순히 AI 서비스를 만드는 것이 아니라,

* HTTP 요청부터 Database까지의 전체 흐름을 이해하고,
* 비동기 작업 처리 구조를 구현하며,
* 시스템 성능을 측정하고,
* 병목을 발견하고 개선하는 경험을 쌓는 것이다.

최종적으로는 백엔드 및 AI 관련 직무 지원 시 프로젝트 자체가 하나의 기술 스토리가 될 수 있도록 한다.

---

# 2. 프로젝트 철학

이 프로젝트는 **기능 구현보다 시스템 이해를 우선한다.**

새로운 기능을 추가하는 것보다

* 왜 이런 구조를 선택했는지
* 왜 이런 기술을 사용하는지
* 어떤 Trade-off가 존재하는지

를 설명할 수 있는 프로젝트를 목표로 한다.

모든 기술은 반드시 실제 서비스에서 필요한 이유가 있어야 한다.

---

# 3. 하지 않을 것

다음과 같은 사항은 의도적으로 프로젝트에서 제외한다.

## 3.1 기술 과시를 위한 구현

이력서를 꾸미기 위한 기술은 사용하지 않는다.

예시

* Kubernetes
* Kafka
* MSA 흉내
* CQRS
* Event Sourcing
* Distributed Transaction

실제 프로젝트 규모에서 필요하지 않다면 사용하지 않는다.

---

## 3.2 기술적 할루시네이션

실제로 구현하지 않은 내용을 구현한 것처럼 표현하지 않는다.

예를 들어

* 대규모 서비스
* Cloud Native
* Enterprise Architecture
* 초고성능 시스템

등을 코드와 실험 없이 주장하지 않는다.

---

## 3.3 측정 없는 최적화

성능 개선은 반드시 아래 순서를 따른다.

구현

↓

측정

↓

병목 분석

↓

개선

↓

재측정

측정 없이 성능을 개선했다고 주장하지 않는다. 

---

# 4. 기술 선택 기준

새로운 기술을 도입하기 전 반드시 다음 질문에 답할 수 있어야 한다.

> "이 기술이 실제 서비스에서 왜 필요한가?"

답하지 못한다면 사용하지 않는다.

기술 선택 시 우선순위는 다음과 같다.

* 실무에서 널리 사용되는가
* 현재 프로젝트 규모에 적절한가
* 신입 개발자가 구현 가능한 수준인가
* 명확한 Trade-off를 경험할 수 있는가
* 백엔드 시스템을 이해하는 데 도움이 되는가

---

# 5. 아키텍처 원칙

이 프로젝트는 계층형 아키텍처(Layered Architecture)를 따른다.

```text
Client

↓

Router (HTTP API)

↓

Service (비즈니스 로직)

↓

Repository (DB 접근)

↓

Database
```

각 계층은 자신의 책임만 수행한다.

---

## Router

Router는

* HTTP 요청
* HTTP 응답
* Request Validation
* Dependency Injection

만 담당한다.

비즈니스 로직을 포함하지 않는다.

---

## Service

Service는

* 비즈니스 규칙
* Job 상태 전이
* 트랜잭션 흐름
* 여러 Repository 조합

을 담당한다.

SQL을 직접 작성하지 않는다.

---

## Repository

Repository는

* SQLAlchemy
* Database 접근
* Query 작성

만 담당한다.

비즈니스 규칙을 포함하지 않는다.

---

## Worker

Worker는

* Queue 소비
* 비동기 작업 실행
* Job 상태 변경
* Retry 처리

를 담당한다.

가능하면 기존 Service를 재사용한다.

---

# 6. 코드 작성 원칙

## 단일 책임 원칙

하나의 파일은 하나의 역할만 가진다.

---

## 파일 헤더

모든 Python 파일은 파일의 역할을 설명하는 한 줄 주석으로 시작한다.

예시

```python
# Handles HTTP endpoints for Job resources.
```

---

## 가독성을 우선한다.

짧고 이해하기 어려운 코드보다

조금 길더라도 읽기 쉬운 코드를 작성한다.

---

## Type Hint

공개 함수에는 Type Hint를 작성한다.

---

## 명시적인 코드를 작성한다.

암묵적인 동작보다

명확하게 드러나는 코드를 우선한다.

---

# 7. 개발 사이클

모든 기능은 동일한 개발 과정을 따른다.

설계

↓

구현

↓

API 테스트

↓

Database 확인

↓

Git Commit

↓

성능 측정

↓

리팩토링

↓

문서화

---

# 8. Phase 계획

## Phase 1

FastAPI 기초 및 CRUD

* FastAPI
* SQLAlchemy
* PostgreSQL
* Docker Compose
* CRUD

---

## Phase 2

비동기 작업 처리 기반 구축

* Repository Layer
* Service Layer
* Job State Machine
* Redis Queue
* Worker Process

---

## Phase 3

실시간 상태 조회

* Redis Pub/Sub
* Server-Sent Events
* 연결 관리
* 메모리 누수 방지

---

## Phase 4

신뢰성 향상

* Worker 복구
* Idempotency
* Job Cancellation
* Timeout
* Retry 전략 개선(Exponential Backoff)
* Advanced (선택) — RabbitMQ로 Queue 구현 비교

---

## Phase 5

Database 성능 분석

* Pagination
* Index
* EXPLAIN ANALYZE
* 실행 계획 분석

---

## Phase 6

부하 테스트

* Locust
* RPS
* 평균 응답시간
* P95
* P99
* Error Rate

---

## Phase 7

성능 개선

예시

* N+1 Query 제거
* Index 최적화
* Redis Cache
* Connection Pool 조정

모든 개선은

개선 전

↓

측정

↓

개선

↓

재측정

순서를 따른다.

---

# 9. Git Commit 규칙

하나의 Commit은 하나의 목적만 가진다.

Commit Prefix

* feat
* fix
* refactor
* docs
* test
* perf
* chore

관련 없는 변경 사항을 하나의 Commit에 포함하지 않는다.

---

# 10. Pull Request 규칙

Pull Request에는 반드시 다음 내용을 포함한다.

* 무엇을 변경했는가
* 왜 변경했는가
* 어떤 Trade-off가 있는가
* 어떻게 테스트했는가

필요하다면 성능 비교 결과와 실행 화면을 함께 첨부한다.

---

# 11. AI(ChatGPT / Codex CLI / Copilot) 작업 규칙

AI는 기존 프로젝트의 아키텍처를 존중해야 한다.

새로운 기능을 제안할 때는 반드시 다음 내용을 함께 설명한다.

* 왜 이 기술을 선택하는가
* 어떤 문제를 해결하는가
* 다른 선택지는 무엇인가
* 어떤 Trade-off가 존재하는가

AI는 다음 행동을 해서는 안 된다.

* 과도한 설계
* 불필요한 추상화
* 프로젝트 방향성을 변경하는 리팩토링
* 설명 없는 라이브러리 추가
* 구현하지 않은 기능을 구현한 것처럼 표현

또한 AI는 항상 현재 프로젝트의 목표인 **"백엔드 시스템 이해"** 를 최우선으로 고려해야 한다.

---

# 12. 프로젝트의 핵심 원칙

이 프로젝트는 **완성도 높은 서비스를 만드는 프로젝트가 아니다.**

이 프로젝트는

> **"문제를 발견하고, 구조를 이해하고, 측정하고, 개선하는 과정을 학습하는 프로젝트"**

이다.

모든 구현은 이 목표를 벗어나지 않아야 한다.
