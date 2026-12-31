# APP_ui-automation

MarketFreshAndroid를 Appium + UiAutomator2 + pytest로 테스트하는 POM 프로젝트입니다. 형제 디렉토리 `Web_ui-automation`의 `BasePage`, `locators`, 화면별 `Page / Action / Data`, fixture 구성을 참고했습니다.

대상은 **Android 디버그 앱**입니다. `MarketFreshAndroid`는 네이티브 탐색 버튼 안에 기존 웹 화면을 표시하는 하이브리드 앱이므로 네이티브와 WebView를 모두 다룹니다.

## 구조

```text
APP_ui-automation/
├── config/
│   ├── appium.json            # Appium 주소, 기기, 패키지, 대기 시간
│   └── ui.json                # UI 기대 문구
├── locators/                  # 네이티브 ID 및 WebView CSS 선택자
│   ├── app_locators.py
│   ├── home_locators.py
│   └── login_locators.py
├── pages/
│   ├── base_page.py           # 공통 대기·클릭·입력·컨텍스트 전환·스와이프
│   ├── app/app_page.py        # 네이티브 프레임과 서버 설정 UI
│   ├── commons/common_action.py
│   ├── home/                 # home_page / home_action / home_data
│   └── login/                # login_page / login_action / login_data
├── utilities/                # 설정·드라이버·API·로그·실패 증거 저장
├── tests/
│   ├── app/                  # 실제 기기에서 실행하는 7개 예제
│   └── unit/                 # 외부 서비스 없이 프레임워크 검증
├── conftest.py               # driver, app_settings, api_session 및 실패 hook
├── pytest.ini
├── pyproject.toml            # 의존성 선언
├── uv.lock                   # 재현 가능한 버전 잠금
├── requirements.txt          # uv.lock에서 생성한 pip용 의존성
├── .env.example
└── main.py
```

`tests → Action → Page → BasePage → Appium` 순서로 동작합니다. `Action`은 `Data`가 조회·검증한 API/설정 값을 페이지 동작에 전달합니다. 테스트에서는 드라이버의 `find_element`, `click`, `send_keys`를 직접 호출하지 않습니다.

## 설치

다음 명령은 `APP_ui-automation`에서 실행합니다.

```sh
uv sync --locked
```

Appium Python Client 6.7.0과 Selenium 4.51 이상·5 미만을 사용하며 Python 3.10 이상이 필요합니다. 로컬 실행 버전은 `.python-version`에서 Python 3.11로 지정합니다. 기존 Python 3.9 가상환경에서 전환할 때도 다음 명령으로 환경과 의존성을 함께 동기화합니다.

```sh
uv sync --locked --python 3.11
```

pip를 사용할 경우 별도 가상환경에서 `python -m pip install -r requirements.txt`로 설치합니다. 의존성을 변경할 때는 `pyproject.toml` 수정 후 `uv lock`과 아래 명령으로 잠금 파일과 pip 목록을 함께 갱신합니다.

```sh
uv export --locked --format requirements-txt --no-hashes --no-emit-project --output-file requirements.txt
```

Appium 서버, Android SDK, JDK, 에뮬레이터 또는 USB 디버깅이 활성화된 기기가 필요합니다. Appium과 UiAutomator2가 없다면 설치하고 확인합니다.

```sh
npm install -g appium
appium driver install uiautomator2
appium driver doctor uiautomator2
adb devices
```

## 앱과 서버 준비

1. `MarketFreshAndroid`의 **debug APK**를 빌드해서 테스트 기기에 설치합니다. 기본 패키지는 `com.marketfresh.app.debug`, 액티비티는 `com.marketfresh.app.MainActivity`입니다. 이미 설치된 앱을 사용하거나 `.env`의 `APPIUM_APP`에 Appium 서버 기준 APK 경로를 지정할 수 있습니다. release 빌드는 WebView 디버깅이 꺼져 있어 WebView 테스트 대상으로 사용하지 않습니다.
2. 별도 터미널에서 기존 웹 프로젝트의 백엔드를 실행합니다. 아래 명령은 `APP_ui-automation`에서 시작하는 기준입니다.

   ```sh
   cd ../Web_ui-automation
   venv/bin/python -m uvicorn app:app --host 0.0.0.0 --port 8000
   ```

