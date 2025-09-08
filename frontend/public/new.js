document.addEventListener('DOMContentLoaded', () => {
    // --- 공통 변수 및 함수 ---
    const DUMMY_API_KEY_STORAGE_KEY = 'googleAiApiKey_dev';
    const USER_CREDENTIALS_STORAGE_KEY = 'userCredentials';
    const LOGGED_IN_USER_STORAGE_KEY = 'loggedInUser';

    function getStoredApiKey() {
        return localStorage.getItem(DUMMY_API_KEY_STORAGE_KEY);
    }

    function storeApiKey(apiKey) {
        localStorage.setItem(DUMMY_API_KEY_STORAGE_KEY, apiKey);
    }

    function getStoredUserCredentials() {
        const credentials = localStorage.getItem(USER_CREDENTIALS_STORAGE_KEY);
        return credentials ? JSON.parse(credentials) : {};
    }

    function storeUserCredentials(email, password) {
        // 실제 환경에서는 절대 이렇게 비밀번호를 저장하면 안 됩니다. 해싱된 형태로 서버에 저장해야 합니다.
        const users = getStoredUserCredentials();
        users[email] = password; // 단순화를 위해 비밀번호 직접 저장 (매우 위험)
        localStorage.setItem(USER_CREDENTIALS_STORAGE_KEY, JSON.stringify(users));
    }

    function setLoggedInUser(email) {
        localStorage.setItem(LOGGED_IN_USER_STORAGE_KEY, email);
    }

    function getLoggedInUser() {
        return localStorage.getItem(LOGGED_IN_USER_STORAGE_KEY);
    }

    function logoutUser() {
        localStorage.removeItem(LOGGED_IN_USER_STORAGE_KEY);
        // 필요하다면 API 키도 함께 삭제할 수 있습니다.
        // localStorage.removeItem(DUMMY_API_KEY_STORAGE_KEY);
        window.location.href = 'index.html'; // 로그인 페이지로 리디렉션
    }

    function redirectToDashboard() {
        window.location.href = 'dashboard.html';
    }

    // --- 페이지별 로직 ---

    // === index.html (로그인/API 설정 페이지) 로직 ===
    if (document.getElementById('loginForm') || document.getElementById('devSettingsForm')) {
        const loginForm = document.getElementById('loginForm');
        const signupForm = document.getElementById('signupForm');
        const devSettingsForm = document.getElementById('devSettingsForm');
        const authError = document.getElementById('authError');
        const devError = document.getElementById('devError');

        const loginTabButton = document.getElementById('loginTabButton');
        const devTabButton = document.getElementById('devTabButton');
        const loginContent = document.getElementById('loginContent');
        const devContent = document.getElementById('devContent');

        const showSignupLink = document.getElementById('showSignupLink');
        const showLoginLink = document.getElementById('showLoginLink');

        // 탭 전환 로직
        function switchTab(targetId) {
            document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
            document.querySelectorAll('.tab-button').forEach(button => button.classList.remove('active-tab', 'border-blue-600', 'text-blue-600'));
            document.querySelectorAll('.tab-button').forEach(button => button.classList.add('text-gray-500', 'border-transparent'));


            const activeContent = document.getElementById(targetId);
            const activeButton = document.querySelector(`.tab-button[data-target="${targetId}"]`);

            if (activeContent) activeContent.classList.add('active');
            if (activeButton) {
                activeButton.classList.add('active-tab', 'border-blue-600', 'text-blue-600');
                activeButton.classList.remove('text-gray-500', 'border-transparent');
            }
        }

        loginTabButton.addEventListener('click', () => switchTab('loginContent'));
        devTabButton.addEventListener('click', () => switchTab('devContent'));
        // 기본 탭 활성화
        switchTab('loginContent');


        // 회원가입/로그인 폼 전환
        if (showSignupLink) {
            showSignupLink.addEventListener('click', (e) => {
                e.preventDefault();
                loginForm.style.display = 'none';
                signupForm.style.display = 'block';
                authError.textContent = '';
            });
        }
        if (showLoginLink) {
            showLoginLink.addEventListener('click', (e) => {
                e.preventDefault();
                signupForm.style.display = 'none';
                loginForm.style.display = 'block';
                authError.textContent = '';
            });
        }


        // 사용자 로그인 폼 처리
        if (loginForm) {
            loginForm.addEventListener('submit', (e) => {
                e.preventDefault();
                authError.textContent = '';
                const email = loginForm.loginEmail.value;
                const password = loginForm.loginPassword.value;
                const users = getStoredUserCredentials();

                if (users[email] && users[email] === password) {
                    setLoggedInUser(email);
                    redirectToDashboard();
                } else {
                    authError.textContent = '이메일 또는 비밀번호가 올바르지 않습니다.';
                }
            });
        }

        // 회원가입 폼 처리
        if (signupForm) {
            signupForm.addEventListener('submit', (e) => {
                e.preventDefault();
                authError.textContent = '';
                const email = signupForm.signupEmail.value;
                const password = signupForm.signupPassword.value;
                const confirmPassword = signupForm.signupConfirmPassword.value;

                if (password !== confirmPassword) {
                    authError.textContent = '비밀번호가 일치하지 않습니다.';
                    return;
                }

                const users = getStoredUserCredentials();
                if (users[email]) {
                    authError.textContent = '이미 사용 중인 이메일입니다.';
                    return;
                }

                storeUserCredentials(email, password); // 실제로는 서버에 안전하게 저장
                setLoggedInUser(email);
                alert('회원가입이 완료되었습니다. 자동으로 로그인됩니다.');
                redirectToDashboard();
            });
        }

        // 개발자 API 키 설정 폼 처리
        if (devSettingsForm) {
             // 페이지 로드 시 저장된 API 키가 있으면 표시
            const storedApiKey = getStoredApiKey();
            if (storedApiKey) {
                devSettingsForm.googleAiApiKey.value = storedApiKey;
            }

            devSettingsForm.addEventListener('submit', (e) => {
                e.preventDefault();
                devError.textContent = '';
                const apiKey = devSettingsForm.googleAiApiKey.value;
                if (apiKey && apiKey.trim() !== '') {
                    storeApiKey(apiKey);
                    setLoggedInUser('developer@example.com'); // 개발자 모드 시 임시 이메일로 로그인 처리
                    redirectToDashboard();
                } else {
                    devError.textContent = 'Google AI API 키를 입력해주세요.';
                }
            });
        }
    }

    // === dashboard.html 로직 ===
    const currentUserEmailElement = document.getElementById('currentUserEmail');
    const logoutButton = document.getElementById('logoutButton');

    if (currentUserEmailElement || logoutButton) { // 대시보드 페이지인지 확인
        const loggedInUser = getLoggedInUser();
        if (!loggedInUser) {
            // 로그인되지 않았으면 로그인 페이지로 강제 이동
            window.location.href = 'index.html';
            return; // 이후 코드 실행 방지
        }

        if (currentUserEmailElement) {
            currentUserEmailElement.textContent = `환영합니다, ${loggedInUser}!`;
        }

        if (logoutButton) {
            logoutButton.addEventListener('click', () => {
                if (confirm('로그아웃 하시겠습니까?')) {
                    logoutUser();
                }
            });
        }

        // 대시보드 페이지에서만 API 키 확인 로직 (옵션)
        const apiKey = getStoredApiKey();
        if (loggedInUser === 'developer@example.com' && (!apiKey || apiKey.trim() === '')) {
             // 개발자로 로그인했지만 API 키가 없는 경우
            alert('개발자 설정에서 Google AI API 키를 먼저 입력해주세요.');
            window.location.href = 'index.html'; // API 설정 페이지로 이동
            // 또는 devContent 탭을 기본으로 표시하도록 index.html로 파라미터 전달 가능
        } else if (loggedInUser !== 'developer@example.com' && (!apiKey || apiKey.trim() === '')) {
            // 일반 사용자로 로그인했는데, (공용) API 키가 설정 안된 경우 (만약 공용키를 쓴다면)
            // 이 예제에서는 개발자만 API 키를 설정하므로, 일반 사용자는 이 검사를 건너뛸 수 있음
            // alert('API 키가 설정되지 않았습니다. 관리자에게 문의하세요.');
            // window.location.href = 'index.html';
        }

        // Google AI API 키를 사용하는 기능 초기화 (예: 영어 학습 기능)
        if (apiKey) {
            console.log("Google AI API Key가 로드되었습니다:", apiKey.substring(0, 5) + "..."); // 실제 키 일부만 로깅
            // initializeLearningFeatures(apiKey); // learning.js의 함수 호출 - new2.js에서 처리됨
        }
    }
});
