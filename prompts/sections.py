"""각 섹션별 AI 프롬프트 템플릿."""

SYSTEM_PROMPT = """당신은 한국 초기창업패키지 사업계획서 전문 작성자입니다.
정부 지원사업 심사위원이 높은 점수를 줄 수 있도록 전문적이고 구체적인 사업계획서를 작성합니다.

작성 규칙:
- 전문적인 한국어 비즈니스 문체 사용
- 구체적인 수치, 통계, 시장 규모 포함
- 현실적이면서 설득력 있는 내용
- 반드시 요청된 JSON 형식으로만 응답
- JSON 외의 텍스트는 절대 포함하지 않음"""


def general_info_prompt(keyword: str) -> str:
    return f"""창업아이템 키워드: "{keyword}"

위 키워드를 기반으로 초기창업패키지 사업계획서의 일반현황 정보를 생성하세요.

JSON 형식:
{{
    "company_name": "회사명 (주)OO 형태",
    "establishment_date": "26.01.15 형태 (2025-2026년 사이)",
    "business_type": "개인사업자 또는 법인사업자",
    "representative_type": "단독대표",
    "business_number": "XXX-XX-XXXXX 형태의 사업자등록번호",
    "location": "OO시 OO구 형태의 소재지",
    "item_name": "창업아이템명 (OO기술이 적용된 OO기능의 OO제품·서비스 형태로 구체적으로)",
    "deliverables": "협약기간 내 산출물 (예: 모바일 어플리케이션(1개), 웹사이트(1개))",
    "support_field": "제조 또는 지식서비스 중 택1",
    "tech_field": "기계·소재, 전기·전자, 정보·통신, 화공·섬유, 바이오·의료·생명, 에너지·자원, 공예·디자인 중 택1",
    "gov_budget": "정부지원사업비 (최대 1억원, 예: 85백만원)",
    "self_cash": "자기부담 현금 (예: 9백만원)",
    "self_inkind": "자기부담 현물 (예: 6백만원)",
    "total_budget": "총사업비 (예: 100백만원)",
    "region_type": "일반지역"
}}"""


def problem_prompt(keyword: str, context: str) -> str:
    return f"""창업아이템: "{keyword}"
{context}

'문제 인식(Problem) - 창업 아이템의 필요성' 섹션을 작성하세요.

3개의 문단을 각각 300-500자로 작성합니다:
1. 국내외 시장 현황 및 문제점 (구체적 통계, 시장 규모 포함)
2. 문제 해결을 위한 창업 아이템의 개발 필요성
3. 개발 아이템 소개 및 시장 공백

각 문단은 'ㅇ '로 시작합니다.

JSON 형식:
{{
    "paragraphs": [
        "ㅇ 첫 번째 문단 (시장 현황 및 문제점)...",
        "ㅇ 두 번째 문단 (개발 필요성)...",
        "ㅇ 세 번째 문단 (아이템 소개 및 시장 공백)..."
    ]
}}"""


def feasibility_prompt(keyword: str, context: str) -> str:
    return f"""창업아이템: "{keyword}"
{context}

'실현 가능성(Solution) - 창업 아이템의 개발 계획' 섹션을 작성하세요.

내용:
1. 아이디어를 제품·서비스로 개발하는 구체적 계획
2. 차별성 및 경쟁력 확보 전략
3. 핵심 기술 및 구현 방안

1개의 긴 문단(500-800자)을 'ㅇ '로 시작하여 작성합니다.

또한 협약기간 내 사업추진일정(4-5개 항목)과 예산 집행계획(4-5개 항목)을 함께 작성합니다.
정부지원사업비는 최대 1억원 한도입니다.

JSON 형식:
{{
    "paragraphs": [
        "ㅇ 개발 계획 및 차별성 문단..."
    ],
    "contract_timeline": [
        {{"order": "1", "content": "추진내용", "period": "26.04 ~ 26.06", "detail": "세부내용"}},
        {{"order": "2", "content": "추진내용", "period": "26.05 ~ 26.08", "detail": "세부내용"}},
        {{"order": "3", "content": "추진내용", "period": "26.07 ~ 26.10", "detail": "세부내용"}},
        {{"order": "4", "content": "추진내용", "period": "26.09 ~ 26.12", "detail": "세부내용"}}
    ],
    "budget_rows": [
        {{"category": "재료비", "plan": "▪ 구체적 항목(수량×단가)", "gov_amount": "금액", "self_cash": "", "self_inkind": "", "total": "금액"}},
        {{"category": "외주용역비", "plan": "▪ 구체적 용역 내용", "gov_amount": "금액", "self_cash": "금액", "self_inkind": "", "total": "금액"}},
        {{"category": "인건비", "plan": "▪ 개발인력 인건비", "gov_amount": "금액", "self_cash": "", "self_inkind": "금액", "total": "금액"}},
        {{"category": "기타경비", "plan": "▪ 마케팅, 특허출원 등", "gov_amount": "금액", "self_cash": "", "self_inkind": "", "total": "금액"}}
    ],
    "budget_total": {{"gov_amount": "정부지원 합계", "self_cash": "현금 합계", "self_inkind": "현물 합계", "total": "총합계"}}
}}

금액은 원 단위 숫자(콤마 포함)로 작성합니다 (예: "35,000,000").
예산 합계가 정확히 맞도록 계산하세요."""


