# async/await와 threading을 활용한 동시성

> Python으로 개발한 경험이 있다면, 특히 `FastAPI`나 `discord.py` 같은 프레임워크나 라이브러리를 사용해 봤다면 `async/await` 또는 `asyncio`를 사용한 경험이 있을 것이다. "Python 멀티스레딩은 진짜가 아니다"라는 말을 봤을 수도 있고, GIL에 대해서 알고 있을 수도 있다.

## 멀티스레딩이란?

> 프로그래밍에서 멀티스레딩(multithreading)이란 하나의 프로그램에서 여러 개의 연속적인 작업(즉, 스레드)을 동시에 실행할 수 있는 능력을 의미한다. 이러한 스레드는 단일 프로세스 코어에서 실행될 수도 있고, 여러 코어에 분산되어 실행될 수도 있다.

> 하지만, Python에서는 GIL의 제약 때문에 멀티스레딩이 단일 코어에서만 처리된다. 예외적으로 GIL을 제거한 nogil(스레드 프리라고도 함) Python도 있지만, 이 글에서는 GIL이 항상 있다고 전제한다.

## 동시성이란?

> 프로그래밍에서 동시성이란 컴퓨터가 한 번에 여러 작업을 수행하거나, 실제로는 단일 프로세서에서 여러 작업이 번갈아 실행되더라도 동시에 여러 작업을 수행하는 것처럼 보이는 상태를 의미한다. 프로그램의 여러 구성 요소 간 리소스와 상호작용을 관리하여 서로 다른 작업이 독립적으로, 시간을 겹쳐 진행될 수 있게 한다.

### 동시적으로 보이는 Python의 `async`와 `threading`

> 대략적으로 Python의 `async`와 `threading` 라이브러리는 모두 동시성이 구현된 것처럼 보이도록 한다. 하지만 실제로 CPU가 완전히 동시에 여러 작업을 처리하고 있는 것은 아니다. 단지 그렇게 보일뿐.

> 손님을 초대해 여러 디너 코스를 준비하고 있다고 상상해 보세요. 일부 요리는 조리하는 데 시간이 걸립니다. 예를 들어, 오븐에서 구워야 하는 파이나 가스레인지 위에서 천천히 끓여야 하는 수프가 그렇습니다. 이 요리가 완성되기를 기다리는 동안 가만히 서서 기다리기만 하지는 않습니다. 그 사이에 다른 일을 처리합니다. 이것이 바로 Python의 동시성과 유사합니다.

> Python 프로세스가 어떤 작업이 완료되기를 기다리기는 경우가 있다. 예를 들어, 입출력(I/O) 프로세스를 운영 체제가 처리하고 있으면 Python 프로세스가 그저 기다리고 있을 수 있다. 이때 `async`를 사용하면 기다리는 동안 다른 Python 프로세스를 실행할 수 있다.

### 제어와 주체 차이

> `asyncio`와 `threading`이 모두 동시적으로 보인다면 둘 사이에는 어떤 차이가 있을까? 가장 큰 차이점은 언제 어떤 프로세스를 실행할지 결정하는 주체에 있다. `async/await` 방식은 때때로 협력형 동시성이라고 불린다. 코루틴(coroutine)이나 퓨처(future)는 제어권을 다른 코루틴이나 퓨처에 넘겨, 다른 프로세스가 실행되도록 한다. 반면 `threading`에서는 어떤 프로세스를 실행할지 운영 체제의 관리자가 제어한다.

![alt text](multithreading-asyncio.png)

> 협력형 동시성은 마이크를 돌려가며 발언하는 회의에 비유할 수 있다. 마이크를 가진 사람이 말을 하고, 더 이상 할 말이 없으면 다른 사람에게 마이크를 넘기는 것. 반면, 멀티스레딩은 회의 사회자가 누가 발언할지를 지정해주는 방식이라고 할 수 있다. 

## Python 으로 동시성 코드 작성해보기

이제 Python에서 동시성이 실제로 어떻게 동작하는지 확인해보자.

### Python에서 `async/await`의 작동 방식

