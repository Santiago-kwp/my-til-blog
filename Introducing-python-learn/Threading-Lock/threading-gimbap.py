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