# Docker로 Debian 빌드 파일의 Ubuntu용 PyInstaller 실행 파일 빌드·배포 가이드

> 기존에 라즈베리파이를 통해서 돌아가던 서비스(예: `ÈMBEDDED.service`)를 라즈베리파이가 고장이 나거나 없을 경우 대체할 수 있는 fallback 서비스를 만들기 위해서 겪은 일련의 과정에 대한 내용 정리

> 핵심 과정: Windows PC의 `Docker` 안에 대상 `Ubuntu`와 같은 버전의 리눅스를 만들고, 그 안에서 `PyInstaller`로 `EMBEDDED` 실행 파일을 빌드한 뒤 `systemd` 서비스로 배포한다. 이 문서는 그 원리, 실제로 동작을 확인한 스크립트, 이후 비슷한 이식 작업에 쓸 체크리스트를 정리한다.

## 배경과 범위

> ARM 기반 Raspberry Pi(Debian 13)에서 돌던 Python GUI 프레임워크 기반 `EMBEDDED` 프로그램을, Pi가 고장 난 뒤 내부망의 x86_64 Ubuntu PC로 옮겨 fallback 서비스로 운영한 과정이다. 빌드는 Windows PC의 Docker Desktop(WSL2)에서 하고, Ubuntu PC에는 결과물만 옮긴다.

| 구분         | 기존                              | 이식 후                    |
| ------------ | --------------------------------- | -------------------------- |
| CPU 아키텍처 | ARM (Raspberry Pi)                | x86_64                     |
| OS           | Debian 13                         | Ubuntu 24.04               |
| 실행 형태    | `systemd` 서비스 EMBEDDED.service | 동일                       |
| 빌드 위치    | Raspberry Pi                      | Windows PC의 Docker (WSL2) |

> 이 문서는 **빌드, 패키징, 설치, 서비스 등록** 까지만 다룬다. 이름은 프로그램 `EMBEDDED`, 서비스 `EMBEDDED.service`, 설치 경로 `/opt/EMBEDDED`, 스펙 파일 `EMBEDDED.spec`으로 통일했다.

## 핵심 원리

