"""DOCX 템플릿을 AI 생성 콘텐츠로 채우는 모듈."""

import copy
import os
import shutil
from docx import Document
from docx.shared import RGBColor, Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from services.content_schema import BusinessPlanContent


BLUE = RGBColor(0x00, 0x00, 0xFF)
BLACK = RGBColor(0x00, 0x00, 0x00)


def is_blue_run(run):
    """런의 글자색이 파란색(0000FF)인지 확인."""
    if run.font.color and run.font.color.rgb == BLUE:
        return True
    # rPr에서 직접 확인 (python-docx가 감지 못하는 경우)
    rpr = run._element.find(qn('w:rPr'))
    if rpr is not None:
        color = rpr.find(qn('w:color'))
        if color is not None and color.get(qn('w:val')) == '0000FF':
            return True
    return False


def set_run_text(run, text, color=BLACK):
    """런의 텍스트와 색상을 설정."""
    run.text = text
    run.font.color.rgb = color
    # xml:space="preserve" 설정
    t_elem = run._element.find(qn('w:t'))
    if t_elem is not None:
        t_elem.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')


def clear_blue_runs_in_cell(cell):
    """셀 내 파란색 런의 텍스트를 모두 제거."""
    for para in cell.paragraphs:
        for run in para.runs:
            if is_blue_run(run):
                run.text = ""
                run.font.color.rgb = BLACK


def replace_blue_text_in_cell(cell, new_text):
    """셀 내 파란색 텍스트를 새 텍스트로 교체. 첫 번째 파란 런에 텍스트를 넣고 나머지는 제거."""
    first_blue_found = False
    for para in cell.paragraphs:
        for run in para.runs:
            if is_blue_run(run):
                if not first_blue_found:
                    set_run_text(run, new_text, BLACK)
                    first_blue_found = True
                else:
                    run.text = ""
                    run.font.color.rgb = BLACK
    # 파란색 런이 없으면 첫 번째 문단에 런 추가
    if not first_blue_found and cell.paragraphs:
        run = cell.paragraphs[0].add_run(new_text)
        run.font.color.rgb = BLACK


def set_paragraph_text(para, text):
    """기존 문단의 ㅇ 런에 텍스트를 설정하거나, 런이 있으면 첫 런에 텍스트 설정."""
    if para.runs:
        para.runs[0].text = text
        para.runs[0].font.color.rgb = BLACK
        # 나머지 런 제거
        for run in para.runs[1:]:
            run.text = ""
    else:
        run = para.add_run(text)
        run.font.color.rgb = BLACK


def insert_paragraph_after(para, text, copy_format=True):
    """기존 문단 뒤에 새 문단을 삽입. 서식을 복사."""
    new_p = OxmlElement('w:p')

    # pPr 복사 (서식 유지, 단 sectPr은 복사하지 않음)
    existing_ppr = para._element.find(qn('w:pPr'))
    if existing_ppr is not None and copy_format:
        new_ppr = copy.deepcopy(existing_ppr)
        # sectPr이 있으면 제거 (페이지 나눔 방지)
        sect_pr = new_ppr.find(qn('w:sectPr'))
        if sect_pr is not None:
            new_ppr.remove(sect_pr)
        new_p.append(new_ppr)

    # 텍스트 런 추가
    new_r = OxmlElement('w:r')
    # 기존 런의 rPr 복사
    if para.runs:
        existing_rpr = para.runs[0]._element.find(qn('w:rPr'))
        if existing_rpr is not None:
            new_rpr = copy.deepcopy(existing_rpr)
            # 색상을 검은색으로 변경
            color_elem = new_rpr.find(qn('w:color'))
            if color_elem is not None:
                color_elem.set(qn('w:val'), '000000')
            else:
                color_elem = OxmlElement('w:color')
                color_elem.set(qn('w:val'), '000000')
                new_rpr.append(color_elem)
            new_r.append(new_rpr)

    new_t = OxmlElement('w:t')
    new_t.text = text
    new_t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    new_r.append(new_t)
    new_p.append(new_r)

    # 기존 문단 바로 뒤에 삽입
    para._element.addnext(new_p)
    return new_p


