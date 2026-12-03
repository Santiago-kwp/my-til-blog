import asyncio
import time

order_queue = asyncio.Queue()

order_num = 0

async def take_order():
    global order_num

    order_num += 1
    print(f"김밥 및 라면 - 주문번호 #{order_num} 주문 접수 중 ...")
    # gimbap_num = input("김밥 몇 줄을 주문하시겠습니까?")
    gimbap_num = await asyncio.to_thread(input, "김밥 몇 줄을 주문하시겠습니까?")
    for i in range(int(gimbap_num)):
        await order_queue.put(make_gimbap(f"김밥{i:02d} - 주문번호 #{order_num}"))
    # ramen_num = input("라면 몇 그릇을 주문하시겠습니까?")
    ramen_num = await asyncio.to_thread(input, "라면 몇 그릇을 주문하시겠습니까?")
    for i in range(int(ramen_num)):
        await order_queue.put(make_ramen(f"라면{i:02d} - 주문번호 #{order_num}"))   
    print(f"주문번호 #{order_num} 주문 접수 완료!")
    await order_queue.put(take_order())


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