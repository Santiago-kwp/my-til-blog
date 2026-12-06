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