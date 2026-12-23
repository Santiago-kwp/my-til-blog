
## 01. Python으로 GUI를 만드는 법

### Tkinter 라이브러리

> Tkinter 라이브러리: Python으로 그래픽 기반(GUI)의 프로그램을 만들기 위한 도구


```python
from tkinter import *

root = TK() # Tk() 객체 호출 root에 담아서 사용
root.mainloop() # mainloop()로 계속 창 대기 상태
```

### Tkinter 구성요소

|요소 명칭|설명|비고|
|---|---|---|
|Button|이벤트를 발생시키는 버튼을 만든다.|★★★|
|Canvas|선을 그리거나 도형을 그릴 수 있는 캔버스를 만든다.|★|
|Checkbutton|몇 개의 옵션을 선택할 수 있는 버튼을 만든다.|★|
|Entry|텍스트를 입력할 수 있는 한 줄짜리 칸을 만든다.|★★★|
|Frame|Root 아래 다시 여러 위젯을 묶는 컨테이너를 만든다.|★|
|Label|사용자에게 보여질 한 줄짜리 텍스트를 넣는다.|★★★|
|Listbox|리스트 중 하나를 선택한다.|★|
|Menubutton|Root에 Menu를 만든다.|★★|
|Menu|메뉴버튼 아래 각각의 메뉴를 구성한다.|★★|
|Message|사용자에게 여러 줄의 텍스트를 보여준다.|★|
|Radiobutton|여러 옵션 중 하나를 선택한다.|★|
|Scale|슬라이더를 사용한 위젯을 제공한다.||
|Scrollbar|여러 리스트를 스크롤바가 있는 박스로 보여준다.||
|Text|여러 줄의 텍스트를 사용자에게 보여준다.|★★|
|Toplevel|독립된 윈도우 창을 하나 더 띄운다.||
|Spinbox|화살표로 숫자의 크기를 올리거나 내리는 창을 만든다.||
|PanedWindow|정렬된 여러개의 프레임 판을 만든다.||
|LabelFrame|이름이 있는 프레임을 만든다.|★|
|tkMessageBox|사용자에게 메시지 박스에 메시지를 실어 출력한다.|★|

### 레이블, 엔트리, 버튼 위젯

```python
from tkinter import *
root = Tk()

label = Label(root, text="Welcome, Please input your name") # Label을 root에 text로 생성
label.pack() # pack으로 위치시키기

entry = Entry(root)
entry.pack()

button = Button(root, text="확인")
button.pack()
```


![alt text](label_entry_button.png)

### 레이블, 엔트리, 버튼 위젲 옵션 알아보기

```python
a = Label(Master, Option, ...)
b = Entry(Master, Option, ...)
c = Button(Master, Option, ...)
```

|명칭|설명|사용법|
|---|---|---|
|bg|background, 배경색|bg="pink"|
|bd|border line, 테두리 굵기|bd=3|
|font|글씨체|font="arial"|
|fg|글씨의 색|fg="red"|
|text|위젯에 들어갈 내용|text="blah blah"|
|height|위젯의 세로 크기|height=100|
|width|위젯의 가로 크기|width=100|
|highlightcolor|위젯이 선택되었을 때 나타날 색|highlightcolor="beige"|
|cursor|위젯이 마우스를 올릴 때 나타나는 커서 모양|cursor="pirate"|

[예시]

```python
from tkinter import *
root = Tk()

label = Label(root, text="반갑습니다. 당신의 이름을 입력하시오", bg="beige", font="arial")
label.pack()

entry = Entry(root, text="여기에 입력하시오.", bd=5, cursor="pirate") # 엔트리에 cursor 옵션은 적용되지 않음
entry.pack()

button = Button(root, text="확인", fg="red", cursor="arrow", height=10)
button.pack()
```

![alt text](label_entry_button_ex1.png)

### 함수를 이용하여 버튼으로 동작 만들기

아래와 같은 함수를 콜백함수를 만들어보자.

```python
def buttonclick():
    """
    버튼을 클릭할 경우 엔트리에 사용자가 입력한 텍스트를 출력하고
    label의 폰트색을 사용자가 입력한 텍스트로 변경한 뒤 엔트리를 지우는 콜백함수
    """
    ent_text = et.get() # et.get() 엔트리에 있는 값을 읽어서 반환함
    print(ent_text)
    lb['fg'] = ent_text # fg:폰트색
    et.delete(0, len(et.get())) # et(엔트리)에 있는 값을 삭제(.delete) 한다.

window = Tk()
window.title("버튼 이벤트 만들기") # 창 제목

lb = Label(window, text="아래 빈칸에 텍스트를 입력하세요", width=40)
et = Entry(window, width=40)
bt = Button(window, text="확인", width=40, bg="pink", command=buttonclick)

lb.pack()
et.pack()
bt.pack()

window.mainloop()

```

![alt text](label_entry_button_func_ex1.png)

### message 박스 만들기

```python
from tkinter import *
from tkinter import messagebox

def buttonclick():
    """
    버튼을 클릭할 경우 엔트리에 사용자가 입력한 텍스트를 출력하고
    label의 폰트색을 사용자가 입력한 텍스트로 변경한 뒤 엔트리를 지우는 콜백함수
    """
    ent_text = et.get() # et.get() 엔트리에 있는 값을 읽어서 반환함
    print(ent_text)
    lb['fg'] = ent_text # fg:폰트색
    et.delete(0, len(et.get())) # et(엔트리)에 있는 값을 삭제(.delete) 한다.

    messagebox.showinfo("제목", ent_text+"(으)로 색을 변경합니다.")

window = Tk()
window.title("버튼 이벤트 만들기") # 창 제목

lb = Label(window, text="아래 빈칸에 텍스트를 입력하세요", width=40)
et = Entry(window, width=40)
bt = Button(window, text="확인", width=40, bg="pink", command=buttonclick)

lb.pack()
et.pack()
bt.pack()

window.mainloop()
```

![alt text](label_entry_button_func_ex2.png)

### 위젯을 격자로 위치시키기 Grid Manager

```python
from tkinter import *

r = Tk()
r.title("ID와 PW 입력창")
lb1 = Label(r, text="아이디")
lb2 = Label(r, text="비밀번호")
ent1 = Entry(r)
ent2 = Entry(r)

btn = Button(r, text="확인") # 위젯 생성 완료

lb1.grid(row=0, column=0) # 배치 시작 - 라벨 | 엔트리
ent1.grid(row=0, column=1)
lb2.grid(row=1, column=0)
ent2.grid(row=1, column=1)
btn.grid(row=2, column=0, columnspan=2) # 셀 병합 효과 - columnspan으로 합치기
r.mainloop()
```

![alt text](grid_manager_ex1.png)


### 위젯을 절대 위치를 지정하여 위치시키기 - Place Manager
```python

r = Tk()
r.title("ID와 PW 입력창")
r.geometry("210x70")
lb1 = Label(r, text="아이디")
lb2 = Label(r, text="비밀번호")
ent1 = Entry(r)
ent2 = Entry(r)
btn = Button(r, text="확인") # 위젯 생성 완료

lb1.place(x=0, y=0)
ent1.place(x=60, y=0)
lb2.place(x=0, y=20)
ent2.place(x=60, y=20)
btn.place(x=60, y=40)
r.mainloop()
```
