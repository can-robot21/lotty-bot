// 경량 로컬 DB 서비스
// - 브라우저에서는 IndexedDB 사용 (idb-keyval 없이 직접 구현)
// - SQLite는 브라우저에 직접 내장 불가. Electron/Tauri 전환 후 적용 (개발 예정)

const DB_NAME = 'twinkle_local';
const DB_VERSION = 1;
const STORE_MAPS = 'maps';
const STORE_ANALYSIS = 'analysis';

function openDb() {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(DB_NAME, DB_VERSION);
    request.onupgradeneeded = (e) => {
      const db = request.result;
      if (!db.objectStoreNames.contains(STORE_MAPS)) {
        db.createObjectStore(STORE_MAPS, { keyPath: 'id', autoIncrement: true });
      }
      if (!db.objectStoreNames.contains(STORE_ANALYSIS)) {
        db.createObjectStore(STORE_ANALYSIS, { keyPath: 'id', autoIncrement: true });
      }
    };
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

async function put(storeName, value) {
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(storeName, 'readwrite');
    const store = tx.objectStore(storeName);
    const req = store.put(value);
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function getAll(storeName) {
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(storeName, 'readonly');
    const store = tx.objectStore(storeName);
    const req = store.getAll();
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function clear(storeName) {
  const db = await openDb();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(storeName, 'readwrite');
    const store = tx.objectStore(storeName);
    const req = store.clear();
    req.onsuccess = () => resolve();
    req.onerror = () => reject(req.error);
  });
}

export const LocalDb = {
  // 지도 저장: grid: number[][], meta: { name, width, height, grid_size }
  async saveMap(map) {
    return put(STORE_MAPS, { ...map, updated_at: Date.now() });
  },
  async listMaps() {
    return getAll(STORE_MAPS);
  },
  async clearMaps() {
    return clear(STORE_MAPS);
  },
  // 분석 결과 저장
  async saveAnalysis(result) {
    return put(STORE_ANALYSIS, { ...result, saved_at: Date.now() });
  },
  async listAnalysis() {
    return getAll(STORE_ANALYSIS);
  },
  async clearAnalysis() {
    return clear(STORE_ANALYSIS);
  }
};

// NOTE: SQLite (개발 예정)
// - Electron/Tauri 환경에서 node-sqlite3 또는 better-sqlite3 연동
// - README의 스키마를 그대로 사용하여 마이그레이션 예정


