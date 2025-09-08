// 이 파일은 dashboard.html의 영어 학습 섹션과 관련된 JavaScript를 포함합니다.
// Google Gemini API를 사용한 영어 학습 채팅 기능

function initializeLearningFeatures(apiKey) {
    console.log("영어 학습 기능 초기화 중. API 키 사용 가능:", !!apiKey);
    if (apiKey) {
        console.log("Google Gemini API 키가 로드되었습니다:", apiKey.substring(0, 5) + "...");
    }
}

// Google Gemini API 호출 함수
async function fetchGeminiResponse(prompt, apiKey) {
    const API_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent";
    
    try {
        const response = await fetch(`${API_ENDPOINT}?key=${apiKey}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                contents: [
                    {
                        parts: [
                            {
                                text: prompt
                            }
                        ]
                    }
                ]
            })
        });

        if (!response.ok) {
            throw new Error(`API Error: ${response.status} ${response.statusText}`);
        }

        const data = await response.json();
        
        if (data.candidates && data.candidates[0] && data.candidates[0].content) {
            return data.candidates[0].content.parts[0].text.trim();
        } else {
            throw new Error('Invalid response format from Gemini API');
        }
    } catch (error) {
        console.error('Gemini API 호출 오류:', error);
        throw error;
    }
}

// 영어 학습 프롬프트 생성 함수
function createEnglishLearningPrompt(userMessage, responseLength) {
    let lengthConstraint = "";
    
    if (responseLength === "30") {
        lengthConstraint = "Keep your response very brief, around 30 characters maximum.";
    } else if (responseLength === "100") {
        lengthConstraint = "Keep your response concise, around 100 characters maximum.";
    } else if (responseLength === "200") {
        lengthConstraint = "Keep your response moderate length, around 200 characters maximum.";
    } else {
        // "free" - no length constraint
        lengthConstraint = "You can provide a detailed response as needed.";
    }
    
    return `You are an English tutor helping a Korean student learn English. 
    
Please respond in English only, and keep your responses helpful, encouraging, and educational. 
If the student writes in Korean, translate it to English first, then provide a helpful response.

${lengthConstraint}

Student's message: "${userMessage}"

Please provide a natural, conversational response in English that helps with English learning.`;
}

document.addEventListener('DOMContentLoaded', () => {
    // 대시보드 페이지에서만 실행되도록 auth.js에서 로그인 확인 후 learning.js의 함수를 호출할 수 있습니다.
    // 여기서는 learning 섹션의 DOM 요소가 실제로 존재하는지 확인하여 실행합니다.
    const learningSection = document.getElementById('learning');
    if (!learningSection) {
        return; // 학습 섹션이 없으면 아무것도 하지 않음
    }

    const chatInput = document.getElementById('chatInput');
    const chatSendButton = document.getElementById('chatSendButton');
    const chatDisplay = document.getElementById('chatMessages');

    // API 키 가져오기
    const apiKey = localStorage.getItem('googleAiApiKey_dev');
    initializeLearningFeatures(apiKey);

    if (chatSendButton && chatInput && chatDisplay) {
        chatSendButton.addEventListener('click', () => {
            sendMessage();
        });

        chatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });

        async function sendMessage() {
            const messageText = chatInput.value.trim();
            if (messageText === '') return;

            // 선택된 답변 길이 가져오기
            const responseLengthSelect = document.getElementById('responseLength');
            const selectedLength = responseLengthSelect ? responseLengthSelect.value : 'free';

            appendMessage(messageText, 'user');
            chatInput.value = '';

            // 로딩 메시지 표시
            const loadingMessageId = appendLoadingMessage();

            try {
                if (apiKey) {
                    // Gemini API 호출
                    const prompt = createEnglishLearningPrompt(messageText, selectedLength);
                    const aiResponse = await fetchGeminiResponse(prompt, apiKey);
                    
                    // 로딩 메시지 제거
                    removeLoadingMessage(loadingMessageId);
                    
                    // AI 응답 표시
                    appendMessage(aiResponse, 'bot');
                } else {
                    // API 키가 없을 때의 대체 응답
                    removeLoadingMessage(loadingMessageId);
                    setTimeout(() => {
                        const dummyResponse = "I am a helpful English tutor. You said: " + messageText + 
                                            "\n\n(Note: Please set up your Google Gemini API key in the developer settings for full functionality.)";
                        appendMessage(dummyResponse, 'bot');
                    }, 1000);
                }
            } catch (error) {
                console.error("AI 응답 오류:", error);
                removeLoadingMessage(loadingMessageId);
                
                let errorMessage = "Sorry, I couldn't process your request. ";
                if (error.message.includes('API Error: 400')) {
                    errorMessage += "Please check your API key in the developer settings.";
                } else if (error.message.includes('API Error: 403')) {
                    errorMessage += "API key is invalid or quota exceeded.";
                } else {
                    errorMessage += "Please try again later.";
                }
                
                appendMessage(errorMessage, 'bot');
            }
        }

        function appendMessage(text, sender) {
            // 첫 번째 실제 메시지가 전송될 때 플레이스홀더 제거
            const placeholder = chatDisplay.querySelector('.text-center.text-gray-500');
            if (placeholder) {
                placeholder.remove();
            }

            const messageDiv = document.createElement('div');
            const messageSpan = document.createElement('span');
            messageSpan.textContent = text;
            messageSpan.classList.add('rounded-lg', 'px-3', 'py-1', 'inline-block', 'whitespace-pre-wrap', 'chat-message');

            if (sender === 'user') {
                messageDiv.classList.add('text-right', 'mb-2');
                messageSpan.classList.add('bg-blue-500', 'text-white', 'user');
            } else { // 'bot'
                messageDiv.classList.add('text-left', 'mb-2');
                messageSpan.classList.add('bg-gray-200', 'text-gray-800', 'bot');
            }
            messageDiv.appendChild(messageSpan);
            chatDisplay.appendChild(messageDiv);
            chatDisplay.scrollTop = chatDisplay.scrollHeight; // 새 메시지로 스크롤
        }

        function appendLoadingMessage() {
            const loadingDiv = document.createElement('div');
            const loadingSpan = document.createElement('span');
            loadingSpan.textContent = "Thinking...";
            loadingSpan.classList.add('rounded-lg', 'px-3', 'py-1', 'inline-block', 'bg-gray-200', 'text-gray-800', 'loading-message');
            
            loadingDiv.classList.add('text-left', 'mb-2');
            loadingDiv.appendChild(loadingSpan);
            loadingDiv.id = 'loading-message-' + Date.now();
            
            chatDisplay.appendChild(loadingDiv);
            chatDisplay.scrollTop = chatDisplay.scrollHeight;
            
            return loadingDiv.id;
        }

        function removeLoadingMessage(loadingId) {
            const loadingElement = document.getElementById(loadingId);
            if (loadingElement) {
                loadingElement.remove();
            }
        }

        // 초기 환영 메시지
        setTimeout(() => {
            let welcomeMessage = "Hello! I'm your English tutor. I'm here to help you learn English. Feel free to ask me anything in English or Korean!\n\n💡 You can select the response length using the dropdown above.";
            
            if (!apiKey) {
                welcomeMessage += "\n\n💡 Tip: Set up your Google Gemini API key in the developer settings for the best learning experience!";
            }
            
            appendMessage(welcomeMessage, 'bot');
        }, 500);
    }

    // 학습 진행 상황 차트 (Chart.js 사용 예시)
    const progressChartCanvas = document.getElementById('learningProgressChart');
    if (progressChartCanvas && typeof Chart !== 'undefined') {
        const ctx = progressChartCanvas.getContext('2d');
        new Chart(ctx, {
            type: 'line', // 또는 'bar', 'radar' 등
            data: {
                labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5'], // 예시 레이블
                datasets: [{
                    label: '단어 학습량',
                    data: [10, 25, 40, 30, 55], // 예시 데이터
                    borderColor: 'rgb(75, 192, 192)',
                    tension: 0.1
                },
                {
                    label: '대화 연습 시간 (분)',
                    data: [30, 45, 60, 50, 75], // 예시 데이터
                    borderColor: 'rgb(255, 99, 132)',
                    tension: 0.1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false, // chart-container 스타일에 맞게 조절
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    } else if (progressChartCanvas) {
        console.warn('Chart.js 라이브러리가 로드되지 않았거나 learningProgressChart 요소를 찾을 수 없습니다.');
        // 차트 대신 대체 텍스트 표시
        const chartContainer = progressChartCanvas.parentElement;
        if (chartContainer) {
            chartContainer.innerHTML = '<p class="text-center text-gray-500">학습 진행 상황 차트를 표시할 수 없습니다. (Chart.js 라이브러리 필요)</p>';
        }
    }
});