`PyInstaller` 실행 파일은 빌드한 `OS`, `CPU 아키텍처`, `glibc` 버전에 묶인다. 그래서 배포 대상과 같은 조건의 리눅스에서 빌드해야 하고, Windows PC에서는 `Docker`가 그 리눅스를 대신 제공한다. 근거는 `PyInstaller` [FAQ](https://github.com/pyinstaller/pyinstaller/wiki/FAQ)에 있다.

| 원리                   | 내용                                                                                                            | 이 작업에서의 대응                                     |
| ---------------------- | --------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------ |
| 크로스 컴파일 불가     | `PyInstaller`는 크로스 컴파일러가 아니다. Linux용 파일은 Linux에서 빌드한다.                                    | Windows PC의 Docker 안 Linux에서 빌드                  |
| CPU 아키텍처           | `ARM`에서 만든 파일은 `x86_64`에서 실행되지 않고, 반대도 같다.                                                  | `--platform linux/amd64`로 이미지 생성                 |
| `glibc` 호환 방향      | `glibc`는 하위 호환은 되지만 상위 호환은 안 된다. 새 `glibc`에서 만든 파일은 오래된 시스템에서 실행되지 않는다. | 대상 PC와 같은 `Ubuntu 24.04` 이미지에서 빌드          |
| 외부 바이너리 의존성   | `apt`로 설치한 `ffmpeg`는 시스템 `.so`에 의존해, 다른 PC에서 라이브러리 누락 오류가 날 수 있다.                 | 정적(static) 빌드 `ffmpeg`를 받아 번들                 |
| 플랫폼별 네이티브 모듈 | 컴파일된 `.so` 모듈은 OS와 아키텍처마다 따로 만든다.                                                            | 대상용 `core.so`를 별도로 준비해 설치 때 교체          |
| Python 버전            | 빌드에 쓴 Python 인터프리터가 실행 파일에 함께 들어간다.                                                        | 개발 환경과 맞춘 Python 3.10을 `deadsnakes PPA`로 설치 |

---

### 참고: `deadsnakes PPA`란?

> `deadsnakes PPA`는 Ubuntu 기본 저장소에 없는 Python 버전을 `apt`로 설치할 수 있게 해 주는 외부 패키지 저장소입니다.

> `PPA`는 **Personal Package Archive** 의 약자로, Launchpad에서 개인이나 팀이 운영하는 `apt` 저장소입니다. `deadsnakes`는 그중 여러 Python 버전을 따로 빌드해 올려 두는 저장소이고, 커뮤니티가 관리합니다.

#### 왜 필요한가?

> Ubuntu 24.04의 기본 Python은 `3.12`입니다. 3.10이 필요하면 deadsnakes PPA로 기본 인터프리터 옆에 추가로 설치합니다. 기본 **python3를 바꾸지 않고 python3.10** 이라는 별도 이름으로 설치되므로 시스템 도구에는 영향이 없습니다.

> Launchpad 페이지를 보면 24.04(noble)에는 Python 3.7~3.11과 3.13이 올라와 있고, 3.12는 Ubuntu가 직접 제공해서 PPA에 없습니다. noble용 python3.10 패키지가 게시되어 있는 것도 확인됩니다.

#### `Dockerfile`에서의 흐름

1. `software-properties-common` 을 설치합니다. 최소 설치 서버나 컨테이너에는 `add-apt-repository`가 없을 수 있어서 이 패키지가 먼저 필요합니다.
2. `add-apt-repository ppa:deadsnakes/ppa`로 저장소 주소와 서명 키를 `apt` 설정에 등록합니다.
3. `apt-get update`로 새 저장소의 패키지 목록을 받아 옵니다.
4. `python3.10`, `python3.10-dev`, `python3.10-venv`를 설치합니다. `-dev`는 헤더 파일과 정적 라이브러리입니다. 이 PPA에는 `python3.10-tk`도 있어서, Tkinter 앱이라면 체크리스트의 해당 항목에 쓸 수 있습니다.

---

### 참고: `.so` 란?

> `.so`는 Shared Object의 약자로, 여러 프로그램이 실행 중에 함께 불러다 쓰는 공유 라이브러리 파일입니다.

#### `.so` 파일이 하는 일

> 프로그램이 쓰는 기능(압축, 암호화, 영상 디코딩 등)을 실행 파일 안에 전부 넣지 않고, 별도 파일로 빼 둔 것이 공유 라이브러리입니다. Windows의 `.dll`, macOS의 `.dylib`과 같은 역할입니다. 프로그램이 실행되면 리눅스의 동적 로더(`ld.so`)가 필요한 `.so`를 찾아 메모리에 올리고 프로그램과 연결합니다. 이 방식을 **동적 링크** 라고 합니다. 반대로 **라이브러리 코드를 실행 파일 안에 복사해 넣는 방식은 정적 링크** 입니다.

동적 링크를 쓰는 이유는 세 가지입니다.

- **공유:** 같은 라이브러리를 여러 프로그램이 한 벌로 함께 씁니다. 디스크와 메모리가 절약됩니다.
- **한 번에 패치:** `libssl` 같은 라이브러리에 보안 패치가 나오면 그 `.so` 하나만 갱신해도 이를 쓰는 모든 프로그램에 적용됩니다.
- **런타임 확장:** 플러그인이나 확장 모듈을 실행 중에 불러올 수 있습니다.

**활용 예시**

| 파일                   | 역할                                                      | 이 문서와의 관계                                                    |
| ---------------------- | --------------------------------------------------------- | ------------------------------------------------------------------- |
| `libc.so.6`            | C 표준 라이브러리(glibc). 거의 모든 프로그램이 사용합니다 | "GLIBC_2.xx not found" 오류가 이 파일의 버전 문제입니다             |
| `libGL.so.1`           | OpenGL 그래픽 라이브러리                                  | OpenCV 계열 프로그램이 서버 최소 설치 PC에서 찾지 못하는 파일입니다 |
| `libz.so`, `libssl.so` | 압축(zlib), TLS 암호화(OpenSSL)                           | 대부분의 프로그램이 공통으로 씁니다                                 |
| `libpython3.10.so`     | Python 인터프리터 자체                                    | PyInstaller 실행 파일에 함께 들어갑니다                             |
| `core.so` 같은 모듈    | 직접 컴파일한 네이티브 모듈                               | 플랫폼마다 따로 만들어야 합니다                                     |

프로그램이 어떤 `.so`에 의존하는지는 `ldd`로 볼 수 있습니다. `libxxx.so.N` 형태의 이름에 붙은 번호는 버전이고, 로더는 이 번호까지 일치하는 파일을 찾습니다.

```bash
ldd /usr/bin/ffmpeg
# libavcodec.so.NN => /lib/x86_64-linux-gnu/libavcodec.so.NN (0x...)
# libxxx.so.NN     => not found     ← 이런 줄이 있으면 실행이 실패한다
```

**apt ffmpeg에서 오류가 나는 이유**

`apt install ffmpeg`로 받은 ffmpeg는 동적 링크 빌드입니다. `/usr/bin/ffmpeg` 자체는 작은 껍데기이고, 실제 기능은 `libavcodec`, `libavformat`, `libx264` 같은 수십 개의 `.so`에 들어 있습니다. apt가 이 라이브러리들을 의존성으로 함께 설치해 주기 때문에 그 PC에서는 문제가 없습니다.

빌드 PC에서 `ffmpeg` 파일만 가져다 다른 PC에 놓으면 상황이 달라집니다. 그 PC에 같은 `.so`가 같은 버전으로 없으면 로더가 찾지 못해 `error while loading shared libraries: libxxx.so.N: cannot open shared object file`로 종료됩니다. `libGL.so.1` 오류도 같은 종류입니다. 대상 PC에 그 라이브러리가 없어서 나는 오류입니다. 해결도 같아서 `apt install libgl1`로 설치하면 됩니다.

PyInstaller가 도와 주는 부분도 있습니다. `binaries`에 넣은 파일이 링크한 `.so`를 분석해 일부를 함께 담기도 합니다. 그래도 완전히 믿기는 어렵습니다.

- libc 같은 핵심 시스템 라이브러리는 일부러 제외합니다.
- 실행 중에 `dlopen`으로 늦게 불러오는 라이브러리는 분석에서 빠질 수 있습니다.
- 담기는 `.so`는 빌드 컨테이너의 버전이라 대상 PC 환경과 어긋날 수 있습니다.

정적 빌드 ffmpeg는 필요한 코드가 모두 파일 하나에 들어 있어서 이런 변수가 없습니다. 받은 뒤 `ldd ffmpeg/ffmpeg`를 실행해 `not a dynamic executable`이 나오는지 확인하면 정적 빌드인지 바로 알 수 있습니다. 제가 열어 본 다운로드 페이지에는 "의존성이 없다"는 문구가 명시돼 있지 않았기 때문에, 이 확인 단계는 해 두시는 편이 안전합니다.

---

## 전체 흐름

_Diagram: 빌드는 Windows의 Docker에서 하고 실행은 Ubuntu PC에서 한다 (빌드부터 서비스 시작까지 · 6단계, 2개 환경)_

빌드 결과물은 tar.gz 하나로 Ubuntu PC에 넘어가고, 대상 PC에서는 압축을 풀고 `install.sh`를 실행하는 작업만 한다.

![alt text](process_wsl2+docker_build.png)

## 1단계: 대상 PC 확인

> 빌드 이미지의 베이스를 정하려면 먼저 대상 Ubuntu PC의 배포판, 아키텍처, glibc 버전을 확인해야 한다.

```bash
lsb_release -a   # 배포판과 버전 (예: Ubuntu 24.04 LTS)
uname -m         # 아키텍처 (x86_64)
ldd --version    # glibc 버전 (첫 줄에 표시)
```

| 확인 항목   | 결과를 반영하는 곳                                             |
| ----------- | -------------------------------------------------------------- |
| 배포판 버전 | Dockerfile의 `FROM ubuntu:24.04`                               |
| 아키텍처    | `docker build --platform linux/amd64`, 받을 ffmpeg 빌드(amd64) |
| glibc 버전  | 빌드 이미지의 glibc가 대상보다 새롭지 않은지 확인              |

## 2단계: 빌드 이미지 (Dockerfile)

이미지에는 빌드 도구(Python 3.10, venv, PyInstaller, 정적 ffmpeg)만 넣고 프로젝트 소스는 넣지 않는다. 소스는 3단계에서 컨테이너에 마운트한다. 파일 위치는 `docker/ubuntu2404/Dockerfile`이다.

```dockerfile
FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    software-properties-common \
    ca-certificates \
    curl \
    build-essential \
    zlib1g-dev \
    libncurses5-dev \
    libnss3-dev \
    libssl-dev \
    libreadline-dev \
    libffi-dev \
    wget \
    libbz2-dev \
    liblzma-dev \
    && add-apt-repository ppa:deadsnakes/ppa \
    && apt-get update && apt-get install -y \
    python3.10 \
    python3.10-dev \
    python3.10-venv \
    && rm -rf /var/lib/apt/lists/*

RUN curl -sS https://bootstrap.pypa.io/get-pip.py | python3.10 && \
    python3.10 --version && python3.10 -m pip --version

RUN curl -L https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz \
    -o /opt/ffmpeg.tar.xz \
    && tar -xf /opt/ffmpeg.tar.xz -C /opt \
    && rm /opt/ffmpeg.tar.xz

RUN --mount=type=cache,target=/root/.cache/pip \
    python3.10 -m venv /opt/venv && \
    /opt/venv/bin/pip install --no-cache-dir --upgrade pip wheel setuptools && \
    /opt/venv/bin/pip install --no-cache-dir pyinstaller cffi
```

| 블록                      | 역할                                                                                                                                             |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| `FROM ubuntu:24.04`       | 대상 PC와 같은 배포판. glibc가 대상보다 새롭지 않게 맞춘다.                                                                                      |
| 첫 번째 `apt-get` 블록    | 컴파일 도구와 개발 헤더를 설치하고, `deadsnakes PPA`로 Python 3.10을 추가한다. Ubuntu 24.04의 기본 Python은 3.12라서 3.10이 필요하면 PPA를 쓴다. |
| `get-pip.py`              | Python 3.10용 pip을 설치한다.                                                                                                                    |
| 정적 ffmpeg 다운로드      | `/opt/ffmpeg-*-amd64-static/ffmpeg`에 풀어 둔다. 3단계에서 프로젝트의 `ffmpeg/ffmpeg`로 복사한다.                                                |
| venv와 `pyinstaller cffi` | `/opt/venv`에 빌드 도구를 설치한다. 앱이 쓰는 패키지는 빌드할 때 `requirements.txt`로 설치한다.                                                  |

`RUN --mount=type=cache`는 BuildKit 문법이며 Docker Desktop에서는 기본으로 켜져 있다.

## 3단계: 빌드 스크립트

> 윈도우 PC의 `WSL2` 터미널에서 프로젝트 루트의 `build_ubuntu2404.sh` 하나로 이미지 빌드, `PyInstaller` 실행, 배포 패키지 생성을 끝낸다. 프로젝트는 `WSL2`의 리눅스 파일시스템(홈 디렉터리 아래)에 두는 편이 `/mnt/c` 아래보다 대체로 마운트 속도와 실행 권한 면에서 유리하다.

```bash
#!/usr/bin/env bash
set -e

IMAGE_NAME="embedded-ubuntu2404"
PROGRAM_NAME="EMBEDDED"

echo "=== 1. Docker 이미지 빌드 ==="
docker build \
  --platform linux/amd64 \
  -t "$IMAGE_NAME" \
  -f docker/ubuntu2404/Dockerfile \
  .

echo "=== 2. PyInstaller 빌드 실행 ==="
docker run --rm \
  --platform linux/amd64 \
  -v "$(pwd):/workspace" \
  -w /workspace \
  "$IMAGE_NAME" \
  bash -c "
    /opt/venv/bin/pip install -r requirements.txt &&
    mkdir -p ffmpeg &&
    cp /opt/ffmpeg-*-amd64-static/ffmpeg ./ffmpeg/ffmpeg &&
    chmod +x ./ffmpeg/ffmpeg &&
    /opt/venv/bin/pyinstaller EMBEDDED.spec
  "

echo "=== 3. 배포 패키지 준비 ==="
# dist/ 소유권 현재 사용자로 변경 (Docker가 root로 생성하므로)
sudo chown -R "$(id -u):$(id -g)" dist/

cp version.json dist/version.json
# CRLF → LF 변환 후 복사 (Windows에서 편집된 파일 대비)
sed 's/\r//' install.sh > dist/install.sh

tar -czf "${PROGRAM_NAME}_ubuntu2404.tar.gz" -C dist .

echo "=== 완료: ${PROGRAM_NAME}_ubuntu2404.tar.gz 생성됨 ==="
```

동작 순서는 다음과 같다.

1. 이미지 빌드: 2단계의 Dockerfile로 도구만 담은 이미지를 만든다. 두 번째부터는 레이어 캐시 덕분에 빠르다.
2. 컨테이너에서 빌드: 현재 폴더를 `/workspace`에 마운트하고, `requirements.txt` 설치, 정적 ffmpeg 복사와 실행 권한 부여, `pyinstaller EMBEDDED.spec` 실행을 차례로 한다. 결과물은 호스트의 `dist/`에 바로 생긴다.
3. 패키징: Docker가 root로 만든 `dist/`의 소유권을 바꾸고, `version.json`과 LF로 변환한 `install.sh`를 넣은 뒤 `tar.gz`로 묶는다.

소스를 이미지에 넣어 빌드하는 방식과 비교하면 다음과 같다.

| 구분 | A. 이미지 안에서 빌드                                                               | B. 소스를 마운트해 빌드 (이번 적용)                           |
| ---- | ----------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| 방식 | `COPY . .` 후 `RUN pyinstaller`, 끝나면 `docker create`와 `docker cp`로 결과물 추출 | 도구만 이미지에 두고 `docker run -v`로 소스를 마운트          |
| 장점 | 소스와 빌드 결과가 이미지 하나에 묶인다                                             | 이미지를 재사용하며 소스 수정마다 이미지를 다시 만들지 않는다 |
| 주의 | 소스가 바뀌면 `COPY` 이후 레이어를 다시 빌드한다                                    | 결과물이 root 소유로 생겨 `chown`이 필요하다                  |

## 4단계: 설치와 서비스 등록

설치 스크립트 `install.sh`가

- 실행 파일 복사,
- `systemd` 서비스 파일 생성,
- 부팅 시 자동 시작 등록,
- `SSH` 서버 설치와 활성화를 순서대로 처리한다.

### 설치 절차

```bash
# 빌드한 PC(WSL2)에서: dist/ 의 파일 3개를 대상 PC로 전송 (scp 예시)
cd dist
scp EMBEDDED version.json install.sh <사용자>@<Ubuntu PC IP>:~/

# 대상 Ubuntu PC에서: 세 파일이 있는 폴더에서 실행
# 대상용 core.so, _modules.json이 있으면 같은 폴더에 함께 둔다 (설치 때 복사된다)
sudo bash install.sh

# /opt/EMBEDDED/config 를 대상 환경에 맞게 수정한 뒤
sudo systemctl restart EMBEDDED.service
```

스크립트는 서비스를 `enable`만 하고 `start`는 하지 않는다. 처음에는 `restart`(또는 `start`)로 올린다.

### install.sh 전문

```bash
#!/bin/bash
set -e

### ===== 설정 =====
APP_NAME="EMBEDDED"
EXEC_FILE_NAME="EMBEDDED"     # 현재 디렉토리에 있어야 함
INSTALL_DIR="/opt/$APP_NAME"
SERVICE_FILE="/etc/systemd/system/$APP_NAME.service"
APP_USER="$SUDO_USER"

### ===== root 권한 확인 =====
if [ "$EUID" -ne 0 ]; then
  echo "sudo로 실행해야 합니다."
  exit 1
fi

echo "=== 1. 프로그램 폴더 생성 ==="
mkdir -p "$INSTALL_DIR"
mkdir -p "$INSTALL_DIR/config"
sudo chmod 777 "$INSTALL_DIR/config"

if [ ! -f "./$EXEC_FILE_NAME" ]; then
  echo "현재 디렉토리에 $EXEC_FILE_NAME 파일이 없습니다."
  exit 1
fi

echo "=== 2. 실행파일 복사 ==="
cp "./$EXEC_FILE_NAME" "$INSTALL_DIR/"
cp "./version.json" "$INSTALL_DIR/"
for FILE in "./core.so" "./_modules.json"; do
    if [ -f "$FILE" ]; then
        cp "$FILE" "$INSTALL_DIR/"
    fi
done
chmod +x "$INSTALL_DIR/$EXEC_FILE_NAME"
chown -R "$APP_USER":"$APP_USER" "$INSTALL_DIR"

echo "=== 3. systemd 서비스 파일 생성 ==="

cat <<EOF > "$SERVICE_FILE"
[Unit]
Description==$APP_NAME Service
After=network.target

[Service]
ExecStart=$INSTALL_DIR/$EXEC_FILE_NAME
WorkingDirectory=$INSTALL_DIR
User=root
Restart=always
RestartSec=30
KillSignal=SIGTERM
TimeoutStopSec=10

[Install]
WantedBy=multi-user.target
EOF

echo "=== 4. systemd 등록 ==="
systemctl daemon-reload
systemctl enable "$APP_NAME.service"

echo "=== 5. SSH 서버 설치 및 활성화 ==="

# openssh-server 설치 여부 확인
if ! dpkg -l | grep -q openssh-server; then
  # 패키지 목록 업데이트
  apt update

  echo "openssh-server 설치 중..."
  apt install -y openssh-server
else
  echo "openssh-server 이미 설치됨."
fi

# SSH 서비스 활성화
systemctl enable ssh

# SSH 시작
systemctl start ssh

# 상태 확인
if systemctl is-active --quiet ssh; then
  echo "SSH 서비스가 정상적으로 실행 중입니다."
else
  echo "SSH 서비스 실행 실패."
  exit 1
fi

# 포트 22 리스닝 확인
if ss -tuln | grep -q ":22"; then
  echo "SSH 포트 22 리스닝 확인됨."
else
  echo "SSH 포트 22가 열려있지 않습니다."
  exit 1
fi

echo "=== 완료 ==="
```

### 서비스 유닛 설정

| 항목                           | 값                       | 의미                                     |
| ------------------------------ | ------------------------ | ---------------------------------------- |
| `After`                        | `network.target`         | 네트워크 이후에 시작하도록 순서를 맞춘다 |
| `ExecStart`                    | `/opt/EMBEDDED/EMBEDDED` | 실행 파일                                |
| `WorkingDirectory`             | `/opt/EMBEDDED`          | 프로세스의 작업 디렉터리                 |
| `User`                         | `root`                   | 서비스를 실행하는 사용자                 |
| `Restart`, `RestartSec`        | `always`, `30`           | 종료되면 30초 뒤 다시 시작한다           |
| `KillSignal`, `TimeoutStopSec` | `SIGTERM`, `10`          | 중지 때 SIGTERM을 보내고 10초를 기다린다 |
| `WantedBy`                     | `multi-user.target`      | `enable`하면 부팅 때 자동 시작한다       |

### 관리 명령

```bash
sudo systemctl status EMBEDDED.service
sudo journalctl -u EMBEDDED.service -f    # 실시간 로그
sudo systemctl restart EMBEDDED.service
```

### 업데이트 절차

1. 새 빌드의 `EMBEDDED`, `version.json`, `install.sh`를 대상 PC로 옮기고, `sudo systemctl stop EMBEDDED.service`로 서비스를 먼저 멈춘다. 실행 중인 파일을 `cp`로 덮어쓰면 `Text file busy` 오류가 난다.
2. `sudo bash install.sh`를 다시 실행한다. 실행 파일, `version.json`, `core.so`, `_modules.json`을 덮어쓰며 `config` 안의 파일은 건드리지 않는다.
3. `sudo systemctl start EMBEDDED.service`로 다시 시작하고 `journalctl`로 로그를 확인한다.

## 트러블슈팅

| 증상                                            | 원인                                                              | 해결                                                                                            |
| ----------------------------------------------- | ----------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `GLIBC_2.xx not found`                          | 대상보다 새로운 glibc의 환경에서 빌드했다                         | 대상과 같거나 더 오래된 배포판 이미지(`FROM`)로 다시 빌드한다                                   |
| `Exec format error`                             | 아키텍처가 맞지 않는다 (ARM과 x86_64)                             | `uname -m`으로 확인하고 `--platform`을 맞춰 다시 빌드한다                                       |
| `error while loading shared libraries` (ffmpeg) | apt로 설치한 동적 링크 ffmpeg를 번들했다                          | 대상 아키텍처의 정적 빌드 ffmpeg로 교체한다                                                     |
| `libGL.so.1: cannot open shared object file`    | 서버 최소 설치 PC에 GL 라이브러리가 없다 (OpenCV 계열)            | 대상 PC에서 `sudo apt install libgl1 libglib2.0-0`를 한 번 실행한다                             |
| `ModuleNotFoundError`                           | PyInstaller의 정적 분석이 놓친 모듈이다                           | `requirements.txt`에 패키지를 추가하고 `.spec`의 `hiddenimports`에 모듈을 넣은 뒤 다시 빌드한다 |
| 번들한 ffmpeg가 실행되지 않는다                 | Windows를 거치며 실행 권한이 빠졌다                               | 빌드 스크립트에서 `chmod +x ./ffmpeg/ffmpeg`를 실행한다                                         |
| `bad interpreter` 또는 `'bash\r'` 오류          | Windows에서 편집한 스크립트의 줄바꿈이 CRLF다                     | `sed 's/\r//'`로 LF로 변환한다 (빌드 스크립트에 포함)                                           |
| `dist/` 파일을 지우거나 수정할 수 없다          | `docker run`이 root로 파일을 만들었다                             | `sudo chown -R "$(id -u):$(id -g)" dist/`                                                       |
| 네이티브 모듈(`core.so`) 로드 실패              | OS나 아키텍처가 다른 환경용 모듈이다                              | 대상 환경용으로 만든 모듈로 교체한다                                                            |
| 설치 중 `Text file busy`                        | 서비스가 실행 중인 파일을 덮어쓰려 했다                           | `systemctl stop` 후 설치한다                                                                    |
| 서비스가 30초마다 다시 시작된다                 | 프로그램이 시작 직후 종료된다 (`Restart=always`, `RestartSec=30`) | `journalctl -u EMBEDDED.service`로 종료 원인을 확인한다                                         |

## 개선 제안 (미검증)

동작을 확인한 스크립트를 다시 읽으며 찾은 개선점이다. 아래 항목은 모두 이번 환경에서 실행해 보지 않았다.

| 위치                         | 문제                                                                                                                | 제안                                                                                                                                                                 |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `install.sh` 서비스 유닛     | `Description==$APP_NAME Service`에 `=`가 두 개라 설명이 `=EMBEDDED Service`로 표시된다                              | `Description=$APP_NAME Service`                                                                                                                                      |
| `install.sh` config 폴더     | `chmod 777`로 모든 사용자가 쓸 수 있다                                                                              | 쓰기가 필요한 사용자나 그룹에만 `chown`과 `755`나 `775`를 준다                                                                                                       |
| `install.sh` 소유자          | `APP_USER="$SUDO_USER"`인데 서비스는 `User=root`다. root로 직접 실행하면 `SUDO_USER`가 비어 `chown`이 실패한다      | 서비스 실행 사용자를 정해 `User=`와 `chown`을 맞추고, 변수가 비면 기본값을 둔다                                                                                      |
| `install.sh` SSH 단계        | 앱 설치 스크립트가 openssh-server까지 설치한다. 포트 확인 `grep -q ":22"`는 `:2222`도 일치시킨다                    | SSH 설정을 별도 스크립트로 분리하고, 포트 확인은 `":22 "`처럼 뒤를 포함해 비교한다                                                                                   |
| Dockerfile ffmpeg            | `ffmpeg-release-amd64-static.tar.xz`는 새 릴리스가 나오면 내용이 바뀌어 빌드마다 결과가 달라질 수 있고, 검증도 없다 | 버전을 고정한 파일을 받고, 사이트가 제공하는 `.md5` 체크섬으로 검증한다                                                                                              |
| Dockerfile pip               | `--mount=type=cache`와 `--no-cache-dir`를 함께 쓰면 캐시 마운트가 효과가 없다                                       | 캐시 마운트를 쓸 거면 `--no-cache-dir`를 뺀다                                                                                                                        |
| Dockerfile `get-pip.py`      | 외부 스크립트를 내려받아 바로 실행한다. 뒤의 `python3.10 -m venv`가 pip를 만들므로 불필요할 가능성이 있다           | 제거하고 빌드해 확인한다                                                                                                                                             |
| 빌드 스크립트 `docker build` | Dockerfile이 `COPY`를 쓰지 않는데 프로젝트 전체를 빌드 컨텍스트로 전송한다                                          | `.dockerignore`로 줄이거나 컨텍스트를 `docker/ubuntu2404`로 좁힌다                                                                                                   |
| 빌드 스크립트 `docker run`   | 빌드마다 `pip install -r requirements.txt`를 하고, 결과물이 root 소유라 `sudo chown`이 필요하다                     | 의존성을 이미지 레이어에 미리 설치하고 `docker run --user "$(id -u):$(id -g)"`로 실행한다. PyInstaller 캐시는 `PYINSTALLER_CONFIG_DIR`로 쓰기 가능한 경로에 지정한다 |
| 저장소                       | 줄바꿈 변환을 스크립트의 `sed`에만 의존한다                                                                         | `.gitattributes`에 `*.sh text eol=lf`를 둔다                                                                                                                         |

## 유사 작업 체크리스트

다른 프로그램이나 다른 Ubuntu 버전으로 같은 작업을 할 때 순서대로 확인한다.

- [ ] 대상 PC의 배포판 버전, 아키텍처, glibc를 확인했다 (`lsb_release -a`, `uname -m`, `ldd --version`)
- [ ] 빌드 이미지 베이스를 대상과 같거나 더 오래된 배포판으로 정했다
- [ ] 개발 환경과 같은 Python 버전을 고정했다 (기본 버전이 다르면 PPA 등으로 설치)
- [ ] GUI 프레임워크가 요구하는 시스템 패키지를 확인했다 (예: Tkinter는 `python3.X-tk`)
- [ ] 번들하는 외부 실행 파일(ffmpeg 등)을 대상 아키텍처의 정적 빌드로 교체했다
- [ ] 플랫폼별 네이티브 모듈(`.so`)을 대상용으로 준비했다
- [ ] `.spec`의 `binaries`, `datas`, `hiddenimports`를 점검했다
- [ ] `requirements.txt`에 필요한 패키지를 빠짐없이 적었다
- [ ] 셸 스크립트의 줄바꿈이 LF인지 확인했다
- [ ] 빌드 결과(`dist/`)의 소유권과 실행 권한을 확인했다
- [ ] 서비스 실행 조건(작업 디렉터리, 실행 사용자, GUI가 필요하면 `DISPLAY`)을 정했다
- [ ] 업데이트 전에 서비스를 중지하고, `config`는 덮어쓰지 않는지 확인했다
- [ ] 대상 PC에서 시작, 재시작, 재부팅 후 자동 시작을 확인했다
- [ ] 문서를 공개한다면 사내 고유 이름, 경로, IP를 일반 이름으로 바꿨다

## 참고 자료

- [PyInstaller FAQ](https://github.com/pyinstaller/pyinstaller/wiki/FAQ): 크로스 컴파일 불가, glibc 호환 방향, 가장 오래된 시스템에서 빌드 (2026-12-19 열람, 2026-10-12 저장본)
- [FFmpeg Static Builds](https://johnvansickle.com/ffmpeg/): amd64 정적 빌드와 `.md5` 체크섬 제공 (2026-12-19 열람, 2026-12-18 저장본)

Docker, systemd, Ubuntu 패키지에 관한 설명은 위 두 페이지로 확인한 것이 아니라 실제 적용 결과와 일반적인 동작에 근거한다.
