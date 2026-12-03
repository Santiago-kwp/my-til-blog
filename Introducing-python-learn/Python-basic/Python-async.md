# 파이썬 비동기 및 코루틴 학습

### async.Queue

> 비동기 환경에서 생산자(Producer)와 소비자(Consumer)를 연결하기 위한 큐
스레드용 `queue.Queue`와 개념은 비슷하지만, `asyncio` 이벤트 루프에 맞춰 설계되어 있어서 `put()`, `get()`, `await` 가능한 coroutine이라는 점이 핵심
