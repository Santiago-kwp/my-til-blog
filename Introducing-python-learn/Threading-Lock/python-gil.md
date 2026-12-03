# Python의 전역 인터프리터 잠금(GIL) 해제에 대하여

## Python의 전역 인터프리터 잠금(GIL)이란?

> Rust와 같은 프로그래밍 언어를 다룬 경험이 있다면, mutex에 대해서 이미 들어봤을 것이다. mutex(뮤텍스)는 "mutual exclusion"(상호배제)의 줄임말이다. 뮤텍스는 한 번에 하나의 스레드만 데이터에 접근할 수 있도록 보장한다. 그래서 여러 스레드가 동시에 데이터를 수정하는 것을 방지할 수 있다. 즉, 키를 보유한 하나의 스레드를 제외한 다른 스레드가 데이터에 접근하지 못하도록 하는 일종의 '자물쇠' 역할이다.

> GIL은 형식상 뮤텍스이다. 한 번에 하나의 스레드만 Python 인터프리터에 접근할 수 있다. 이 GIL 때문에 Python에서는 진정한 멀티스레딩 프로세스가 허용되지 않았고, GIL을 제거하고 멀티스레딩을 허용하여 Python 속도를 높이려는 시도들이 여럿 있었다. 최근 Python 3.13에서는 GIL 없이 Python을 사용할 수 있는 옵션이 도입되었다. 

## 처음 GIL이 구현된 이유

> 멀티 스레딩을 갖춘 다른 프로그래밍 언어에서는 여러 스레드가 데이터를 수정할 때 문제가 발생하는 경우가 있으며, 최종 결과가 어느 스레드나 프로세스가 먼저 끝나는지에 따라 달라질 수 있다. Rust와 같은 언어는 프로그래머가 경쟁 상태를 방지하기 위해 뮤텍스를 사용해야 하기 때문에 배우기 어려운 경우가 많다.

> Python에서 모든 객체는 자신에게 정보를 요청하는 객체의 수를 추적하는 참조 카운터(Reference Counter)를 가지고 있다. 이 참조 카운터 값이 0에 도달하면 GIL로 인해 Python에 경쟁 상태가 없다는 뜻이므로 해당 객체가 더 이상 필요하지 않으며 가비지 컬렉션이 가능하다고 확실하게 메모리에서 해제할 수 있다.

> 1991년 Python이 처음 출시됬을 당시는 대부분의 개인용 컴퓨터에는 코어가 하나뿐이었고, 멀티스레딩 지원을 요청한 프로그래머는 많지 않았다. GIL을 사용하면 프로그램 구현 시 생기는 많은 문제를 해결할 수 있고, 코드 유지 관리도 더 쉬워진다. 이러한 이유로 Guido van Rossum은 1992년에 GIL을 추가했다.

> 일단 GIL 이 있는 상태에서 진정한 동시성(true concurrency)이 어떻게 작동하는지 살펴보자

## GIL에 대한 찬반
### Pros
- Simpler non-atomic reference counting
- Reduced risk of race conditions when asseccing Python objects
- straightforward CPython implementation
- Predictable performance characteristics for code that doesn't rely on the true parallelism

### Cons
- CPU-bound threads cannot run in parallel
- Limited scaling on multicore processors
- Requires workarounds such as multiprocessing or native extensions


## Python에서의 멀티 프로세싱
> 먼저 Python 개발자가 멀티프로세싱 라이브러리를 사용하여 진정한 동시성을 얻는 방법을 먼저 알아보자. 
멀티프로세싱 표준 라이브러리는 로컬과 원격 동시성을 모두 제공한다. 


[jetbrain 원문](https://blog.jetbrains.com/ko/pycharm/2025/08/faster-python-unlocking-the-python-global-interpreter-lock/)