> `asyncio` 패키지는 Python 3.4에서 도입되었으며, `async`와 `await` 키워드는 Python 3.5에서 도입되었다. `async/await`를 가능하게 하는 주요 요소 중 하나는 코루틴 사용이다. Python의 코루틴은 일시 중지하고 메인 함수로 제어를 다시 넘길 수 있도록 재구성된 제너레이터이다.

김밥나라에 근무 중인 직원이 점주 한 명뿐이라고 가정하자. 주문은 선입선출 방식의 대기열로 처리되며, 비동기 작업은 수행할 수 없다.

```python
import time

def make_gimbap(order_num):
    print(f"김밥 준비 중 - 주문번호 #{order_num}")
    time.sleep(5)   # 김밥 만드는 시간
    print(f"김밥 완성 - 주문번호 #{order_num}")

def main():
    for i in range(3):
        make_gimbap(i)

if __name__ == "__main__":
    s = time.perf_counter()
    main()
    elapsed = time.perf_counter() - s
    print(f"주문이 {elapsed:0.2f}초 만에 완료되었습니다.")

"""
김밥 준비 중 - 주문번호 #0
김밥 완성 - 주문번호 #0
김밥 준비 중 - 주문번호 #1
김밥 완성 - 주문번호 #1
김밥 준비 중 - 주문번호 #2
김밥 완성 - 주문번호 #2
주문이 15.00초 만에 완료되었습니다.
"""
```

만약 김밥나라에 직원이 더 늘어나서, 여러 작업을 동시에 처리할 수 있다고 가정하자.

```python
import asyncio
import time

async def make_gimbap(order_num):
    print(f'김밥 만드는 중 - 주문번호 : #{order_num}...')
    await asyncio.sleep(5) # 김밥 만드는 시간
    print(f'김밥 완성 - 주문번호 : #{order_num}!')

async def main():
    order_queue = []
    for i in range(3):
        order_queue.append(make_gimbap(i))
    
    await asyncio.gather(*(order_queue))

if __name__ == "__main__":
    s = time.perf_counter()
    asyncio.run(main())
    elapsed = time.perf_counter() - s
    print(f"김밥 주문 완료 in {elapsed:0.2f} 초.")

"""
김밥 만드는 중 - 주문번호 : #0...
김밥 만드는 중 - 주문번호 : #1...
김밥 만드는 중 - 주문번호 : #2...
김밥 완성 - 주문번호 : #0!
김밥 완성 - 주문번호 : #1!
김밥 완성 - 주문번호 : #2!
김밥 주문 완료 in 5.00 초.
"""
```

- `asyncio`에서 제공하는 `run`과 `gather` 같은 함수, 그리고 `async`와 `await` 키워드를 사용하여 김밥을 동시에 말 수 있는 코루틴을 생성했다.


이제 직원이 두 명뿐이라서 한 번에 김밥을 두줄씩 말 수 있다고 가정하자.

```python
import asyncio
import time

order_queue = asyncio.Queue()

def take_order():
    for i in range(3):
        order_queue.put_nowait(make_gimbap(i))

async def make_gimbap(order_num):
    print(f'김밥 만드는 중 - 주문번호 : #{order_num}...')
    await asyncio.sleep(5) # 김밥 만드는 시간
    print(f'김밥 완성 - 주문번호 : #{order_num}!')

class Worker:
    def __init__(self, name):
        self.name = name

    async def work(self):
        while order_queue.qsize() > 0:
            print(f"{self.name} 은 일하는 중 ...")
            task = await order_queue.get()
            await task
            print(f"{self.name} 은 일 끝 ...")

async def main():
    staff1 = Worker("김씨")
    staff2 = Worker("이씨")
    take_order()
    await asyncio.gather(staff1.work(), staff2.work())

if __name__ == "__main__":
    s = time.perf_counter()
    asyncio.run(main())
    elapsed = time.perf_counter() - s
    print(f"김밥 주문 완료 in {elapsed:0.2f} 초.")

"""
김씨 은 일하는 중 ...
김밥 만드는 중 - 주문번호 : #0...
이씨 은 일하는 중 ...
김밥 만드는 중 - 주문번호 : #1...
김밥 완성 - 주문번호 : #0!
김씨 은 일 끝 ...
김씨 은 일하는 중 ...
김밥 만드는 중 - 주문번호 : #2...
김밥 완성 - 주문번호 : #1!
이씨 은 일 끝 ...
김밥 완성 - 주문번호 : #2!
김씨 은 일 끝 ...
김밥 주문 완료 in 10.02 초.
"""
```
- 대기열을 사용해 작업을 보류시키면 직원들이 작업을 하나씩 가져가 처리하게 된다.
- 위 예시에서는 `asyncio.Queue`를 작업 저장용으로 사용하지만, 다음 예시처럼 여러 종류의 작업이 있는 경우 더 다양하게 활용할 수 있다.

