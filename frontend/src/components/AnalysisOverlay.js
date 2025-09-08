import React, { useEffect, useRef } from 'react';
import { analyzeImageData } from '../services/analysis/analysisPipeline';

// 관리자용 분석 오버레이 캔버스
// - 간단한 밝기 기반 셀 감지로 객체 후보를 표시
// - 격자 및 바운딩 박스 시각화
// - onAnalysis 콜백으로 상위에 결과 전달

const AnalysisOverlay = ({ stream, width = 1280, height = 720, onAnalysis, externalAnalyzer }) => {
  const videoRef = useRef(null);
  const hiddenCanvasRef = useRef(null);
  const overlayCanvasRef = useRef(null);
  const rafRef = useRef(null);
  const lastEmitRef = useRef(0);

  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;
    if (!stream) return;
    try {
      if (video.srcObject !== stream) {
        try {
          video.pause();
        } catch (e) {}
        video.srcObject = stream;
      }
      const tryPlay = () => {
        const p = video.play();
        if (p && typeof p.then === 'function') {
          p.catch(() => {});
        }
      };
      if (video.readyState >= 2) {
        tryPlay();
      } else {
        video.onloadedmetadata = () => {
          tryPlay();
        };
      }
    } catch (e) {}
  }, [stream]);

  useEffect(() => {
    if (!stream) {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
      const ctx = overlayCanvasRef.current?.getContext('2d');
      if (ctx) {
        ctx.clearRect(0, 0, width, height);
      }
      return;
    }

    const hiddenCanvas = hiddenCanvasRef.current;
    const overlayCanvas = overlayCanvasRef.current;
    if (!hiddenCanvas || !overlayCanvas) return;

    // 분석 해상도 (작게 줄여 연산 부하 감소)
    const analysisW = 320;
    const analysisH = Math.floor((height / width) * analysisW);
    hiddenCanvas.width = analysisW;
    hiddenCanvas.height = analysisH;
    overlayCanvas.width = width;
    overlayCanvas.height = height;

    const hiddenCtx = hiddenCanvas.getContext('2d', { willReadFrequently: true });
    const overlayCtx = overlayCanvas.getContext('2d');

    const gridCols = 20; // 오버레이 격자 수
    const gridRows = 12;
    const cellW = width / gridCols;
    const cellH = height / gridRows;

    const loop = () => {
      rafRef.current = requestAnimationFrame(loop);
      if (!videoRef.current) return;

      // 비디오 프레임을 축소 캔버스로 그리기
      hiddenCtx.drawImage(videoRef.current, 0, 0, analysisW, analysisH);
      const frame = hiddenCtx.getImageData(0, 0, analysisW, analysisH);
      const data = frame.data;

      // 셀 기반 간단한 밝기 임계값 분석
      const blockSize = 8; // 8x8 블록 평균
      const cols = Math.floor(analysisW / blockSize);
      const rows = Math.floor(analysisH / blockSize);
      const hotCells = [];

      for (let by = 0; by < rows; by++) {
        for (let bx = 0; bx < cols; bx++) {
          let sum = 0;
          let count = 0;
          for (let y = 0; y < blockSize; y++) {
            for (let x = 0; x < blockSize; x++) {
              const px = (by * blockSize + y) * analysisW + (bx * blockSize + x);
              const r = data[px * 4 + 0];
              const g = data[px * 4 + 1];
              const b = data[px * 4 + 2];
              // luma
              const l = 0.299 * r + 0.587 * g + 0.114 * b;
              sum += l;
              count++;
            }
          }
          const avg = sum / count;
          if (avg > 170) { // 밝은 영역을 후보로
            hotCells.push({ bx, by });
          }
        }
      }

      // 오버레이 그리기
      overlayCtx.clearRect(0, 0, width, height);

      // 격자
      overlayCtx.strokeStyle = 'rgba(0, 150, 255, 0.35)';
      overlayCtx.lineWidth = 1;
      for (let c = 0; c <= gridCols; c++) {
        overlayCtx.beginPath();
        overlayCtx.moveTo(c * cellW, 0);
        overlayCtx.lineTo(c * cellW, height);
        overlayCtx.stroke();
      }
      for (let r = 0; r <= gridRows; r++) {
        overlayCtx.beginPath();
        overlayCtx.moveTo(0, r * cellH);
        overlayCtx.lineTo(width, r * cellH);
        overlayCtx.stroke();
      }

      // 셀 → 화면 좌표 매핑 후 박스 그리기 (샘플링 기반)
      overlayCtx.strokeStyle = 'rgba(255, 0, 0, 0.8)';
      overlayCtx.fillStyle = 'rgba(255, 0, 0, 0.15)';
      const objects = [];
      const grid = Array.from({ length: gridRows }, () => Array(gridCols).fill(0));
      hotCells.forEach(({ bx, by }) => {
        const x = (bx / cols) * width;
        const y = (by / rows) * height;
        const w = width / cols;
        const h = height / rows;
        overlayCtx.fillRect(x, y, w, h);
        overlayCtx.strokeRect(x, y, w, h);

        // 격자 좌표 계산
        const gc = Math.min(gridCols - 1, Math.max(0, Math.floor((x + w / 2) / cellW)));
        const gr = Math.min(gridRows - 1, Math.max(0, Math.floor((y + h / 2) / cellH)));
        grid[gr][gc] = 1;

        objects.push({
          type: 'bright_region',
          x: Math.round(x),
          y: Math.round(y),
          width: Math.round(w),
          height: Math.round(h),
          confidence: 0.6
        });
      });

      // 요약 텍스트
      overlayCtx.fillStyle = 'rgba(0,0,0,0.4)';
      overlayCtx.fillRect(8, 8, 220, 60);
      overlayCtx.fillStyle = '#fff';
      overlayCtx.font = '14px monospace';
      overlayCtx.fillText(`cells: ${hotCells.length}`, 16, 30);
      overlayCtx.fillText(`objects: ${objects.length}`, 16, 52);

      // 상위로 분석 결과 전달 (300ms 간격)
      const now = performance.now();
      if (onAnalysis && now - lastEmitRef.current > 300) {
        lastEmitRef.current = now;
        // 캔버스 프레임을 ImageData로 가져와 외부 분석 파이프라인에 위임 (있다면)
        let result = null;
        try {
          const frameImage = hiddenCtx.getImageData(0, 0, analysisW, analysisH);
          if (externalAnalyzer) {
            result = null; // externalAnalyzer 호출은 아래 analyzeImageData에서 처리
          }
          // 분석 파이프라인 표준화 결과 생성
          analyzeImageData(frameImage, { externalAnalyzer }).then((pipeRes) => {
            const normalized = pipeRes || {};
            // 폴백으로 내부 밝기 셀 결과 병합
            const merged = {
              objects: Array.isArray(normalized.objects) && normalized.objects.length ? normalized.objects : (objects || []).map((o, idx) => ({
                id: `bright-${idx}`,
                class: 'bright_region',
                score: o.confidence ?? 0.6,
                bbox: { x: o.x, y: o.y, width: o.width, height: o.height }
              })),
              persons: Array.isArray(normalized.persons) ? normalized.persons : [],
              grid: Array.isArray(normalized.grid) && normalized.grid.length ? normalized.grid : grid,
              meta: { width: analysisW, height: analysisH, ...(normalized.meta || {}) },
              timestamp: Date.now()
            };
            onAnalysis(merged);
          }).catch(() => {
            onAnalysis({ objects, persons: [], grid, meta: { width: analysisW, height: analysisH }, timestamp: Date.now() });
          });
        } catch (e) {
          onAnalysis({ objects, persons: [], grid, meta: { width: analysisW, height: analysisH }, timestamp: Date.now() });
        }
      }
    };

    rafRef.current = requestAnimationFrame(loop);
    return () => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
    };
  }, [stream, width, height, onAnalysis]);

  return (
    <div className="relative w-full">
      <video
        ref={videoRef}
        className="w-full aspect-video"
        autoPlay
        playsInline
        muted
      />
      <canvas ref={overlayCanvasRef} className="absolute inset-0 w-full h-full" />
      <canvas ref={hiddenCanvasRef} className="hidden" />
    </div>
  );
};

export default AnalysisOverlay;



