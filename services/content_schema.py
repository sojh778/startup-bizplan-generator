from dataclasses import dataclass, field


@dataclass
class GeneralInfo:
    company_name: str = ""
    establishment_date: str = ""
    business_type: str = ""
    representative_type: str = ""
    business_number: str = ""
    location: str = ""
    item_name: str = ""
    deliverables: str = ""
    support_field: str = ""
    tech_field: str = ""
    gov_budget: str = ""
    self_cash: str = ""
    self_inkind: str = ""
    total_budget: str = ""
    region_type: str = ""


@dataclass
class TeamMember:
    order: str = ""
    position: str = ""
    task: str = ""
    capability: str = ""
    status: str = ""


@dataclass
class TimelineRow:
    order: str = ""
    content: str = ""
    period: str = ""
    detail: str = ""


@dataclass
class BudgetRow:
    category: str = ""
    plan: str = ""
    gov_amount: str = ""
    self_cash: str = ""
    self_inkind: str = ""
    total: str = ""


@dataclass
class Partner:
    order: str = ""
    name: str = ""
    capability: str = ""
    cooperation: str = ""
    timing: str = ""


@dataclass
class Summary:
    item_name: str = ""
    category: str = ""
    item_overview: str = ""
    problem_summary: str = ""
    solution_summary: str = ""
    growth_summary: str = ""
    team_summary: str = ""


@dataclass
class BusinessPlanContent:
    general_info: GeneralInfo = field(default_factory=GeneralInfo)
    summary: Summary = field(default_factory=Summary)
    problem_paragraphs: list[str] = field(default_factory=list)
    feasibility_paragraphs: list[str] = field(default_factory=list)
    growth_paragraphs: list[str] = field(default_factory=list)
    team_paragraphs: list[str] = field(default_factory=list)
    contract_timeline: list[TimelineRow] = field(default_factory=list)
    overall_timeline: list[TimelineRow] = field(default_factory=list)
    budget_rows: list[BudgetRow] = field(default_factory=list)
    budget_total: BudgetRow = field(default_factory=BudgetRow)
    team_members: list[TeamMember] = field(default_factory=list)
    partners: list[Partner] = field(default_factory=list)
