"""Translations of the texts that `core` returns in English (criteria, findings, notes).

`core` keeps English as its single language (tools, tests and CI read it). The report and other
human-facing outputs translate at the edge with `tr()`, `finding()` and `detail()`.
A test makes sure every transition criterion written in `core.check_transition` has a translation.
"""

from __future__ import annotations

import re

CRITERIA_PT = {
    # phase 1
    "DPR exists": "DPR existe",
    "Traceability matrix exists": "Matriz de rastreabilidade existe",
    "Every requirement has origin and a valid planned method":
        "Todo requisito tem origem e um método previsto válido",
    "Weights and scores recorded; threshold justified; sensitivity done":
        "Pesos e notas registrados; limiar justificado; análise de sensibilidade feita",
    "Every variable parameter has a source; preliminary values have a revision condition":
        "Todo parâmetro variável tem fonte; valores preliminares têm condição de revisão",
    "Mission profile consistent with the team's calendar": "Perfil de missão coerente com o calendário da equipe",
    "Robustness matrix: every sector with codes": "Matriz de robustez: todo setor com códigos",
    "User-interface requirements validated with the users": "Requisitos de interface validados com os usuários",
    "Regulatory list at current versions; conflicts resolved; re-checked after the last new REQ":
        "Lista regulatória nas versões vigentes; conflitos resolvidos; revisada após o último REQ novo",
    "Four writing rules met by every requirement": "As quatro regras de redação atendidas por todo requisito",
    # phase 2
    "DAT exists": "DAT existe",
    "Interface table exists": "Tabela de interfaces existe",
    "Data dictionary exists": "Dicionário de dados existe",
    "No requirement without allocation": "Nenhum requisito sem alocação",
    "Every interface has origin, destination and owner": "Toda interface tem origem, destino e responsável",
    "At least one DEC recorded": "Ao menos uma DEC registrada",
    "At least two architecture alternatives evaluated; equal-weights check done":
        "Ao menos duas alternativas de arquitetura avaliadas; verificação com pesos iguais feita",
    "Every module with sector and inherited robustness requirements":
        "Todo módulo com setor e requisitos de robustez herdados",
    "Time base defined, including absolute time at boot": "Base de tempo definida, incluindo hora absoluta na partida",
    "Every technical budget with the minimum margin for its maturity":
        "Todo orçamento técnico com a margem mínima para sua maturidade",
    "Every pending item with owner and deadline": "Toda pendência com responsável e prazo",
    # phase 3
    "BOM per module": "BOM por módulo",
    "Bring-up log per module": "Registro de bring-up por módulo",
    "Module verification report": "Relatório de verificação do módulo",
    "Every BOM item traces to a REQ or INT": "Todo item da BOM rastreia a um REQ ou INT",
    "Every BOM item has a manufacturer part number": "Todo item da BOM tem código do fabricante",
    "Requirements allocated to modules point to a design item":
        "Requisitos alocados a módulos apontam para um item de projeto",
    "Schematic inspection review recorded": "Revisão por inspeção do esquemático registrada",
    "Fabrication files generated from an identified repo version":
        "Arquivos de fabricação gerados a partir de uma versão identificada do repositório",
    "Firmware release numbered and tagged; README lets a newcomer build and flash":
        "Versão do firmware numerada e com tag; o README permite a um novato compilar e gravar",
    "Every REQ allocated to the module verified or with an open NC":
        "Todo REQ alocado ao módulo verificado ou com NC aberta",
    # phase 4
    "Scenarios": "Cenários",
    "Data format specification": "Especificação do formato de dados",
    "Verification and evaluation report": "Relatório de verificação e avaliação",
    "Every DPR interface requirement covered by a scenario": "Todo requisito de interface do DPR coberto por um cenário",
    "Driver HMI approved by the driver in a recorded evaluation":
        "IHM do piloto aprovada pelo piloto em avaliação registrada",
    "Receiving software installed by a member who did not develop it, with the README only":
        "Software de recepção instalado por um membro que não o desenvolveu, só com o README",
    "Data format consistent with the current data dictionary": "Formato de dados coerente com o dicionário de dados atual",
    "Analysis routine processes the reference files without error":
        "Rotina de análise processa os arquivos de referência sem erro",
    "Latency and refresh within requirements; critical problems solved":
        "Latência e taxa de atualização dentro dos requisitos; problemas críticos resolvidos",
    # phase 5
    "Load inventory": "Inventário de cargas",
    "Wire and connector list": "Lista de fios e conectores",
    "Calculation memo": "Memorial de cálculo",
    "Every load has the origin of its value": "Toda carga tem a origem do seu valor",
    "Share of loads measured": "Parcela de cargas medidas",
    "Rule items met per the compliance list": "Itens do regulamento atendidos conforme a lista de conformidade",
    "Wire list matches the harness as built": "Lista de fios confere com o chicote montado",
    "All branches coordinated (I_B <= I_n <= I_Z); autonomy above the reference scenario with margin":
        "Todos os ramais coordenados (I_B <= I_n <= I_Z); autonomia acima do cenário de referência com margem",
    "No pending item affecting safety": "Nenhuma pendência que afete a segurança",
    # phase 6
    "DVP&R": "DVP&R",
    "Validation report": "Relatório de validação",
    "Every requirement has a result or a justification": "Todo requisito tem resultado ou justificativa",
    "Every critical requirement passed": "Todo requisito crítico aprovado",
    "NCs closed or accepted by DEC": "NCs fechadas ou aceitas por DEC",
    "Raw data preserved and referenced from the records": "Dados brutos preservados e referenciados nos registros",
    # phase 7
    "Baseline record": "Registro de baseline",
    "Technical manual": "Manual técnico",
    "Onboarding guide": "Guia de integração de novos membros",
    "Transmissibility test": "Teste de transmissibilidade",
    "Lessons learned recorded": "Lições aprendidas registradas",
    "Final traceability matrix complete": "Matriz de rastreabilidade final completa",
    "Baseline tagged in the repository": "Baseline marcada com tag no repositório",
    "Manual and onboarding guide tested by members who did not write them":
        "Manual e guia de integração testados por membros que não os escreveram",
    "edf.yaml lists the inputs for the next cycle": "edf.yaml lista as entradas para o próximo ciclo",
    # every phase
    "Phase review record": "Registro da revisão de fase",
    "Proposed or provisional DECs approved, changed or superseded by a person":
        "DECs propostas ou provisórias aprovadas, alteradas ou substituídas por uma pessoa",
    "Review by a person (recommended: not an author; else self-review noted in the tailoring DEC); "
    "result recorded by the reviewer":
        "Revisão por uma pessoa (recomendado: não autora; senão, autorrevisão anotada na DEC de adaptação); "
        "resultado registrado pelo revisor",
    "Safety module: audit clean": "Módulo de segurança: auditoria sem lacunas",
    "Safety module: reviewed by the safety reviewer in edf.yaml":
        "Módulo de segurança: revisado pelo revisor de segurança do edf.yaml",
}

