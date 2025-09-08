// src/services/ai/geminiClient.js
// Google Gemini API 클라이언트
// - openai-api-node의 에러 처리 및 재시도 로직 적용

// 클라이언트 측 레이트 리밋 관리
const RATE_LIMIT_DELAY = 3000; // 3초 대기
const MAX_RETRIES = 5; // 최대 재시도 횟수 증가
const BACKOFF_MULTIPLIER = 2; // 지수 백오프 배수

// 레이트 리밋 상태 관리
let lastRequestTime = 0;
let consecutiveFailures = 0;

export async function requestGeminiResponse({
  apiKey,
  model = 'gemini-2.0-flash',
  input,
  maxRetries = MAX_RETRIES
}) {
  if (!apiKey) throw new Error('Missing Gemini API key');
  
  // 레이트 리밋 체크
  const now = Date.now();
  const timeSinceLastRequest = now - lastRequestTime;
  
  if (timeSinceLastRequest < RATE_LIMIT_DELAY) {
    const waitTime = RATE_LIMIT_DELAY - timeSinceLastRequest;
    console.log(`Rate limit: waiting ${waitTime}ms before next request`);
    await new Promise(resolve => setTimeout(resolve, waitTime));
  }
  
  let attempt = 0;
  let lastErr = null;

  while (attempt <= maxRetries) {
    try {
      // 요청 전 시간 기록
      lastRequestTime = Date.now();
      
      console.log(`Gemini API request attempt ${attempt + 1}/${maxRetries + 1}`);

      const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${apiKey}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          contents: [
            {
              parts: [
                {
                  text: input
                }
              ]
            }
          ],
          generationConfig: {
            maxOutputTokens: 1000,
            temperature: 0.7
          }
        })
      });

      if (!response.ok) {
        const text = await response.text().catch(() => '');
        const error = new Error(`Gemini error: ${response.status} ${text}`);
        error.status = response.status;
        
        // 응답 헤더에서 레이트 리밋 정보 추출
        const retryAfter = response.headers.get('Retry-After');
        if (retryAfter) {
          error.retryAfter = parseInt(retryAfter);
        }
        
        throw error;
      }

      const data = await response.json();
      
      // 성공 시 연속 실패 카운터 리셋
      consecutiveFailures = 0;

      const outputText = data?.candidates?.[0]?.content?.parts?.[0]?.text || '';

      // Gemini API는 토큰 사용량을 제공하지 않으므로 추정값 반환
      const estimatedInputTokens = Math.ceil(input.split(' ').length * 1.3);
      const estimatedOutputTokens = Math.ceil(outputText.split(' ').length * 1.3);

      return {
        text: outputText,
        usage: {
          input_tokens: estimatedInputTokens,
          output_tokens: estimatedOutputTokens,
          total_tokens: estimatedInputTokens + estimatedOutputTokens
        }
      };
      
    } catch (err) {
      lastErr = err;
      const status = err?.status || 0;
      
      console.log(`Request failed (attempt ${attempt + 1}): ${status} - ${err.message}`);
      
      // 401, 403 등 인증/권한 오류는 즉시 중단
      if (status === 401 || status === 403) {
        console.log('Authentication/authorization error, stopping retries');
        break;
      }
      
      // 429 레이트 리밋 오류 처리
      if (status === 429) {
        consecutiveFailures++;
        
        // Retry-After 헤더가 있으면 해당 시간만큼 대기
        if (err.retryAfter) {
          const waitTime = err.retryAfter * 1000;
          console.log(`Rate limited: waiting ${waitTime}ms as suggested by server`);
          await new Promise(resolve => setTimeout(resolve, waitTime));
        } else {
          // 지수 백오프 + 연속 실패에 따른 추가 대기
          const baseDelay = Math.min(1000 * Math.pow(BACKOFF_MULTIPLIER, attempt), 10000);
          const consecutivePenalty = consecutiveFailures * 1000;
          const totalDelay = baseDelay + consecutivePenalty;
          
          console.log(`Rate limited: waiting ${totalDelay}ms (base: ${baseDelay}ms, penalty: ${consecutivePenalty}ms)`);
          await new Promise(resolve => setTimeout(resolve, totalDelay));
        }
        
        attempt++;
        continue;
      }
      
      // 5xx 서버 오류에 대한 재시도
      if (status >= 500) {
        const backoff = Math.min(1000 * Math.pow(BACKOFF_MULTIPLIER, attempt), 8000);
        console.log(`Server error: waiting ${backoff}ms before retry`);
        await new Promise(resolve => setTimeout(resolve, backoff));
        attempt++;
        continue;
      }
      
      // 기타 오류는 재시도하지 않음
      break;
    }
  }
  
  // 모든 재시도 실패 시
  if (lastErr?.status === 429) {
    throw new Error('Rate limit exceeded after multiple retries. Please wait a few minutes before trying again.');
  }
  
  throw lastErr || new Error('Gemini request failed after multiple attempts');
}