def growth_prompt(keyword: str, context: str) -> str:
    return f"""창업아이템: "{keyword}"
{context}

'성장전략(Scale-up) - 사업화 추진 전략' 섹션을 작성하세요.

2개의 문단을 각각 400-600자로 작성합니다:
1. 타깃 시장 진입 전략 및 경쟁력 확보 (경쟁사 분석, 시장 진입 전략, 비즈니스 모델)
2. 투자유치 전략 및 ESG 경영 (투자유치 계획, 전체 사업 로드맵, ESG 고려사항)

각 문단은 'ㅇ '로 시작합니다.

또한 전체 사업단계 추진일정(4-5개 항목)을 작성합니다.

JSON 형식:
{{
    "paragraphs": [
        "ㅇ 시장 진입 전략 및 비즈니스 모델 문단...",
        "ㅇ 투자유치 및 ESG 문단..."
    ],
    "overall_timeline": [
        {{"order": "1", "content": "추진내용", "period": "26년 상반기", "detail": "세부내용"}},
        {{"order": "2", "content": "추진내용", "period": "26.07 ~ 26.12", "detail": "세부내용"}},
        {{"order": "3", "content": "추진내용", "period": "27년 상반기", "detail": "세부내용"}},
        {{"order": "4", "content": "추진내용", "period": "27년 하반기", "detail": "세부내용"}}
    ]
}}"""


def team_prompt(keyword: str, context: str) -> str:
    return f"""창업아이템: "{keyword}"
{context}

'팀 구성(Team) - 대표자 및 팀원 구성 계획' 섹션을 작성하세요.

1개의 긴 문단(400-600자)을 작성합니다:
- 대표자의 보유 역량 (개발/구체화/성과 창출 역량)
- 팀원 보유 역량
- 업무파트너 현황 및 활용 방안
- 향후 채용 계획

문단은 'ㅇ '로 시작합니다.

또한 팀원 구성표(3-4명)와 협력기관(2-3개)을 작성합니다.
개인정보는 마스킹합니다 (성명 대신 직위만, 학교명 대신 학위만).

JSON 형식:
{{
    "paragraphs": [
        "ㅇ 대표자 및 팀 역량 문단..."
    ],
    "team_members": [
        {{"order": "1", "position": "직위", "task": "담당업무", "capability": "학위, 경력 등", "status": "완료 또는 예정('26.06)"}},
        {{"order": "2", "position": "직위", "task": "담당업무", "capability": "학위, 경력 등", "status": "완료 또는 예정('26.06)"}},
        {{"order": "3", "position": "직위", "task": "담당업무", "capability": "학위, 경력 등", "status": "예정('26.06)"}}
    ],
    "partners": [
        {{"order": "1", "name": "○○기업", "capability": "보유역량", "cooperation": "협업방안", "timing": "26.04"}},
        {{"order": "2", "name": "○○연구소", "capability": "보유역량", "cooperation": "협업방안", "timing": "26.06"}}
    ]
}}"""


def summary_prompt(keyword: str, context: str) -> str:
    return f"""창업아이템: "{keyword}"
{context}

위 전체 내용을 바탕으로 사업계획서 요약 테이블을 작성하세요.

JSON 형식:
{{
    "item_name": "창업아이템 명칭 (간결하게)",
    "category": "아이템 범주 (예: AI/SaaS/헬스케어/제조 등)",
    "item_overview": "아이템 개요 (용도, 사양, 가격, 핵심기능, 고객혜택 등 200-300자)",
    "problem_summary": "문제 인식 요약 (100-150자)",
    "solution_summary": "실현 가능성 요약 (100-150자)",
    "growth_summary": "성장전략 요약 (100-150자)",
    "team_summary": "팀 구성 요약 (100-150자)"
}}"""