# check -> (title, why)
FINDINGS = {
    "en": {
        "duplicate_req_rows": "Duplicated requirement rows", "malformed_ids": "Malformed IDs",
        "derived_without_parent": "Derived requirement without parent", "missing_origin": "No origin",
        "missing_planned_method": "No planned method", "unknown_method": "Unknown method",
        "missing_allocation": "Not allocated", "missing_design_item": "No design item",
        "missing_verification": "No test", "not_tested_without_justification": "Not tested, no justification",
        "missing_status": "No status", "critical_not_passed": "Critical requirement not passed",
        "references_to_undefined_ids": "References to undefined IDs", "orphan_tests": "Orphan tests",
        "no_safety_reviewer": "No safety reviewer", "empty_hazard_log": "Empty hazard log",
        "level_below_table": "Level below the table", "hazard_without_rating": "Hazard without S/E/C",
        "hazard_without_safety_goal": "Hazard without safety goal",
        "hazard_without_safe_state": "Hazard without safe state",
        "hazard_without_requirements": "Hazard without requirements", "hazard_without_tests": "Hazard without tests",
        "safety_req_not_tested": "Safety requirement without test",
        "safety_req_method_not_test": "Safety requirement: method is not test",
        "safety_req_without_hazard": "Safety requirement without hazard",
        "hazard_points_to_unknown_req": "Hazard cites an unknown requirement",
    },
    "pt": {
        "duplicate_req_rows": ("Linhas de requisito duplicadas", "Cada requisito tem exatamente uma linha."),
        "malformed_ids": ("IDs fora do padrão", "IDs seguem REQ-nnn ou REQ-nnn.n."),
        "derived_without_parent": ("Requisito derivado sem pai",
                                   "Um requisito derivado mantém o ID do pai como prefixo."),
        "missing_origin": ("Sem origem", "Fase 1: todo requisito tem origem (seção do DPR, item do regulamento ou usuário)."),
        "missing_planned_method": ("Sem método previsto",
                                   "Fase 1: o método de verificação é escolhido quando o requisito é escrito."),
        "unknown_method": ("Método desconhecido", "Os métodos são inspeção, análise, demonstração ou ensaio "
                                                   "(inspection, analysis, demonstration, test)."),
        "missing_allocation": ("Sem alocação", "Fase 2: todo requisito alocado a uma FUN, MOD ou INT."),
        "missing_design_item": ("Sem item de projeto",
                                "Fases 3-5: requisitos alocados a módulos construídos apontam para o item de projeto."),
        "missing_verification": ("Sem ensaio", "Fase 6: todo requisito tem ensaio, ou está 'not tested' com justificativa."),
        "not_tested_without_justification": ("Não ensaiado sem justificativa",
                                             "Requisito não ensaiado precisa de justificativa registrada (coluna notes)."),
        "missing_status": ("Sem situação", "Fase 6: a situação é pass, fail ou not-tested."),
        "critical_not_passed": ("Requisito crítico não aprovado",
                                "Todo requisito crítico precisa passar antes de fechar a Fase 6."),
        "references_to_undefined_ids": ("Referências a IDs não definidos",
                                        "Citado em algum lugar, mas definido em nenhum (heurística: definições são "
                                        "primeiras células de tabela, títulos, nomes de arquivo, primeira coluna de CSV)."),
        "orphan_tests": ("Ensaios órfãos", "Todo ensaio aponta de volta para um requisito da matriz."),
        "no_safety_reviewer": ("Sem revisor de segurança",
                               "Indique o revisor de segurança no edf.yaml, ou escreva 'self-review' e registre "
                               "essa escolha na DEC que habilitou o módulo."),
        "empty_hazard_log": ("Registro de perigos vazio",
                             "A análise de perigos vem antes dos requisitos de segurança (safety/hazard-log.csv)."),
        "level_below_table": ("Nível abaixo da tabela",
                              "Nível ausente ou menor que o da tabela S/E/C (item do regulamento é no mínimo L2). "
                              "Subir o nível acima da tabela é permitido."),
        "hazard_without_rating": ("Perigo sem S/E/C", "S, E e C devem estar entre 1 e 3."),
        "hazard_without_safety_goal": ("Perigo sem objetivo de segurança", "Todo perigo L1+ tem objetivo de segurança."),
        "hazard_without_safe_state": ("Perigo sem estado seguro", "Todo perigo L1+ tem estado seguro."),
        "hazard_without_requirements": ("Perigo sem requisitos",
                                        "Todo perigo L1+ é coberto por requisitos de segurança."),
        "hazard_without_tests": ("Perigo sem ensaios", "Todo perigo L1+ tem ensaios (incluindo injeção de falhas)."),
        "safety_req_not_tested": ("Requisito de segurança sem ensaio", "Todo requisito de segurança é verificado por ensaio."),
        "safety_req_method_not_test": ("Requisito de segurança sem 'test' no método",
                                       "Requisitos de segurança L2/L3 precisam de 'test' entre os métodos."),
        "safety_req_without_hazard": ("Requisito de segurança sem perigo",
                                      "Todo requisito de segurança rastreia de volta a um perigo."),
        "hazard_points_to_unknown_req": ("Perigo cita requisito inexistente",
                                         "Requisitos citados no registro de perigos precisam existir na matriz."),
    },
}