def fill_table_3(doc, info):
    """Table 3: 일반현황 - 기업명, 날짜, 사업자구분 등."""
    table = doc.tables[3]
    mapping = {
        (0, 1): info.company_name,
        (0, 3): info.establishment_date,
        (1, 1): info.business_type,
        (1, 3): info.representative_type,
        (2, 1): info.business_number,
        (2, 3): info.location,
    }
    for (row, col), value in mapping.items():
        if value:
            replace_blue_text_in_cell(table.rows[row].cells[col], value)


def fill_table_4(doc, info, content):
    """Table 4: 창업아이템명, 산출물, 예산, 팀원 등."""
    table = doc.tables[4]

    # Row 0: 창업아이템명 (cell index 3)
    if info.item_name:
        replace_blue_text_in_cell(table.rows[0].cells[3], info.item_name)

    # Row 1: 산출물 (cell index 3)
    if info.deliverables:
        replace_blue_text_in_cell(table.rows[1].cells[3], info.deliverables)

    # Row 2-5: 지원 분야, 전문기술분야 - 체크박스 처리
    # support_field와 tech_field에 따라 □를 ■로 변경
    _fill_checkbox(table, info.support_field, info.tech_field)

    # Row 8: 예산 (00백만원 → 실제 금액)
    if info.gov_budget:
        _replace_text_in_row_cells(table.rows[8], "00백만원", [
            info.gov_budget, info.self_cash, info.self_inkind, info.total_budget
        ])

    # Row 12-15: 팀원 정보
    for i, member in enumerate(content.team_members[:3]):
        row_idx = 12 + i
        if row_idx < len(table.rows):
            row = table.rows[row_idx]
            cells = row.cells
            # 중복 셀 제거를 위해 고유 셀만 처리
            seen = set()
            unique_cells = []
            for cell in cells:
                cid = id(cell)
                if cid not in seen:
                    seen.add(cid)
                    unique_cells.append(cell)

            values = [member.order, member.position, member.task, member.capability, member.status]
            for ci, val in enumerate(values):
                if ci < len(unique_cells) and val:
                    replace_blue_text_in_cell(unique_cells[ci], val)


def _fill_checkbox(table, support_field, tech_field):
    """지원분야/전문기술분야 체크박스 처리."""
    support_map = {"제조": (2, 3), "지식서비스": (2, 8)}
    tech_map = {
        "기계·소재": (3, 3), "전기·전자": (3, 8), "정보·통신": (3, 14),
        "화공·섬유": (4, 3), "바이오·의료·생명": (4, 8), "에너지·자원": (4, 14),
        "공예·디자인": (5, 3),
    }
    if support_field in support_map:
        row, col = support_map[support_field]
        for run in table.rows[row].cells[col].paragraphs[0].runs:
            if run.text.strip() == "□":
                run.text = "■"
    if tech_field in tech_map:
        row, col = tech_map[tech_field]
        for run in table.rows[row].cells[col].paragraphs[0].runs:
            if run.text.strip() == "□":
                run.text = "■"


def _replace_text_in_row_cells(row, old_text, new_values):
    """행의 셀에서 old_text를 순서대로 new_values로 교체."""
    seen = set()
    value_idx = 0
    for cell in row.cells:
        cid = id(cell)
        if cid in seen:
            continue
        seen.add(cid)
        cell_text = cell.text.strip()
        if old_text in cell_text and value_idx < len(new_values):
            for para in cell.paragraphs:
                for run in para.runs:
                    if old_text in run.text:
                        run.text = run.text.replace(old_text, new_values[value_idx])
            value_idx += 1


def fill_table_5(doc, summary):
    """Table 5: 요약 테이블 - 명칭, 범주, 아이템개요, 문제인식, 실현가능성, 성장전략, 팀구성."""
    table = doc.tables[5]

    # Row 0: 명칭 (cell 1), 범주 (cell 3 or 4)
    if summary.item_name:
        cell = table.rows[0].cells[1]
        if not cell.paragraphs[0].runs:
            run = cell.paragraphs[0].add_run(summary.item_name)
            run.font.color.rgb = BLACK
            run.font.size = Pt(9)
        else:
            set_run_text(cell.paragraphs[0].runs[0], summary.item_name)

    if summary.category:
        cell = table.rows[0].cells[4]
        if not cell.paragraphs[0].runs:
            run = cell.paragraphs[0].add_run(summary.category)
            run.font.color.rgb = BLACK
            run.font.size = Pt(9)
        else:
            set_run_text(cell.paragraphs[0].runs[0], summary.category)

    # Rows 1-5: 내용 셀 (cell index 1이 병합된 큰 셀)
    row_content_map = {
        1: summary.item_overview,
        2: summary.problem_summary,
        3: summary.solution_summary,
        4: summary.growth_summary,
        5: summary.team_summary,
    }
    for row_idx, text in row_content_map.items():
        if text:
            cell = table.rows[row_idx].cells[1]
            if not cell.paragraphs[0].runs:
                run = cell.paragraphs[0].add_run(text)
                run.font.color.rgb = BLACK
                run.font.size = Pt(9)
            else:
                set_run_text(cell.paragraphs[0].runs[0], text)