3. Appium 서버는 `conftest.py`의 `appium_server` fixture가 테스트 세션 시작 시 실행하고 종료 시 정리합니다. 같은 포트에 별도 서버를 실행하지 않습니다. 서버 시작 옵션에 `--allow-insecure uiautomator2:chromedriver_autodownload`가 포함되어 있습니다.

4. `APP_ui-automation`에서 환경 파일을 복사하고 실제 UDID와 주소를 수정합니다.

   ```sh
   cp .env.example .env
   # .env의 APPIUM_UDID 등을 현재 기기에 맞게 수정
   source .env
   ```

실행 설정은 `config/appium.json`에서 읽으며 환경변수가 JSON보다 우선합니다. `.env`는 자동 로딩하지 않습니다. IDE에서는 실행 구성의 환경변수에 같은 값을 넣어도 됩니다.

UI 대기는 `config/appium.json`의 `wait_timeout`으로 설정하며 기본값은 **3.5초**입니다. WebView 컨텍스트를 찾는 `context_timeout`은 기본 **30초**입니다. `WebDriverWait`의 시간 단위는 초이므로 3.5초를 `3500`으로 지정하지 않습니다.

| 설정 | 기본값 / 의미 |
| --- | --- |
| `APPIUM_SERVER_URL` | `http://127.0.0.1:4723`, Appium 서버 |
| `APPIUM_UDID` | 사용할 Android 기기. 예제는 `emulator-5554`; 실제 값 확인 필요 |
| `APP_API_BASE_URL` | `http://127.0.0.1:8000`, Python에서 API 조회에 사용 |
| `APP_DEVICE_BASE_URL` | `http://10.0.2.2:8000`, 에뮬레이터가 접근하는 백엔드 |
| `APPIUM_CHROMEDRIVER_EXECUTABLE` | 기본 미설정: 자동 선택·다운로드. 설정하면 해당 실행 파일을 우선 사용 |
| `APPIUM_NO_RESET` | 기본 `false`, 테스트마다 앱 데이터를 초기화 |
| `APP_TEST_USERNAME`, `APP_TEST_PASSWORD` | 기본 공개 데모 계정 `demo` / `demo1234!` |

WebView로 전환할 때 Appium이 기기의 WebView 버전을 확인하고 호환 ChromeDriver를 자동으로 선택합니다. 기본 캐시 경로는 `artifacts/chromedriver/`이며, 호환 버전이 없으면 다운로드합니다. 최초 다운로드에는 인터넷 연결이 필요하며 이후 실행은 캐시를 재사용합니다. `config/appium.json`에 `appium:chromedriverExecutableDir`을 절대 경로로 지정하면 캐시 위치를 바꿀 수 있습니다.

기존에 `APPIUM_CHROMEDRIVER_EXECUTABLE`을 설정했다면 `unset APPIUM_CHROMEDRIVER_EXECUTABLE`로 해제해야 자동 선택이 적용됩니다. JSON에 `appium:chromedriverExecutable`을 직접 지정한 경우에도 해당 항목을 제거합니다. 이전에 수동 다운로드한 `artifacts/selenium-cache/`는 기본 자동 다운로드 캐시와 별개입니다.

실기기에서는 `APP_DEVICE_BASE_URL`을 같은 네트워크의 개발 컴퓨터 IP로 변경합니다. 호스트와 기기 주소는 같은 백엔드를 가리켜야 API와 UI를 비교할 수 있습니다. 서버 설정은 앱의 **서버 연결 설정 → 주소 입력 → 연결** 동작으로 적용하고, 페이지 이동은 앱 버튼과 링크로 수행합니다.

## 실행

