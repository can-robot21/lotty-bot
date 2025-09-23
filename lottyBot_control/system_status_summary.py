# -*- coding: utf-8 -*-
"""
System Status Summary - 통합 상태 요약 시스템
로그 분석 기반 종합 상태 모니터링 및 보고서 생성
"""

import time
import json
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum

class SystemHealth(Enum):
    """시스템 건강도"""
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    CRITICAL = "critical"

class ComponentStatus(Enum):
    """컴포넌트 상태"""
    ONLINE = "online"
    OFFLINE = "offline"
    ERROR = "error"
    WARNING = "warning"
    UNKNOWN = "unknown"

@dataclass
class ComponentInfo:
    """컴포넌트 정보"""
    name: str
    status: ComponentStatus
    last_check: float
    response_time: float
    error_count: int
    details: Dict[str, Any]

@dataclass
class SystemSummary:
    """시스템 요약 정보"""
    timestamp: float
    overall_health: SystemHealth
    total_components: int
    online_components: int
    error_components: int
    components: List[ComponentInfo]
    recommendations: List[str]

class SystemStatusSummary:
    """통합 상태 요약 시스템"""
    
    def __init__(self):
        self.components = {}
        self.history = []
        self.max_history = 100  # 최대 100개 기록 보관
        
        # 임계값 설정
        self.thresholds = {
            'response_time_warning': 1.0,  # 1초
            'response_time_critical': 3.0,  # 3초
            'error_count_warning': 3,      # 3회
            'error_count_critical': 10,     # 10회
            'offline_time_warning': 30,     # 30초
            'offline_time_critical': 120     # 2분
        }
    
    def update_component_status(self, name: str, status: ComponentStatus, 
                              response_time: float = 0.0, details: Dict[str, Any] = None):
        """컴포넌트 상태 업데이트"""
        current_time = time.time()
        
        if name not in self.components:
            self.components[name] = ComponentInfo(
                name=name,
                status=status,
                last_check=current_time,
                response_time=response_time,
                error_count=0,
                details=details or {}
            )
        else:
            component = self.components[name]
            component.status = status
            component.last_check = current_time
            component.response_time = response_time
            component.details = details or component.details
            
            # 오류 카운트 업데이트
            if status in [ComponentStatus.ERROR, ComponentStatus.OFFLINE]:
                component.error_count += 1
            elif status == ComponentStatus.ONLINE:
                component.error_count = 0  # 온라인 시 오류 카운트 리셋
    
    def get_system_health(self) -> SystemHealth:
        """시스템 전체 건강도 계산"""
        if not self.components:
            return SystemHealth.UNKNOWN
        
        total_components = len(self.components)
        online_count = sum(1 for c in self.components.values() 
                          if c.status == ComponentStatus.ONLINE)
        error_count = sum(1 for c in self.components.values() 
                         if c.status in [ComponentStatus.ERROR, ComponentStatus.OFFLINE])
        
        # 건강도 계산
        online_ratio = online_count / total_components
        
        if online_ratio >= 0.9 and error_count == 0:
            return SystemHealth.EXCELLENT
        elif online_ratio >= 0.8 and error_count <= 1:
            return SystemHealth.GOOD
        elif online_ratio >= 0.6 and error_count <= 2:
            return SystemHealth.FAIR
        elif online_ratio >= 0.4:
            return SystemHealth.POOR
        else:
            return SystemHealth.CRITICAL
    
    def generate_summary(self) -> SystemSummary:
        """시스템 요약 생성"""
        current_time = time.time()
        
        # 컴포넌트 상태 분석
        total_components = len(self.components)
        online_components = sum(1 for c in self.components.values() 
                              if c.status == ComponentStatus.ONLINE)
        error_components = sum(1 for c in self.components.values() 
                             if c.status in [ComponentStatus.ERROR, ComponentStatus.OFFLINE])
        
        # 전체 건강도
        overall_health = self.get_system_health()
        
        # 권장사항 생성
        recommendations = self._generate_recommendations()
        
        # 컴포넌트 정보 변환
        component_list = [asdict(component) for component in self.components.values()]
        
        summary = SystemSummary(
            timestamp=current_time,
            overall_health=overall_health,
            total_components=total_components,
            online_components=online_components,
            error_components=error_components,
            components=component_list,
            recommendations=recommendations
        )
        
        # 히스토리에 추가
        self.history.append(summary)
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history:]
        
        return summary
    
    def _generate_recommendations(self) -> List[str]:
        """권장사항 생성"""
        recommendations = []
        current_time = time.time()
        
        for name, component in self.components.items():
            # 응답 시간 문제
            if component.response_time > self.thresholds['response_time_critical']:
                recommendations.append(f"{name}: 응답 시간이 너무 깁니다 ({component.response_time:.2f}s). 연결 상태를 확인하세요.")
            elif component.response_time > self.thresholds['response_time_warning']:
                recommendations.append(f"{name}: 응답 시간이 느립니다 ({component.response_time:.2f}s). 모니터링을 강화하세요.")
            
            # 오류 카운트 문제
            if component.error_count >= self.thresholds['error_count_critical']:
                recommendations.append(f"{name}: 오류가 많이 발생했습니다 ({component.error_count}회). 하드웨어 점검이 필요합니다.")
            elif component.error_count >= self.thresholds['error_count_warning']:
                recommendations.append(f"{name}: 오류가 증가하고 있습니다 ({component.error_count}회). 주의 깊게 모니터링하세요.")
            
            # 오프라인 시간 문제
            offline_time = current_time - component.last_check
            if component.status == ComponentStatus.OFFLINE:
                if offline_time > self.thresholds['offline_time_critical']:
                    recommendations.append(f"{name}: 오프라인 상태가 너무 깁니다 ({offline_time:.0f}초). 연결을 확인하세요.")
                elif offline_time > self.thresholds['offline_time_warning']:
                    recommendations.append(f"{name}: 오프라인 상태입니다 ({offline_time:.0f}초). 연결 상태를 점검하세요.")
        
        # 전체 시스템 권장사항
        overall_health = self.get_system_health()
        if overall_health == SystemHealth.CRITICAL:
            recommendations.append("시스템 상태가 심각합니다. 즉시 점검이 필요합니다.")
        elif overall_health == SystemHealth.POOR:
            recommendations.append("시스템 상태가 불량합니다. 점검을 권장합니다.")
        elif overall_health == SystemHealth.FAIR:
            recommendations.append("시스템 상태가 보통입니다. 정기 점검을 권장합니다.")
        
        return recommendations
    
    def get_status_report(self) -> str:
        """상태 보고서 텍스트 생성"""
        summary = self.generate_summary()
        
        report = f"""
=== 시스템 상태 보고서 ===
생성 시간: {datetime.fromtimestamp(summary.timestamp).strftime('%Y-%m-%d %H:%M:%S')}
전체 건강도: {summary.overall_health.value.upper()}

=== 컴포넌트 상태 ===
총 컴포넌트: {summary.total_components}개
온라인: {summary.online_components}개
오류: {summary.error_components}개

"""
        
        # 각 컴포넌트 상세 정보
        for component in summary.components:
            status_icon = {
                'online': '✅',
                'offline': '❌',
                'error': '🚨',
                'warning': '⚠️',
                'unknown': '❓'
            }.get(component['status'], '❓')
            
            report += f"{status_icon} {component['name']}: {component['status']}\n"
            report += f"   마지막 확인: {datetime.fromtimestamp(component['last_check']).strftime('%H:%M:%S')}\n"
            report += f"   응답 시간: {component['response_time']:.3f}초\n"
            report += f"   오류 횟수: {component['error_count']}회\n"
            
            if component['details']:
                report += f"   상세 정보: {component['details']}\n"
            report += "\n"
        
        # 권장사항
        if summary.recommendations:
            report += "=== 권장사항 ===\n"
            for i, rec in enumerate(summary.recommendations, 1):
                report += f"{i}. {rec}\n"
        
        return report
    
    def get_json_report(self) -> str:
        """JSON 형태 보고서 생성"""
        summary = self.generate_summary()
        
        # datetime 객체를 문자열로 변환
        summary_dict = asdict(summary)
        summary_dict['timestamp'] = datetime.fromtimestamp(summary.timestamp).isoformat()
        
        for component in summary_dict['components']:
            component['last_check'] = datetime.fromtimestamp(component['last_check']).isoformat()
        
        return json.dumps(summary_dict, indent=2, ensure_ascii=False)
    
    def get_health_trend(self, hours: int = 24) -> Dict[str, Any]:
        """건강도 트렌드 분석"""
        current_time = time.time()
        cutoff_time = current_time - (hours * 3600)
        
        # 지정된 시간 범위의 히스토리 필터링
        recent_history = [h for h in self.history if h.timestamp >= cutoff_time]
        
        if not recent_history:
            return {'error': 'No data available'}
        
        # 건강도 변화 분석
        health_counts = {}
        for summary in recent_history:
            health = summary.overall_health.value
            health_counts[health] = health_counts.get(health, 0) + 1
        
        # 트렌드 계산
        if len(recent_history) >= 2:
            first_health = recent_history[0].overall_health
            last_health = recent_history[-1].overall_health
            
            health_values = {
                SystemHealth.EXCELLENT: 5,
                SystemHealth.GOOD: 4,
                SystemHealth.FAIR: 3,
                SystemHealth.POOR: 2,
                SystemHealth.CRITICAL: 1
            }
            
            trend = health_values[last_health] - health_values[first_health]
            trend_direction = "improving" if trend > 0 else "declining" if trend < 0 else "stable"
        else:
            trend_direction = "insufficient_data"
        
        return {
            'period_hours': hours,
            'total_samples': len(recent_history),
            'health_distribution': health_counts,
            'trend_direction': trend_direction,
            'current_health': recent_history[-1].overall_health.value if recent_history else 'unknown',
            'average_online_ratio': sum(s.online_components / s.total_components for s in recent_history) / len(recent_history) if recent_history else 0
        }
    
    def export_report(self, filename: str = None) -> str:
        """보고서 파일로 내보내기"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"system_status_report_{timestamp}.json"
        
        try:
            report_data = {
                'generated_at': datetime.now().isoformat(),
                'current_summary': json.loads(self.get_json_report()),
                'health_trend_24h': self.get_health_trend(24),
                'health_trend_1h': self.get_health_trend(1),
                'history_count': len(self.history)
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False)
            
            return filename
            
        except Exception as e:
            return f"Export failed: {e}"
    
    def reset_statistics(self):
        """통계 초기화"""
        self.components.clear()
        self.history.clear()
    
    def get_component_status(self, name: str) -> Optional[ComponentInfo]:
        """특정 컴포넌트 상태 조회"""
        return self.components.get(name)
    
    def get_critical_components(self) -> List[ComponentInfo]:
        """심각한 문제가 있는 컴포넌트 목록"""
        critical = []
        current_time = time.time()
        
        for component in self.components.values():
            # 오류 카운트가 임계값을 초과하거나 오프라인 시간이 긴 경우
            if (component.error_count >= self.thresholds['error_count_critical'] or
                (component.status == ComponentStatus.OFFLINE and 
                 current_time - component.last_check > self.thresholds['offline_time_critical'])):
                critical.append(component)
        
        return critical
