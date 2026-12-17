### 도커를 '빌드 머신'으로 사용해 `EMBEDDED` 실행 파일 만들기

핵심 원리는 **"윈도우의 도커 안에 원격 우분투 PC와 똑같은 버전의 리눅스 환경을 만들고, 그 안에서 PyInstaller를 돌려 `EMBEDDED`을 뽑아내는 것"** 입니다.

#### 1단계: 원격 우분투 PC 버전 확인 (필수)

PyInstaller로 만든 실행 파일은 **빌드한 리눅스보다 구버전인 리눅스에서는 실행되지 않습니다(GLIBC 오류).** 먼저 원격 우분투 PC의 터미널에서 아래 두 명령어로 버전을 확인하세요.

```bash
lsb_release -a   # 예: Ubuntu 22.04.4 LTS 또는 24.04 LTS 확인
uname -m         # x86_64 확인
```

#### 2단계: `ffmpeg/ffmpeg` 바이너리 준비 (중요!)

기존 `.spec` 파일의 `binaries=[('ffmpeg/ffmpeg', 'ffmpeg/')]` 때문에 이 파일이 반드시 **리눅스 x86_64용**이어야 합니다.

- **주의:** 우분투 `apt`로 설치되는 `/usr/bin/ffmpeg`는 외부 시스템 라이브러리(`.so`)에 의존성이 걸려 있어, 그대로 묶으면 다른 PC에서 실행 시 라이브러리 누락 에러가 날 수 있습니다.
- **해결 방법 (가장 깔끔한 방식):**
  리눅스 `amd64`용 **정적(Static) 빌드 ffmpeg**를 받아서 교체해 주세요.
  1. [John Van Sickle FFmpeg Static Builds](https://johnvansickle.com/ffmpeg/) 또는 [BtbN FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds/releases)에서 `linux64` (또는 `amd64`)용 static release를 다운로드합니다.
  2. 압축을 풀어 안에 있는 `ffmpeg` 단일 파일만 꺼내서, 프로젝트 폴더의 `ffmpeg/ffmpeg` 파일을 덮어씌워 줍니다.

#### 3단계: `requirements.txt` 및 `Dockerfile.build` 작성

프로젝트 폴더(`EMBEDDED_Main.py`와 `.spec` 파일이 있는 곳)에 아래 두 파일을 만듭니다.

1. **`requirements.txt`** (기존에 쓰시던 라이브러리 + `pyinstaller`)

   ```text
   opencv-python
   pandas
   numpy
   pyinstaller
   ```

   _(코드에서 사용하는 다른 패키지 예: `pillow`, `pyserial`, `customtkinter` 등이 있다면 꼭 추가하세요.)_

2. **`Dockerfile.build`**
   _(1단계에서 확인한 우분투 버전이 `22.04`라면 `ubuntu:22.04`, `24.04`라면 `ubuntu:24.04`로 첫 줄을 맞춰주세요.)_

   ```dockerfile
   # 1단계에서 확인한 원격 우분투 PC와 동일한 버전 입력 (22.04 또는 24.04)
   FROM ubuntu:22.04

   WORKDIR /app
   ENV DEBIAN_FRONTEND=noninteractive

   # 빌드 및 Tkinter/OpenCV/UPX 실행에 필요한 시스템 패키지 설치
   RUN apt-get update && apt-get install -y --no-install-recommends \
       python3 \
       python3-pip \
       python3-venv \
       python3-tk \
       binutils \
       upx-ucl \
       libgl1 \
       libglib2.0-0 \
       && rm -rf /var/lib/apt/lists/*

   # 파이썬 가상환경 생성 및 패키지 설치
   RUN python3 -m venv /opt/venv
   ENV PATH="/opt/venv/bin:$PATH"

   COPY requirements.txt .
   RUN pip install --no-cache-dir --upgrade pip && \
       pip install --no-cache-dir -r requirements.txt

   # 소스코드 및 .spec 파일, static ffmpeg 복사
   COPY . .

   # ffmpeg 실행 권한 부여 (윈도우에서 복사 시 권한이 빠지는 문제 방지)
   RUN chmod +x /app/ffmpeg/ffmpeg

   # PyInstaller 빌드 실행 (.spec 파일 이름은 실제 파일명으로 맞추세요)
   RUN pyinstaller --clean --noconfirm EMBEDDED.spec
   ```

   _(참고: `.spec` 파일 이름이 `EMBEDDED.spec`이 아니라 다른 이름이라면 마지막 줄의 파일명을 실제 이름에 맞게 수정하세요.)_

#### 4단계: 윈도우에서 빌드 및 결과물(`EMBEDDED`) 꺼내기

윈도우 PowerShell을 열고 프로젝트 폴더로 이동한 뒤 아래 명령어를 순서대로 실행합니다.

```powershell
# 1. 도커로 리눅스용 PyInstaller 빌드 수행
docker build --platform linux/amd64 -f Dockerfile.build -t microq-builder .

# 2. 빌드된 이미지에서 결과물(EMBEDDED)만 윈도우 현재 폴더로 꺼내기
docker create --name temp-extract microq-builder
docker cp temp-extract:/app/dist/EMBEDDED ./EMBEDDED
docker rm temp-extract
```

성공하면 윈도우 프로젝트 폴더 안에 확장자 없는 리눅스용 실행 파일 **`EMBEDDED`**이 생성됩니다!

#### 5단계: 원격 우분투 PC에 배포 및 실행

1. 생성된 `EMBEDDED` 파일을 우분투 PC로 전송합니다.
   ```bash
   scp ./EMBEDDED 사용자계정@우분투IP:/home/사용자계정/
   ```
2. 우분투 PC에서 실행 권한을 주고 실행합니다.
   ```bash
   chmod +x ~/EMBEDDED
   ~/EMBEDDED
   ```
   _(만약 원격 SSH 터미널에서 실행하면서 우분투 PC의 물리 모니터에 GUI 창을 띄우려면 `DISPLAY=:0 ~/EMBEDDED` 형태로 실행하시면 됩니다.)_

---

### 💡 진행 시 참고 팁

- 만약 우분투 PC가 GUI가 깔려있지 않은 최소 설치(Server) 버전이라면 `EMBEDDED` 실행 시 `libGL.so.1` 관련 에러가 날 수 있습니다. 그럴 땐 우분투 PC에 딱 한 번만 `sudo apt install libgl1 libglib2.0-0`를 설치해 주시면 해결됩니다. (일반 Ubuntu Desktop이라면 이미 설치되어 있어 바로 실행됩니다.)
- 빌드 중 특정 파이썬 모듈을 못 찾는다는 에러가 뜨면 `requirements.txt`나 `.spec`의 `hiddenimports`에 해당 모듈을 추가한 뒤 4단계를 다시 돌리시면 됩니다.