```python
import asyncio
import time

order_queue = asyncio.Queue()

order_num = 0

async def take_order():
    global order_num

    order_num += 1
    print(f"김밥 및 라면 - 주문번호 #{order_num} 주문 접수 중 ...")
    gimbap_num = input("김밥 몇 줄을 주문하시겠습니까?")
    for i in range(int(gimbap_num)):
        await order_queue.put(make_gimbap(f"김밥{i:02d} - 주문번호 #{order_num}"))
    ramen_num = input("라면 몇 그릇을 주문하시겠습니까?")
    for i in range(int(ramen_num)):
        await order_queue.put(make_ramen(f"라면{i:02d} - 주문번호 #{order_num}"))   
    print(f"주문번호 #{order_num} 주문 접수 완료!")
    #await order_queue.put(take_order())


async def make_gimbap(order_num):
    print(f'김밥 만드는 중 - 주문번호 : #{order_num}...')
    await asyncio.sleep(5) # 김밥 만드는 시간
    print(f'김밥 완성 - 주문번호 : #{order_num}!')

async def make_ramen(order_num):
    print(f'라면 만드는 중 - 주문번호 : #{order_num}...')
    await asyncio.sleep(2) # 라면 만드는 시간
    print(f'라면 완성 - 주문번호 : #{order_num}!')


class Worker:
    def __init__(self, name):
        self.name = name

    async def work(self):
        while True:
            if order_queue.qsize() > 0:
                print(f"{self.name} 은 일하는 중 ...")
                task = await order_queue.get()
                await task
                print(f"{self.name} 은 일 끝 ...")
            else:
                print(f"{self.name} 은 할 일이 없음 ...")
                await asyncio.sleep(1) # 휴식 시간
                

async def main():
    order_queue.put_nowait(take_order())
    staff1 = Worker("김씨")
    staff2 = Worker("이씨")
    await asyncio.gather(staff1.work(), staff2.work())

if __name__ == "__main__":
    s = time.perf_counter()
    asyncio.run(main())
    elapsed = time.perf_counter() - s
    print(f" 주문 완료 in {elapsed:0.2f} 초.")

"""
김씨 은 일하는 중 ...
김밥 만드는 중 - 주문번호 : #0...
이씨 은 일하는 중 ...
김밥 만드는 중 - 주문번호 : #1...
김밥 완성 - 주문번호 : #0!
김씨 은 일 끝 ...
김씨 은 일하는 중 ...
김밥 만드는 중 - 주문번호 : #2...
김밥 완성 - 주문번호 : #1!
이씨 은 일 끝 ...
김밥 완성 - 주문번호 : #2!
김씨 은 일 끝 ...
김밥 주문 완료 in 10.02 초.
"""
```
- 이 예시의 프로그램은 사용자 입력을 기다리면서 멈추고, 주문을 받지 않는 다른 직원까지도 뒤에서 작업을 멈춘다는 것이다.
- `input` 함수가 비동기가 아니기 때문에 `await`할 수 없어서다. 이 문제를 해결하려면
- `input("김밥 몇 줄을 주문하시겠습니까?")` 를 다음으로 바꿔야 한다.
- `await asyncio.to_thread(input, "김밥 몇 줄을 주문하시겠습니까?")`


