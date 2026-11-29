import multiprocessing
import time

def make_gimbap(order_num):
    print(f'김밥 준비 - 주문 번호: #{order_num}')
    time.sleep(5)
    print(f'김밥 완료 - 주문 번호: #{order_num}')

if __name__ == "__main__":
    print("Number of available CPU:", multiprocessing.cpu_count())

    s = time.perf_counter()

    all_process = []

    for i in range(3):
        process = multiprocessing.Process(target=make_gimbap, args=(i,))
        process.start()
        all_process.append(process)
    
    for process in all_process:
        process.join()
    
    elapsed = time.perf_counter() - s

    print(f"김밥 주문 완료 in {elapsed:0.2f} 초.")

"""
Number of available CPU: 8
김밥 준비 - 주문 번호: #2
김밥 준비 - 주문 번호: #0
김밥 준비 - 주문 번호: #1
김밥 완료 - 주문 번호: #1
김밥 완료 - 주문 번호: #2
김밥 완료 - 주문 번호: #0
김밥 주문 완료 in 5.10 초.
"""