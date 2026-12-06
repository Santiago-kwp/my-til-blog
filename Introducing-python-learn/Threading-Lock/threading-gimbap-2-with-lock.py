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