document.addEventListener('DOMContentLoaded', () => {
    // 이 파일은 대시보드의 특정 기능들을 위한 추가 스크립트입니다.
    // 주요 네비게이션 로직은 new4.js에서 처리됩니다.

    // 지도 관련 추가 기능 (필요시)
    const mapCanvas = document.getElementById('mapCanvas');
    if (mapCanvas) {
        console.log("지도 캔버스 로드됨. 추가 기능을 여기에 구현하세요.");
    }

    // 추가적인 UI 상호작용이나 특별한 기능들을 여기에 구현할 수 있습니다.
    // 예: 드래그 앤 드롭, 키보드 단축키, 특별한 애니메이션 등

    console.log("대시보드 추가 스크립트 로드 완료.");
});
