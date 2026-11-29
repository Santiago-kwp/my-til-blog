import multiprocessing
import time
import queue

def make_gimbap(order_num, item_made):
    name = multiprocessing.current_process().name
    print(f'{name} 은 김밥 준비 중 - 주문번호 # {order_num}')
    time.sleep(5)
    item_made.put(f"김밥 #{order_num}")
    print(f'김밥 - 주문번호 #{order_num} 완성 by {item_made}')

def make_ramen(order_num, item_made):
    name = multiprocessing.current_process().name
    print(f'{name} 은 라면 준비 중 - 주문번호 # {order_num}')
    time.sleep(2)
    item_made.put(f"라면 #{order_num}")
    print(f'라면 - 주문번호 #{order_num} 완성 by {item_made}')

def working(task_queue, item_made, order_num, lock):
    break_count = 0
    name = multiprocessing.current_process().name
    while True:
        try:
            task = task_queue.get_nowait()
        except queue.Empty:
            print(f"{name} 은 할 일이 없음 ...")
            if break_count > 1:
                break # stop idle for too long
            else:
                break_count += 1
            time.sleep(1)
        else:
            lock.acquire()
            try:
                current_num = order_num.value
                order_num.value = current_num + 1
            finally:
                lock.release()
            task(current_num, item_made)
            break_count = 0

if __name__ == "__main__":

    print("Py-김밥집에 온 것을 환영합니다. 주문해주세요")

    gimbap_num = input("김밥 몇 줄을 주문하시겠습니까?")
    ramen_num = input("라면 몇 그릇을 주문하시겠습니까?")

    s = time.perf_counter()

    task_queue = multiprocessing.Queue()
    item_made = multiprocessing.Queue()
    order_num = multiprocessing.Value("i", 0)
    lock = multiprocessing.Lock()

    for i in range(int(gimbap_num)):
        task_queue.put(make_gimbap)
    for i in range(int(ramen_num)):
        task_queue.put(make_ramen)
    
    staff1 = multiprocessing.Process(
        target=working,
        name="김씨",
        args=(
            task_queue,
            item_made,
            order_num,
            lock
        ),
    )

    staff2 = multiprocessing.Process(
        target=working,
        name="이씨",
        args=(
            task_queue,
            item_made,
            order_num,
            lock
        ),
    )

    staff1.start()
    staff2.start()

    staff1.join()
    staff2.join()

    print("모든 주문이 완료되었습니다!")
    print("주문은 다음과 같이 완성되었습니다.")

    while not item_made.empty():
        print(item_made.get())
    
    elapsed = time.perf_counter() - s

    print(f"주문이 {elapsed:0.2f}초 만에 완료되었습니다.")

"""
Py-김밥집에 온 것을 환영합니다. 주문해주세요
김밥 몇 줄을 주문하시겠습니까?3
라면 몇 그릇을 주문하시겠습니까?2
김씨 은 할 일이 없음 ...
이씨 은 김밥 준비 중 - 주문번호 # 0
김씨 은 김밥 준비 중 - 주문번호 # 1
김밥 - 주문번호 #0 완성 by <multiprocessing.queues.Queue object at 0x105e92c10>
이씨 은 김밥 준비 중 - 주문번호 # 2
김밥 - 주문번호 #1 완성 by <multiprocessing.queues.Queue object at 0x107b62c10>
김씨 은 라면 준비 중 - 주문번호 # 3
라면 - 주문번호 #3 완성 by <multiprocessing.queues.Queue object at 0x107b62c10>
김씨 은 라면 준비 중 - 주문번호 # 4
김밥 - 주문번호 #2 완성 by <multiprocessing.queues.Queue object at 0x105e92c10>
이씨 은 할 일이 없음 ...
라면 - 주문번호 #4 완성 by <multiprocessing.queues.Queue object at 0x107b62c10>
김씨 은 할 일이 없음 ...
이씨 은 할 일이 없음 ...
김씨 은 할 일이 없음 ...
이씨 은 할 일이 없음 ...
김씨 은 할 일이 없음 ...
모든 주문이 완료되었습니다!
주문은 다음과 같이 완성되었습니다.
김밥 #0
김밥 #1
라면 #3
김밥 #2
라면 #4
주문이 12.18초 만에 완료되었습니다.
"""