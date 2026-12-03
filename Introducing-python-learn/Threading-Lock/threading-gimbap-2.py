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