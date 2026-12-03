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