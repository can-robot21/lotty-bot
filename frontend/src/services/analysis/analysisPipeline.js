// 분석 파이프라인 (플러그형)
// - 향후 TensorFlow.js / MediaPipe 모델 로더와 연동 (개발 예정)
// - 현재는 데모/폴백 모드에서 전달된 imageData를 외부 분석기로 위임하거나 빈 결과 반환

/**
 * @typedef {Object} NormalizedObject
 * @property {string} id
 * @property {string} class
 * @property {number} score
 * @property {{x:number,y:number,width:number,height:number}} bbox
 * @property {{x:number,y:number,name?:string}[]=} landmarks
 */

/**
 * @typedef {Object} AnalysisResult
 * @property {NormalizedObject[]} objects
 * @property {NormalizedObject[]} persons
 * @property {number[][]} grid
 * @property {{width:number,height:number}} meta
 */

/**
 * 분석 실행 (플러그형)
 * @param {ImageData} imageData
 * @param {{ mode?: 'demo'|'coco-ssd'|'mediapipe', externalAnalyzer?: Function }} options
 * @returns {Promise<AnalysisResult>}
 */
export async function analyzeImageData(imageData, options = {}) {
  const { mode = 'demo', externalAnalyzer } = options;

  if (typeof externalAnalyzer === 'function') {
    const res = await externalAnalyzer(imageData, options);
    return ensureResultShape(res, imageData);
  }

  // TODO: TF.js COCO-SSD / MediaPipe 통합
  // 현재는 빈 결과 폴백
  return ensureResultShape(
    { objects: [], persons: [], grid: [], meta: {} },
    imageData
  );
}

function ensureResultShape(res, imageData) {
  const safe = res || {};
  const width = imageData?.width || 0;
  const height = imageData?.height || 0;
  return {
    objects: Array.isArray(safe.objects) ? safe.objects : [],
    persons: Array.isArray(safe.persons) ? safe.persons : [],
    grid: Array.isArray(safe.grid) ? safe.grid : [],
    meta: { width, height, ...(safe.meta || {}) }
  };
}