NOTES_PT = {
    "These checks find gaps; they never establish that a system is safe. "
    "A person (the safety reviewer in edf.yaml) signs off.":
        "Estas verificações encontram lacunas; nunca estabelecem que um sistema é seguro. "
        "Uma pessoa (o revisor de segurança do edf.yaml) dá o aval.",
}


def _pt(lang: str) -> bool:
    return (lang or "en").lower().startswith("pt")


def tr(text: str, lang: str) -> str:
    """Criterion or note in the report language (unknown texts stay as they are)."""
    if not _pt(lang):
        return text
    return CRITERIA_PT.get(text) or NOTES_PT.get(text) or text


def finding(check: str, why: str, lang: str) -> tuple[str, str]:
    """(title, why) of a finding in the report language."""
    if _pt(lang) and check in FINDINGS["pt"]:
        return FINDINGS["pt"][check]
    return FINDINGS["en"].get(check, check), why


def detail(text: str, lang: str) -> str:
    """Detail strings built by core with a pattern."""
    if not _pt(lang) or not text:
        return text
    text = re.sub(r"^nothing in (.+)$", r"nada em \1", text)
    text = re.sub(r"^expected (.+)$", r"esperado: \1", text)
    text = re.sub(r"^(\d+) (DEC|LL) files$", r"\1 arquivos \2", text)
    text = re.sub(r"\(recorded (\S+), table gives (\S+)\)", r"(registrado \1, tabela indica \2)", text)
    text = re.sub(r"\b[a-z]+(?:_[a-z]+)+\b",                       # check names, e.g. "missing_origin: REQ-003"
                  lambda m: FINDINGS["pt"].get(m.group(0), (m.group(0),))[0], text)
    return text.replace("(registrado none,", "(registrado nenhum,")
