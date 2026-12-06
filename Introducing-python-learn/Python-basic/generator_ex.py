import inspect

def gen_func():
    yield 1
    yield 2

g = gen_func()  # 이 시점에는 함수 내부 코드가 단 한 줄도 실행되지 않음!
print(iter(g) is g)  # True (제너레이터 자체가 이터레이터)

print(inspect.getgeneratorstate(g))  # GEN_CREATED (생성됨)
next(g)
print(inspect.getgeneratorstate(g))  # GEN_SUSPENDED (일시 정지)
try:
    next(g)
    next(g)
except StopIteration:
    print(inspect.getgeneratorstate(g))  # GEN_CLOSED (종료됨)