def fill_timeline_table(table, timeline_rows):
    """사업추진일정 테이블 채우기 (Table 6, 9)."""
    # Row 0은 헤더, Row 1~N은 데이터
    for i, tr in enumerate(timeline_rows):
        row_idx = i + 1
        if row_idx >= len(table.rows):
            break
        row = table.rows[row_idx]
        seen = set()
        unique_cells = []
        for cell in row.cells:
            cid = id(cell)
            if cid not in seen:
                seen.add(cid)
                unique_cells.append(cell)

        values = [tr.order, tr.content, tr.period, tr.detail]
        for ci, val in enumerate(values):
            if ci < len(unique_cells) and val:
                replace_blue_text_in_cell(unique_cells[ci], val)


def fill_budget_table(doc, budget_rows, budget_total):
    """Table 8: 사업비 집행계획 테이블."""
    table = doc.tables[8]
    # Rows 3-6 are data rows, row 7 is total
    for i, br in enumerate(budget_rows):
        row_idx = i + 3
        if row_idx >= len(table.rows) - 1:  # 마지막 행은 합계
            break
        row = table.rows[row_idx]
        seen = set()
        unique_cells = []
        for cell in row.cells:
            cid = id(cell)
            if cid not in seen:
                seen.add(cid)
                unique_cells.append(cell)

        values = [br.category, br.plan, br.gov_amount, br.self_cash, br.self_inkind, br.total]
        for ci, val in enumerate(values):
            if ci < len(unique_cells):
                if val:
                    replace_blue_text_in_cell(unique_cells[ci], val)
                else:
                    clear_blue_runs_in_cell(unique_cells[ci])

    # 합계 행 (마지막 행)
    if budget_total:
        last_row = table.rows[-1]
        seen = set()
        unique_cells = []
        for cell in last_row.cells:
            cid = id(cell)
            if cid not in seen:
                seen.add(cid)
                unique_cells.append(cell)

        # 합계 행: unique_cells[0]=합계(skip), [1]=정부지원, [2]=현금, [3]=현물, [4]=총합계
        total_values = [None, budget_total.gov_amount, budget_total.self_cash,
                        budget_total.self_inkind, budget_total.total]
        for ci, val in enumerate(total_values):
            if ci < len(unique_cells) and val:
                replace_blue_text_in_cell(unique_cells[ci], val)
            elif ci < len(unique_cells):
                clear_blue_runs_in_cell(unique_cells[ci])


def fill_team_table(doc, team_members):
    """Table 10: 팀 구성 테이블."""
    table = doc.tables[10]
    for i, member in enumerate(team_members):
        row_idx = i + 1
        if row_idx >= len(table.rows):
            break
        row = table.rows[row_idx]
        seen = set()
        unique_cells = []
        for cell in row.cells:
            cid = id(cell)
            if cid not in seen:
                seen.add(cid)
                unique_cells.append(cell)

        values = [member.order, member.position, member.task, member.capability, member.status]
        for ci, val in enumerate(values):
            if ci < len(unique_cells) and val:
                replace_blue_text_in_cell(unique_cells[ci], val)


def fill_partner_table(doc, partners):
    """Table 11: 협력기관 테이블."""
    table = doc.tables[11]
    for i, partner in enumerate(partners):
        row_idx = i + 1
        if row_idx >= len(table.rows):
            break
        row = table.rows[row_idx]
        seen = set()
        unique_cells = []
        for cell in row.cells:
            cid = id(cell)
            if cid not in seen:
                seen.add(cid)
                unique_cells.append(cell)

        values = [partner.order, partner.name, partner.capability, partner.cooperation, partner.timing]
        for ci, val in enumerate(values):
            if ci < len(unique_cells) and val:
                replace_blue_text_in_cell(unique_cells[ci], val)


