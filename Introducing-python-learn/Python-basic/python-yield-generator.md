# 파이썬의 yield 키워드와 제너레이터(generator)

> 제너레이터는 단순히 메모리를 아끼는 반복 도구를 넘어, 실행 상태(Frame)를 힙에 보존함으로써 제어권을 호출자와 주고받는 파이썬 코루틴과 지연 평가 파이프라인의 핵심 엔진임.


## yield 키워드

```python

def return_abc():
    return list("ABC")

for ch in return_abc():
    print(ch)
"""
A
B
C
"""

def yield_abc():
    yield "A"
    yield "B"
    yield "C"

for ch in yield_abc():
    print(ch)
"""
A
B
C
"""
```

- 함수 차원에서 보면 `return`와 `yield`는 큰 차이가 없어 보인다.

```python
print(return_abc())
"""
['A','B','C']
"""

print(yield_abc())
"""
<generator object yield_abc at 0x...>
"""
```

## generator
- 제너레이터는 쉽게 말하면 여러 개의 데이터를 미리 만들어 놓지 않고, 필요할 때마다 즉석해서 하나씩 만들어낼 수 있는 객체임.

```python
import time

def return_abc():
    alphabets = []
    for ch in "ABC":
        time.sleep(1)
        alphabets.append(ch)
    return alphabets

for ch in return_abc():
    print(ch)

"""
3초가 지나서
A
B
C
가 한번에 나옴
"""

def yield_abc():
    for ch in "ABC":
        time.sleep(1)
        yield ch

for ch in yield_abc():
    print(ch)

"""
1초 후에
A
1초 후에
B
1초 후에
C
"""
```
- 제너레이터를 통해 결과값을 나눠서 얻을 수 있음
- 메모리 효율측면에서도 return 키워드는 모든 결과를 메모리에 올려놔야 하지만, 제너레이터는 하나씩 올려놓을 수 있음

### 무한 데이터 생산

```python
def yield_infinite_abc():
    while True:
        yield "A"
        yield "B"
        yield "C"

for ch in yield_infinite_abc():
    print(ch)

"""
A
B
C
가 계속 출력됨
"""
```

### yield from

```python
def yield_abc():
    for ch in ["A","B","C"]:
        yield ch

def yield_abc():
    yield from ["A","B","C"]

"""
둘 다 
A
B
C
출력
"""
```

### Generator comprehension(제너레이터 표현식)

```python
abc = (ch for ch in "ABC")
print(abc)

"""
<generator object <genexpr> at 0x...>
"""

for ch in abc:
    print(ch)
"""
A
B

C
"""
```

## 제너레이터의 역사와 핵심 PEP 계보
> 파이썬이 왜 이런 기능을 설계했는지 PEP를 통해 맥락을 이해하자

- PEP 255 (Simple Generators): 제너레이터 최초 도입. 이터레이터 클래스(`__iter__`, `__next__`)를 매번 직접 구현하는 번거로움을 없애고, 함수의 **실행 상태(로컬 변수, 실행 위치)를 일시 중지(suspend)하고 재개(resume)** 할 수 있게 함.
- PEP 289 (Generator Expressions): 리스트 컴프리헨션과 달리 메모리에 전체 결과를 올리지 않는 제너레이터 표현식 도입.
- PEP 342 (Coroutines via Enhanced Generators): `yield`를 단순 문(Statement)에서 식(Expression)으로 확장. `.send()`, `.throw()`, `.close()` 메서드와 `GeneratorExit` 예외를 추가해 **코루틴(양방향 통신)** 의 기반을 마련함.
- PEP 380 (Syntax for Delegating to a Subgenerator): `yield from` 도입. (단순 `for`문 축약이 아님)
PEP 479 (Change StopIteration handling inside generators): 제너레이터 내부에서 의도치 않게 전파된 `StopIteration`을 `RuntimeError`로 바꾸어 버그를 방지함 (Python 3.7+ 기본 적용).

---

## 내부 동작 원리와 상태 머신 (PEP 255)

> 일반 함수(`return` 문 사용)는 호출되면 스택 프레임(Stack Frame)이 생성되었다가 `return`과 동시에 메모리에서 소멸함. 반면 제너레이터는 `yield` 시점에 자신의 실행 프레임(`PyFrameObject`, 지역 변수, 현재 바이트코드 포인터 등)을 힙(Heap) 메모리에 그대로 얼려둠.
또한 제너레이터는 이터레이너(Iterator) 프로토콜(`__iter__`, `__next__`)을 내장하고 있음.

```python
import inspect

def gen_func():
    yield 1
    yield 2

g = gen_func()  # 이 시점에는 함수 내부 코드가 단 한줄도 실행되지 않는다.
print(iter(g) is g) # True (제너레이터 자체가 이터레이터)

print(inspect.getgeneratorstate(g)) # GEN_CREATED (생성됨)
next(g)
print(inspect.getgeneratorstate(g)) # GEN_SUSPENDED (일시 정지)
try:
    next(g)
    next(g)
except StopIteration:
    print(inspect.getgeneratorstate(g)) # GEN_CLOSED (종료됨)
```

- 참고로 제너레이터가 실행 중인 상태는 `GEN_RUNNING`

## 단방향 생산자가 아닌 양방향 코루틴: `send`, `throw`, `close` (PEP 342)

> 제너레이터는 밖으로 값을 내보내기만(`yield`) 하는 게 아니라, 밖에서 안으로 값이나 예외를 주입받을 수도 있다.

