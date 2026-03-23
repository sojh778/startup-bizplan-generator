"""Claude API를 사용하여 사업계획서 콘텐츠를 생성하는 모듈."""

import json
import time
import anthropic
from services.content_schema import (
    BusinessPlanContent, GeneralInfo, Summary,
    TeamMember, TimelineRow, BudgetRow, Partner,
)
from prompts.sections import (
    SYSTEM_PROMPT,
    general_info_prompt,
    problem_prompt,
    feasibility_prompt,
    growth_prompt,
    team_prompt,
    summary_prompt,
)


class AIGenerator:
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-20250514", max_tokens: int = 4096):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.max_tokens = max_tokens
        self.context_parts = []

    def _call_api(self, user_message: str, retries: int = 3) -> dict:
        """Claude API 호출 후 JSON 파싱. 실패 시 재시도."""
        for attempt in range(retries):
            try:
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    system=SYSTEM_PROMPT,
                    messages=[{"role": "user", "content": user_message}],
                )
                text = response.content[0].text.strip()

                # JSON 블록 추출 (```json ... ``` 또는 순수 JSON)
                if "```json" in text:
                    text = text.split("```json")[1].split("```")[0].strip()
                elif "```" in text:
                    text = text.split("```")[1].split("```")[0].strip()

                return json.loads(text)

            except json.JSONDecodeError:
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                raise ValueError(f"AI 응답을 JSON으로 파싱할 수 없습니다: {text[:200]}")
            except anthropic.APIError as e:
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                raise

    def _build_context(self) -> str:
        """지금까지 생성된 내용의 컨텍스트 요약."""
        if not self.context_parts:
            return ""
        return "\n이전 섹션 요약:\n" + "\n".join(self.context_parts)

    def generate_all(self, keyword: str, progress_callback=None) -> BusinessPlanContent:
        """키워드로 전체 사업계획서 콘텐츠 생성."""
        content = BusinessPlanContent()

        # 1. 일반현황
        if progress_callback:
            progress_callback("일반현황 생성 중...")
        data = self._call_api(general_info_prompt(keyword))
        content.general_info = GeneralInfo(**{k: data.get(k, "") for k in GeneralInfo.__dataclass_fields__})
        self.context_parts.append(
            f"기업명: {content.general_info.company_name}, "
            f"아이템명: {content.general_info.item_name}, "
            f"소재지: {content.general_info.location}"
        )

        # 2. 문제 인식
        if progress_callback:
            progress_callback("문제 인식 섹션 생성 중...")
        ctx = self._build_context()
        data = self._call_api(problem_prompt(keyword, ctx))
        content.problem_paragraphs = data.get("paragraphs", [])
        if content.problem_paragraphs:
            self.context_parts.append(f"문제인식 핵심: {content.problem_paragraphs[0][:100]}...")

        # 3. 실현 가능성
        if progress_callback:
            progress_callback("실현 가능성 섹션 생성 중...")
        ctx = self._build_context()
        data = self._call_api(feasibility_prompt(keyword, ctx))
        content.feasibility_paragraphs = data.get("paragraphs", [])

        # 협약기간 일정
        for row in data.get("contract_timeline", []):
            content.contract_timeline.append(TimelineRow(**{
                k: row.get(k, "") for k in TimelineRow.__dataclass_fields__
            }))

        # 예산
        for row in data.get("budget_rows", []):
            content.budget_rows.append(BudgetRow(**{
                k: row.get(k, "") for k in BudgetRow.__dataclass_fields__
            }))
        bt = data.get("budget_total", {})
        if bt:
            content.budget_total = BudgetRow(**{
                k: bt.get(k, "") for k in BudgetRow.__dataclass_fields__
            })

        if content.feasibility_paragraphs:
            self.context_parts.append(f"실현가능성 핵심: {content.feasibility_paragraphs[0][:100]}...")

        # 4. 성장전략
        if progress_callback:
            progress_callback("성장전략 섹션 생성 중...")
        ctx = self._build_context()
        data = self._call_api(growth_prompt(keyword, ctx))
        content.growth_paragraphs = data.get("paragraphs", [])

        for row in data.get("overall_timeline", []):
            content.overall_timeline.append(TimelineRow(**{
                k: row.get(k, "") for k in TimelineRow.__dataclass_fields__
            }))

        if content.growth_paragraphs:
            self.context_parts.append(f"성장전략 핵심: {content.growth_paragraphs[0][:100]}...")

        # 5. 팀 구성
        if progress_callback:
            progress_callback("팀 구성 섹션 생성 중...")
        ctx = self._build_context()
        data = self._call_api(team_prompt(keyword, ctx))
        content.team_paragraphs = data.get("paragraphs", [])

        for row in data.get("team_members", []):
            content.team_members.append(TeamMember(**{
                k: row.get(k, "") for k in TeamMember.__dataclass_fields__
            }))

        for row in data.get("partners", []):
            content.partners.append(Partner(**{
                k: row.get(k, "") for k in Partner.__dataclass_fields__
            }))

        # 6. 요약 (마지막에 생성)
        if progress_callback:
            progress_callback("요약 섹션 생성 중...")
        ctx = self._build_context()
        data = self._call_api(summary_prompt(keyword, ctx))
        content.summary = Summary(**{k: data.get(k, "") for k in Summary.__dataclass_fields__})

        return content