=> `asyncio.to_thread`를 사용하여 `input` 함수를 별도의 스레드에 배치했다([이 문서](https://docs.python.org/3/library/asyncio-task.html#running-in-threads) 참조). 
> 단, 이 방식은 Python GIL이 있을 때에만 I/O 바운드 작업을 블로킹 해제할 수 있다는 점에 유의해야 한다.

- 위 코드를 실행해 보면, 터미널의 표준 I/O가 뒤섞여 출력되는 것을 볼 수 있다. 
- 사용자 I/O와 프로그램 실행 기록은 분리되어야 한다. 실행 기록은 로그로 저장해 두었다가 나중에 확인하자.

```python
import asyncio
import logging
import time

logger = logging.getLogger(__name__)
logging.basicConfig(filename="async-gimbap-complicated-multi-job.log", level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s", encoding="utf-8")
task_queue = asyncio.Queue()
order_num = 0
closing = False

async def take_order():
    global order_num
    global closing

    try:
        order_num += 1
        logger.info(f"김밥 및 라면 - 주문번호 #{order_num} 주문 접수 중 ...")
        print(f"김밥 및 라면 - 주문번호 #{order_num} 주문 접수 중 ...")
        gimbap_num = await asyncio.to_thread(input, "김밥 몇 줄을 주문하시겠습니까?")
        for i in range(int(gimbap_num)):
            await task_queue.put(make_gimbap(f"김밥{i:02d} - 주문번호 #{order_num}"))

        ramen_num = await asyncio.to_thread(input, "라면 몇 그릇을 주문하시겠습니까?")
        for i in range(int(ramen_num)):
            await task_queue.put(make_ramen(f"라면{i:02d} - 주문번호 #{order_num}"))
        logger.info(f"주문번호 #{order_num} 주문 접수 완료!")
        print(f"주문번호 #{order_num} 주문 접수 완료!, 기다려주세요!")
        await task_queue.put(take_order())
    except ValueError:
        print("프로그램을 종료합니다.")
        logger.info("프로그램을 종료합니다.")
        closing = True

async def make_gimbap(order_num):
    logger.info(f'김밥 만드는 중 - 주문번호 : #{order_num}...')
    await asyncio.sleep(5) # 김밥 만드는 시간
    logger.info(f'김밥 완성 - 주문번호 : #{order_num}!')

async def make_ramen(order_num):
    logger.info(f'라면 만드는 중 - 주문번호 : #{order_num}...')
    await asyncio.sleep(2) # 라면 만드는 시간
    logger.info(f'라면 완성 - 주문번호 : #{order_num}!')

class Staff:
    def __init__(self, name):
        self.name = name

    async def work(self):
        while True:
            if task_queue.qsize() > 0:
                logger.info(f"{self.name} 은 일하는 중 ...")
                task = await task_queue.get()
                await task
                task_queue.task_done
                logger.info(f"{self.name} 은 일 끝 ...")
            else:
                if closing:
                    logger.info(f"{self.name} 은 할 일이 없음 ... 프로그램 종료 대기 중 ...")
                    print(f"{self.name} 은 할 일이 없음 ... 프로그램 종료 대기 중 ...")
                    return
                await asyncio.sleep(1) # 휴식 시간

async def main():
    global task_queue
    task_queue.put_nowait(take_order())
    staff1 = Staff("김씨")
    staff2 = Staff("이씨")
    print("Py-김밥집에 온 것을 환영합니다. 주문해주세요")
    logger.info("Py-김밥집에 온 것을 환영합니다. 주문해주세요")
    await asyncio.gather(staff1.work(), staff2.work())
    logger.info("모든 작업이 완료되었습니다. 프로그램을 종료합니다.")

if __name__ == "__main__":
    s = time.perf_counter()
    asyncio.run(main())
    elapsed = time.perf_counter() - s
    logger.info(f"총 소요 시간: {elapsed:0.2f} seconds")
```

- 시뮬레이션 정보를 `log`에 기록하고, 터미널은 고객 메시지용으로만 두었다.
- 주문 과정에서 잘못된 입력이 발생하면 이를 포착하여, 사용자가 종료를 원한다고 가정하고 `closing` 플래그를 `True`로 전환한다.
- `closing` 플래그가 `True`로 설정되면, 직원은 `return`을 실행하여 코루틴의 무한 `while` 루프를 종료한다.

### Python에서 `threading`의 작동 방식

> 위 예시에서는 I/O 바운드 작업을 별도의 스레드에 배치했다. 그런데 모든 작업을 각각의 스레드에 넣고 동시에 실행되도록 만들 수는 없을까? `asyncio` 대신 `threading`을 써보자.

```python
import threading
import time

def make_gimbap(order_num):
    print(f'김밥 만드는 중 - 주문번호 : #{order_num}...')
    time.sleep(5) # 김밥 만드는 시간
    print(f'김밥 완성 - 주문번호 : #{order_num}!')

def main():
    order_queue = []
    for i in range(3):
        task = threading.Thread(target=make_gimbap, args=(i,))
        order_queue.append(task)
        task.start()
    for task in order_queue:
        task.join()

if  __name__ == "__main__":
    s = time.perf_counter()
    main()
    elapsed = time.perf_counter() - s
    print(f"주문이 {elapsed:0.2f}초 만에 완료되었습니다.")

"""
김밥 만드는 중 - 주문번호 : #0...
김밥 만드는 중 - 주문번호 : #1...
김밥 만드는 중 - 주문번호 : #2...
김밥 완성 - 주문번호 : #0!
김밥 완성 - 주문번호 : #2!
김밥 완성 - 주문번호 : #1!
주문이 5.00초 만에 완료되었습니다.
"""
```

직원이 두 명뿐일 경우, 직원 각각은 하나의 스레드로 표현되며, 모든 작업이 저장된 일반 목록에서 작업을 가져간다.

```python
import threading
import time

order_queue = []
def take_order():
    for i in range(3):
        order_queue.append(make_gimbap(i))

def make_gimbap(order_num):
    def making_gimbap():
        print(f'김밥 만드는 중 - 주문번호 : #{order_num}...')
        time.sleep(5) # 김밥 만드는 시간
        print(f'김밥 완성 - 주문번호 : #{order_num}!')
    return making_gimbap

def working():
    while len(order_queue) > 0:
        print(f"{threading.current_thread().name} 은 일하는 중 ...")
        task = order_queue.pop(0)
        task()
        print(f"{threading.current_thread().name} 은 일 끝 ...")

def main():
    take_order()
    staff1 = threading.Thread(target=working, name="김씨")
    staff1.start()
    staff2 = threading.Thread(target=working, name="이씨")
    staff2.start()
    staff1.join()
    staff2.join()

if  __name__ == "__main__":
    s = time.perf_counter()
    main()
    elapsed = time.perf_counter() - s
    print(f"주문이 {elapsed:0.2f}초 만에 완료되었습니다.")

"""
김씨 은 일하는 중 ...
김밥 만드는 중 - 주문번호 : #0...
이씨 은 일하는 중 ...
김밥 만드는 중 - 주문번호 : #1...
김밥 완성 - 주문번호 : #1!
김밥 완성 - 주문번호 : #0!
이씨 은 일 끝 ...
김씨 은 일 끝 ...
이씨 은 일하는 중 ...
김씨 은 일하는 중 ...
Exception in thread 김씨:
김밥 만드는 중 - 주문번호 : #2...
Traceback (most recent call last):
  File "C:\Python314\Lib\threading.py", line 1082, in _bootstrap_inner
    self._context.run(self.run)
    ~~~~~~~~~~~~~~~~~^^^^^^^^^^
  File "C:\Python314\Lib\threading.py", line 1024, in run
    self._target(*self._args, **self._kwargs)
    ~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\HydroSEM\dev\santiago\my-til-blog\Introducing-python-learn\Threading-Lock\threading-gimbap-2.py", line 19, in working
    task = order_queue.pop(0)
IndexError: pop from empty list
김밥 완성 - 주문번호 : #2!
이씨 은 일 끝 ...
주문이 10.01초 만에 완료되었습니다.
"""
```

- 위 코드는 실행 시 한 스레드에 오류가 발생한다.
- `task_queue` 가 비어있지 않을 때만 `while`루프가 돌도록 조건을 걸어두었지만, 경쟁 조건이 발생하여 에러가 발생한다.

### 경쟁 조건

> 경쟁 조건은 여러 스레드가 동시에 동일한 리소스나 데이터에 액세스하려고 할 때 발생하며 시스템에 문제를 일으킬 수 있다. 리소스에 접근하는 타이밍과 순서는 프로그램 로직에 중요하며, 여러 스레드가 예측할 수 없는 타이밍에 또는 서로 겹쳐서 공유 데이터에 액세스하거나 이를 수정하면 오류가 발생할 수 있다.

프로그램에서 발생하는 경쟁 조건을 해결하기 위해 `task_queue`에 lock을 넣자.

```python
import logging
import threading
import time

logger = logging.getLogger(__name__)
logging.basicConfig(filename="threading-gimbap-2.log", level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s", encoding="utf-8")
queue_lock = threading.Lock()
task_queue = []
order_num = 0
closing = False

def take_order():
    global order_num, closing
    try:
        order_num += 1
        logger.info(f"김밥 및 라면 - 주문번호 #{order_num} 주문 접수 중 ...")
        print(f"김밥 및 라면 - 주문번호 #{order_num} 주문 접수 중 ...")
        gimbap_num = input("김밥 몇 줄을 주문하시겠습니까?")
        for i in range(int(gimbap_num)):
            with queue_lock:
                task_queue.append(make_gimbap(f"김밥{i:02d} - 주문번호 #{order_num}"))
        ramen_num = input("라면 몇 그릇을 주문하시겠습니까?")
        for i in range(int(ramen_num)):
            with queue_lock:
                task_queue.append(make_ramen(f"라면{i:02d} - 주문번호 #{order_num}"))
        logger.info(f"주문번호 #{order_num} 주문 접수 완료!")
        print(f"주문번호 #{order_num} 주문 접수 완료!, 기다려주세요!")
        with queue_lock:
            task_queue.append(take_order)
    except ValueError:
        print("프로그램을 종료합니다.")
        logger.info("프로그램을 종료합니다.")
        closing = True

def make_gimbap(order_num):
    def making_gimbap():
        logger.info(f'김밥 만드는 중 - 주문번호 : #{order_num}...')
        time.sleep(5) # 김밥 만드는 시간
        logger.info(f'김밥 완성 - 주문번호 : #{order_num}!')
    return making_gimbap

def make_ramen(order_num):
    def making_ramen():
        logger.info(f'라면 만드는 중 - 주문번호 : #{order_num}...')
        time.sleep(2) # 라면 만드는 시간
        logger.info(f'라면 완성 - 주문번호 : #{order_num}!')
    return making_ramen

def working():
    while True:
        with queue_lock:
            if len(task_queue) == 0:
                if closing:
                    return
                else:
                    task = None
            else:
                task = task_queue.pop(0)
        if task:
            logger.info(f"{threading.current_thread().name} 은 일하는 중 ...")
            task()
            logger.info(f"{threading.current_thread().name} 은 일 끝 ...")
        else:
            logger.info(f"{threading.current_thread().name} 은 할 일이 없음 ...")
            time.sleep(1) # 휴식 시간

def main():
    print("Py-김밥집에 온 것을 환영합니다. 주문해주세요")
    logger.info("Py-김밥집에 온 것을 환영합니다. 주문해주세요")
    task_queue.append(take_order)
    staff1 = threading.Thread(target=working, name="김씨")
    staff2 = threading.Thread(target=working, name="이씨")
    staff1.start()
    staff2.start()
    staff1.join()
    staff2.join()
    logger.info("모든 작업이 완료되었습니다.")

if  __name__ == "__main__":
    s = time.perf_counter()
    main()
    elapsed = time.perf_counter() - s
    print(f"주문이 {elapsed:0.2f}초 만에 완료되었습니다.")
```

- `asyncio` 와 `threading`을 사용한 두 코드 스니펫을 비교해보면 결과는 비슷하다. 그러면 더 나은 것이 무엇이고, 둘 장 하나를 선택해야 하는 이유는 뭘까?
- 실용적인 관점에서 보면 `asyncio` 코드를 작성하는 것이 멀티스레딩보다 더 쉽다. 경쟁 조건이나 교착 상태 같은 문제를 신경 쓸 필요가 없기 때문이다.
- 제어가 기본적으로 코루틴 간에 전달되기 때문에 `lock`이 필요없다.
- 반면 Python 스레드는 병렬 실행이 가능하지만, GIL이 있는 한 대부분의 경우 실제로 병렬로 실행되지 않는다.

## 동시성의 이점

> 프로그래밍에서 왜 동시성을 사용해야 할까? 바로 속도 때문이다. 앞서 살펴본 것처럼 대기 시간을 줄이면 전체 작업을 더 빠르게 끝낼 수 있다. 컴퓨팅에는 다양한 형태의 대기 시간이 있으며, 각각의 경우에 따라 시간을 절약하기 위해 서로 다른 방법을 사용한다.

### I/O 바운드 작업

> 작업 또는 프로그램이 I/O 바운드라고 할 수 있는 경우는 해당 작업의 실행 속도가 기본적으로 파일이나 네트워크에서 읽어오거나 사용자 입력을 대기하는 등의 입출력을 처리하는 속도로 제한되는 경우다. 

> I/O 처리는 일반적으로 CPU 처리보다 느리므로 I/O가 많은 작업은 상당히 오래 걸릴 수 있다. 이러한 작업의 대표적인 예로는 데이터베이스에서 데이터 읽어오기, 웹 요청 처리, 대용량 파일 작업 등이 있다.

> `async/await` 동시성을 사용하면 처리 흐름을 블로킹 해제하고 대기하는 동안 다른 작업이 처리되도록 하여, I/O 바운드 작업 중 발생하는 대기 시간을 최적화할 수 있다.

> `async/await` 동시성은 데이터베이스와의 통신이나 웹 요청 처리가 많은 웹 애플리케이션 등의 여러 Python 애플리케이션에서 유용하게 활용된다. GUI(그래픽 사용자 인터페이스)에서도 `async/await` 동시성을 활용하면 사용자가 애플리케이션과 상호작용하는 동안 백그라운드 작업이 실행되도록 할 수 있다.

### CPU 바운드 작업

> 작업이나 프로그램이 CPU 바운드라고 할 수 있는 경우는 실행 속도가 기본적으로 CPU의 처리 속도로 제한될 때이다. 대표적인 예로는 이미지 또는 동영상 처리(예: 크기 변경, 편집)와 행렬 곱셈이나 머신러닝 모델 트레이닝과 같은 복잡한 수치 계산 작업이 있다.

> I/O 바운드 작업과 달리, CPU 바운드 작업은 CPU가 이미 해당 작업을 처리하는 데 사용되고 있기 때문에 `async/await` 동시성으로는 거의 최적화할 수 없다. 시스템에 CPU가 두 개 이상 있거나 일부 작업을 하나 이상의 GPU로 오프로드할 수 있다면, 스레드를 늘리고 멀티프로세싱을 수행하여 CPU 바운드 작업을 더 빠르게 완료할 수 있습니다. 멀티프로세싱은 CPU와 GPU의 활용을 최적화할 수 있으며, 이는 요즘 많은 머신러닝 및 AI 모델이 여러 GPU에서 트레이닝되는 이유이기도 하다.

> 그러나 이는 순수 Python 코드만으로는 수행하기 어렵다. Python 자체가 사용자가 저수준 컴퓨팅 프로세스를 직접 제어하지 않아도 되도록 추상화된 계층 구조로 설계되었기 때문이다. 게다가 Python의 GIL은 하나의 컴퓨터에서 여러 스레드가 Python 리소스를 공유하는 것을 제한한다. 최근 Python 3.13에서는 GIL을 제거할 수 있는 기능이 도입되어 진정한 멀티스레딩이 가능해졌다. GIL과 이를 제거하고 실행하는 방법에 대해서는 다음에 알아보자.