```python
def accumulator():
    total = 0
    try:
        while True:
            # value = yield total 형태: total을 밖으로 내보내고, 다음 send 값을 value로 받음
            value = yield total
            if value is not None:
                total += value
    except GeneratorExit:
        print("리소스 정리 중... (close 호출됨)")

acc = accumulator()
print(next(acc))    # 0 (최초 시작은 반드시 next() 또는 acc.send(None)이어야 함)
print(acc.send(10)) # 10
print(acc.send(5))  # 15
acc.close           # GeneratorExit 예외를 내부에 발생시켜 finally/except 블록 실행
```

### `contextlib.contextmanager`의 원리

> 파이썬에서 `with` 구문을 커스텀할 때 쓰는 `@contextmanager` 데코레이터가 바로 **단일 `yield` 제너레이터 + `try...finally` + `.throw()`/`.close()`** 로 구현되어 있음.

1. `next(gen)`으로 `yield` 직전까지 실행 (Setup)
2. `yield`된 값을 `with ... as 변수`에 전달
3. `with` 블록에서 예외가 나면 `gen.throw()` 로 제너레이터 내부로 예외 전달, 정상 종료되면 다시 `next(gen)`을 호출해 `finally` 블록 실행 (Teardown)

### `yield from` 의 역할 (PEP 380)

> 앞서 `yield from` 이 `for ch in ... : yield ch`의 syntactic sugar 이긴 하지만 **PEP 380의 본질은 '서브 제너레이터로의 투명한 위임(delegation)'** 이다.

1. 호출자가 보낸 `.send()`, `.throw()`, `.close()` 를 중간 제너레이터가 가로채지 않고 하위 제너레이터로 직접 전달함.
2. 하위 제너레이터의 `return` 값을 받아낼 수 있음. (제너레이터에서 `return val` 을 하면 `StopIteration(val)` 예외가 발생하는데, `yield from`이 이를 자동으로 잡아 반환해줌)

```python
def sub_gen():
    yield "A"
    yield "B"
    return "서브 작업 완료" # StopIteration("서브 작업 완료") 발생

def main_gen():
    # 단순 for 루프로는 sub_gen의 return 값을 받을 수 없음
    result = yield from sub_gen()
    print(f"결과 수신: {result}")
    yield "C"

for item in main_gen():
    print(item)

"""
A
B
결과 수신: 서브 작업 완료
C
"""
```

## 주의사항

### 1. 일회성 소모(Exhaustion)
> 제너레이터는 한 번 순회하면 고갈(exhaust)되어 빈 상태가 됨. 데이터를 여러 번 순회해야 한다면 리스트로 변환하거나, 제너레이터를 반환하는 팩토리 함수/커스텀 `Iterable` 클래스를 만들어야 함.

### 2. 제너레이터 표현식의 평가 시점 (PEP 289)
> PEP 289 명세에 따르면, 제너레이터 표현식에서 가장 바깥쪽 `for` 의 이터러블(iterable)만 생성 시점에 즉시 평가되고, 본문 식과 `if` 조건 등은 소비 시점에 지연 평가(Late Binding)됨.

```python
x = 10
nums = [1, 2, 3]
gen = (n + x for n in nums)

nums = [100, 200]  # 영향 없음 (이미 생성 시점에 기존 리스트가 바인딩됨)
x = 1000           # 영향 있음! (본문 식의 x는 next() 호출 시점에 평가됨)

print(list(gen))   # [1001, 1002, 1003]
```

### 3. `GeneratorExit` 무시 금지
> 제너레이터가 끝까지 소비되지 않고 가비지 컬렉션되거나, `.close()`가 호출되면 내부에서 `GeneratorExit`가 발생함. `except GeneratorExit:` 블록 안에서 또 `yield`를 호출하면 **`RuntimeError: generator ignored GeneratorExit`** 가 발생함. 정리(`finally`) 코드만 작성해야 함.

### 4. 의도치 않은 StopIteration 전파 방지 (PEP 479)
> 과거 파이썬에서는 제너레이터 내부에서 `next(empty_iter)`를 호출해 `StopIteration`이 발생하면, 제너레이터가 조용히 정상 종료된 것처럼 묻히는 버그가 흔했다. PEP 479 이후(Python 3.7+) 제너레이터 내부에서 처리되지 않은 `StopIteration`이 발생하면 **RuntimeError: generator raised StopIteration** 으로 변환되어 즉시 버그를 드러냄.

### 5. 정적 타입 힌팅 (`typing` / `collections.abc`)
> 제너레이터의 정확한 타입 시그니처는 `Generator[YieldType, SendType, ReturnType]` 입니다.

- `send`와 `return`을 쓰지 않는 일반적인 읽기 전용 제너레이터라면 `Generator[str, None, None]` 대신 추상화 수준이 높은 `Iterator[str]` 또는 **`Iterable[str]`**로 반환 타입을 지정하는 것이 Pythonic 하다. (추후 구현을 리스트나 다른 이터레이터로 바꾸더라도 호출부 인터페이스가 깨지지 않기 때문)

```python
from collections.abc import Iterator, Generator

# 단순 생성기라면 Iterator 권장
def yield_abc() -> Iterator[str]:
    yield from "ABC"

# send/return까지 쓰는 코루틴 형태라면 Generator 명시
def accumulator() -> Generator[int, int, str]:
    total = 0
    while (val := (yield total)) > 0:
        total += val
    return "Done"
