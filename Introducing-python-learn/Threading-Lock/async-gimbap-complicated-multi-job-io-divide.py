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