```sh
# 전체 앱 회귀 테스트
.venv/bin/python -m pytest tests/app -m regression -rA -v -s

# 네이티브 프레임만 검증: WebView ChromeDriver와 백엔드 불필요
.venv/bin/python -m pytest tests/app -m native -rA -v -s

# 핵심 사용자 여정
.venv/bin/python -m pytest tests/app -m smoke -rA -v -s

# 기기·Appium·백엔드 없이 구조 검증
.venv/bin/python -m pytest tests/unit -rA -v -s

# 세션 생성 없이 앱 테스트 수집만 확인
.venv/bin/python -m pytest tests/app --collect-only

# Allure 결과 생성
.venv/bin/python -m pytest tests/app --alluredir=allure-results

# IDE용 진입점
.venv/bin/python main.py tests/app -m smoke
```

앱에는 Playwright의 `--headed`, `--slowmo`를 사용하지 않습니다. 기본 `pytest`는 `tests/app`만 선택하며 단위 테스트는 경로를 지정해서 실행합니다. 웹과 앱에 `pages`, `utilities` 같은 같은 이름의 패키지가 있으므로 **각 프로젝트 디렉토리에서 별도 pytest 프로세스**로 실행합니다.

## 제공하는 예제와 확장 방법

- 네이티브 프레임 노출, 서버 설정 열기·취소
- 네이티브 홈 버튼에서 WebView 홈으로 진입
- 상품 API의 필수 ID·상품명을 검증하고 검색 결과와 비교
- 로그인 성공, 잘못된 비밀번호 오류, 로그아웃

새 화면은 `locators/<화면>_locators.py`와 `pages/<화면>/`의 Page·Action·Data를 추가합니다. 공통 UI 동작은 `BasePage`를 재사용하고, fixture에서 제공하는 `driver`, `app_settings`, 필요하면 `api_session`을 주입합니다. 모든 대기 시간은 **초** 단위이며 `time.sleep()`을 사용하지 않습니다. 네이티브 요소는 Accessibility ID를 우선하고, 없는 요소만 resource-id를 사용합니다. DOM의 `data-testid`는 WebView 컨텍스트에서 CSS 선택자로 접근합니다.

`api_session`은 앱 WebView 쿠키와 독립적이며 현재는 읽기 전용 상품 API 검증에 사용합니다. 백엔드 `/api/reset`은 자동 호출하지 않습니다. `noReset=true`여도 로그인 예제는 기존 인증 상태를 UI에서 로그아웃한 후 시작합니다.

## 실패 확인

`conftest.py`는 드라이버 생성 이후의 setup/call 실패에서 세션 종료 전에 `artifacts/`에 PNG와 현재 컨텍스트의 페이지 소스를 저장합니다. WebView 소스 파일에는 HTML, 네이티브 소스 파일에는 XML이 들어갑니다. Allure 옵션을 사용하면 같은 파일이 보고서에 첨부됩니다. 드라이버 생성 자체가 실패하면 화면을 얻을 수 없으므로 Appium 서버 로그를 확인합니다. 세션 종료 단계 오류는 pytest teardown 오류로 보고됩니다.

- 세션 생성 실패: Appium 주소, `adb devices`, APK 패키지, UiAutomator2 설치 상태 확인
- WebView 없음: debug APK, 실제 `WEBVIEW_<패키지명>` 컨텍스트, 앱 연결 상태 확인
- WebView 전환 실패: Appium 로그에서 ChromeDriver 자동 다운로드 결과, 인터넷 연결 및 `artifacts/chromedriver/` 쓰기 권한 확인. 수동 경로를 지정했다면 해당 드라이버와 WebView 버전의 호환 여부 확인
- 네이티브만 정상이고 홈이 안 뜸: 백엔드 실행 및 기기에서 접근하는 서버 주소 확인
- 요소·문구 불일치: 실패 소스/스크린샷과 `locators/`, `config/ui.json` 대조

## 참고한 공식 문서

- [Appium Python 테스트와 options API](https://appium.io/docs/en/latest/quickstart/test-py/)
- [Python Client 호환성 표](https://github.com/appium/python-client#compatibility-matrix)
- [UiAutomator2 설치](https://appium.io/docs/en/latest/quickstart/uiauto2-driver/)
- [UiAutomator2 네이티브·하이브리드 자동화](https://appium.github.io/appium-uiautomator2-driver/)
- [ChromeDriver 자동 선택·다운로드](https://appium.github.io/appium-uiautomator2-driver/latest/guides/hybrid/#automatic-discovery)