def fill_body_paragraphs(doc, content):
    """본문 ㅇ 문단들을 AI 생성 콘텐츠로 채우기."""
    # 문단 인덱스 → 섹션 매핑
    # Para 16, 20, 24: 문제 인식 (3개 문단)
    # Para 52: 실현 가능성
    # Para 69, 75: 성장전략
    # Para 100: 팀 구성

    para_section_map = {
        16: ('problem', 0),
        20: ('problem', 1),
        24: ('problem', 2),
        52: ('feasibility', 0),
        69: ('growth', 0),
        75: ('growth', 1),
        100: ('team', 0),
    }

    section_data = {
        'problem': content.problem_paragraphs,
        'feasibility': content.feasibility_paragraphs,
        'growth': content.growth_paragraphs,
        'team': content.team_paragraphs,
    }

    for para_idx, (section, sub_idx) in para_section_map.items():
        paragraphs = section_data.get(section, [])
        if sub_idx < len(paragraphs):
            text = paragraphs[sub_idx]
            if para_idx < len(doc.paragraphs):
                set_paragraph_text(doc.paragraphs[para_idx], text)


def clear_ellipsis_rows(doc):
    """테이블의 '...' / '…' 플레이스홀더 행의 파란색 텍스트를 제거."""
    # 각 테이블의 마지막 데이터 행에 있는 ... 또는 … 제거
    ellipsis_locations = [
        (4, 15),   # Table 4: 팀원 목록 마지막 행
        (6, 5),    # Table 6: 협약기간 일정 마지막 행
        (8, 6),    # Table 8: 예산 ... 행
        (9, 5),    # Table 9: 전체 일정 마지막 행
        (10, 3),   # Table 10: 팀 구성 마지막 행
        (11, 3),   # Table 11: 협력기관 마지막 행
    ]
    for table_idx, row_idx in ellipsis_locations:
        if table_idx < len(doc.tables):
            table = doc.tables[table_idx]
            if row_idx < len(table.rows):
                for cell in table.rows[row_idx].cells:
                    clear_blue_runs_in_cell(cell)


def remove_instruction_texts(doc):
    """※ 안내 텍스트 (파란색)를 제거."""
    # Table 0: 목차 안내
    if doc.tables:
        clear_blue_runs_in_cell(doc.tables[0].rows[0].cells[0])

    # Table 7: 예산 안내
    if len(doc.tables) > 7:
        clear_blue_runs_in_cell(doc.tables[7].rows[0].cells[0])

    # 본문의 ※ 문단 (Para 97)
    if len(doc.paragraphs) > 97:
        para = doc.paragraphs[97]
        if para.text.strip().startswith("※"):
            for run in para.runs:
                run.text = ""


def fill_template(template_path: str, content: BusinessPlanContent, output_path: str) -> str:
    """템플릿 DOCX를 콘텐츠로 채워서 output_path에 저장."""
    # 템플릿 복사
    shutil.copy2(template_path, output_path)

    doc = Document(output_path)

    # 1. 안내 텍스트 및 플레이스홀더 제거
    remove_instruction_texts(doc)
    clear_ellipsis_rows(doc)

    # 2. Table 3: 일반현황
    fill_table_3(doc, content.general_info)

    # 3. Table 4: 아이템명, 산출물, 예산, 팀원
    fill_table_4(doc, content.general_info, content)

    # 4. Table 5: 요약
    fill_table_5(doc, content.summary)

    # 5. Table 6: 사업추진일정 (협약기간)
    fill_timeline_table(doc.tables[6], content.contract_timeline)

    # 6. Table 8: 사업비 집행계획
    fill_budget_table(doc, content.budget_rows, content.budget_total)

    # 7. Table 9: 사업추진일정 (전체)
    fill_timeline_table(doc.tables[9], content.overall_timeline)

    # 8. Table 10: 팀 구성
    fill_team_table(doc, content.team_members)

    # 9. Table 11: 협력기관
    fill_partner_table(doc, content.partners)

    # 10. 본문 ㅇ 문단 채우기
    fill_body_paragraphs(doc, content)

    doc.save(output_path)
    return output_path
