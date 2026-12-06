def accumulator():
    total = 0
    try:
        while True:
            # value = yield total 형태: total을 밖으로 내보내고, 다음 send 값을 value로 받음
            value = yield total  
            if value is not None:
                total += value
    except GeneratorExit:
        print("리소스 정리 중... (close 호출됨)")

acc = accumulator()
print(next(acc))      # 0 (최초 시작은 반드시 next() 또는 acc.send(None)이어야 함!)
print(acc.send(10))   # 10
print(acc.send(5))    # 15
acc.close()           # GeneratorExit 예외를 내부에 발생시켜 finally/except 블록 실행