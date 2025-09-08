import React, { useEffect, useRef } from 'react';

// 2D 격자 지도 캔버스 렌더러
// grid: number[][] (0=free, 1=obstacle)
// robot: { col, row }
// cellSize: px per cell (auto-fit by container width if not provided)

const GridMapCanvas = ({ 
  grid = [[]], 
  objects = [], 
  path = [], 
  robot = null, 
  cellPadding = 1, 
  stroke = true 
}) => {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!grid || grid.length === 0) {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      return;
    }

    const rows = grid.length;
    const cols = grid[0].length;
    const width = canvas.clientWidth;
    const height = Math.floor((rows / cols) * width);
    canvas.width = width;
    canvas.height = height;

    const cellW = width / cols;
    const cellH = height / rows;

    ctx.clearRect(0, 0, width, height);
    
    // 그리드 셀 렌더링
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const val = grid[r][c];
        let fillStyle = '#e5e7eb'; // 기본: 빈 공간
        
        if (val === 1) {
          fillStyle = '#ef4444'; // 장애물 (빨간색)
        } else if (val === 2) {
          fillStyle = '#10b981'; // 인물 (초록색)
        } else if (val === 3) {
          fillStyle = '#3b82f6'; // 사물 (파란색)
        }
        
        const x = c * cellW + cellPadding;
        const y = r * cellH + cellPadding;
        const w = Math.max(0, cellW - cellPadding * 2);
        const h = Math.max(0, cellH - cellPadding * 2);
        
        ctx.fillStyle = fillStyle;
        ctx.fillRect(x, y, w, h);
      }
    }

    if (stroke) {
      ctx.strokeStyle = 'rgba(0,0,0,0.1)';
      ctx.lineWidth = 1;
      for (let c = 0; c <= cols; c++) {
        ctx.beginPath();
        ctx.moveTo(c * cellW, 0);
        ctx.lineTo(c * cellW, height);
        ctx.stroke();
      }
      for (let r = 0; r <= rows; r++) {
        ctx.beginPath();
        ctx.moveTo(0, r * cellH);
        ctx.lineTo(width, r * cellH);
        ctx.stroke();
      }
    }

    // 경로 렌더링
    if (path && path.length > 0) {
      ctx.strokeStyle = '#f59e0b';
      ctx.lineWidth = 3;
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
      
      ctx.beginPath();
      path.forEach((point, index) => {
        const x = point.x * cellW + cellW / 2;
        const y = point.y * cellH + cellH / 2;
        
        if (index === 0) {
          ctx.moveTo(x, y);
        } else {
          ctx.lineTo(x, y);
        }
      });
      ctx.stroke();
      
      // 경로 포인트 표시
      path.forEach((point, index) => {
        const x = point.x * cellW + cellW / 2;
        const y = point.y * cellH + cellH / 2;
        
        if (point.type === 'start') {
          ctx.fillStyle = '#10b981'; // 시작점 (초록색)
        } else if (point.type === 'end') {
          ctx.fillStyle = '#ef4444'; // 목표점 (빨간색)
        } else {
          ctx.fillStyle = '#f59e0b'; // 경유점 (주황색)
        }
        
        ctx.beginPath();
        ctx.arc(x, y, Math.min(cellW, cellH) * 0.2, 0, Math.PI * 2);
        ctx.fill();
        
        // 포인트 번호 표시
        ctx.fillStyle = '#ffffff';
        ctx.font = '12px Arial';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(index + 1, x, y);
      });
    }
    
    // 분석된 객체들 렌더링
    objects.forEach(obj => {
      const x = obj.x * cellW;
      const y = obj.y * cellH;
      const w = obj.width * cellW;
      const h = obj.height * cellH;
      
      // 바운딩 박스
      ctx.strokeStyle = obj.type === 'person' ? '#10b981' : 
                       obj.type === 'obstacle' ? '#ef4444' : '#3b82f6';
      ctx.lineWidth = 2;
      ctx.strokeRect(x, y, w, h);
      
      // 객체 타입 라벨
      ctx.fillStyle = '#000000';
      ctx.font = '10px Arial';
      ctx.textAlign = 'left';
      ctx.textBaseline = 'top';
      const label = obj.type === 'person' ? '👤' : 
                   obj.type === 'obstacle' ? '🚫' : '📦';
      ctx.fillText(label, x + 2, y + 2);
    });

    // 로봇 위치 표시
    if (robot) {
      ctx.fillStyle = '#8b5cf6';
      const x = robot.col * cellW;
      const y = robot.row * cellH;
      ctx.beginPath();
      ctx.arc(x + cellW / 2, y + cellH / 2, Math.min(cellW, cellH) * 0.3, 0, Math.PI * 2);
      ctx.fill();
      
      // 로봇 방향 표시
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(x + cellW / 2, y + cellH / 2);
      ctx.lineTo(x + cellW / 2, y + cellH / 2 - cellH * 0.4);
      ctx.stroke();
    }
  }, [grid, objects, path, robot, cellPadding, stroke]);

  return (
    <div className="w-full">
      <canvas ref={canvasRef} className="w-full" />
    </div>
  );
};

export default GridMapCanvas;


