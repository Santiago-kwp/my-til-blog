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