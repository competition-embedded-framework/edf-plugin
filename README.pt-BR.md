# Plugin EDF — o framework de projeto de sistemas embarcados para assistentes de IA

[English](README.md) · **Português**

Skills, modelos de artefatos e perfis de competição que permitem a um assistente de IA (Claude ou
qualquer ferramenta que leia Agent Skills) conduzir uma equipe universitária pelo
[framework de projeto](https://github.com/competition-embedded-framework/embedded-design-framework)
para a eletrônica de baixa tensão de veículos de competição: **Baja SAE, Fórmula SAE / Formula
Student, drones, foguetes, robôs ou qualquer outra categoria**.

> **Situação:** v0.1, rascunho. Construído a partir do Capítulo 5 do TCC (Poli-USP, 2026). Os
> documentos do framework serão finais depois da aprovação do trabalho.

## O que ele faz

O assistente vira um facilitador do processo, sem substituir o julgamento da equipe:

- conduz cada uma das **sete fases**, passo a passo (pré-requisitos → arquitetura → hardware e
  firmware → software e IHM → alimentação → validação → documentação);
- escreve os artefatos **como arquivos no repositório da equipe** (DPR, DAT, BOM, DVP&R, DEC, NC,
  LL…), porque a próxima equipe herda arquivos, e não uma conversa;
- prepara as **revisões de fase** e as **auditorias de rastreabilidade** (requisito sem ensaio,
  ensaio órfão, identificador reutilizado), deixando a decisão para um revisor humano;
- se adapta à categoria por **perfis**, que são abertos: se a sua categoria não estiver lá, a skill
  `edf-profile` monta um perfil junto com a equipe.

Ele é propositalmente rigoroso com as fontes: não inventa item de regulamento, cláusula de norma nem
valor medido. Estimativas ficam marcadas como preliminares, com condição de revisão.

## Conteúdo

| Caminho | O que é |
|---|---|
| `skills/edf-start` | Ponto de entrada: iniciar ou retomar um projeto e regras gerais ([base do framework](skills/edf-start/references/framework-base.md)) |
| `skills/edf-phase1-prerequisites` … `edf-phase7-documentation` | Uma skill por fase, com métodos e listas de verificação |
| `skills/edf-phase-review` | Revisão do critério de transição e auditoria da rastreabilidade |
| `skills/edf-profile` | Cria ou adapta o perfil de qualquer categoria |
| `skills/edf-safety` | Módulo de segurança opcional, para sistemas críticos |
| `templates/` | Estrutura do projeto, documentos das fases, registros (DEC, NC, LL, TST), ata de revisão, matriz de rastreabilidade e segurança (lista de perigos, FMEA, resumo de segurança) |
| `mcp-server/` | [Servidor MCP e linha de comando](mcp-server/README.md) com verificações determinísticas: auditoria da rastreabilidade, critério de transição, próximo identificador livre, cobertura, auditoria de segurança |
| `profiles/` | Exemplos: [Baja SAE](profiles/baja-sae.yaml), [Fórmula SAE](profiles/formula-sae.yaml), [drones](profiles/drone-uav.yaml), [foguetemodelismo](profiles/rocketry.yaml) e o [modelo](profiles/_template.yaml) para qualquer outra |

## Instalação

**Claude Code**

```
/plugin marketplace add competition-embedded-framework/edf-plugin
/plugin install edf@competition-embedded-framework
```

Depois, no repositório da equipe: *"Vamos começar o projeto de eletrônica com o EDF"*.

O plugin também registra o **servidor MCP `edf`**, com as verificações determinísticas. Ele precisa
de Python 3.10 ou mais novo e de `pip install "mcp>=1.2,<3" pyyaml`; sem isso as skills continuam
funcionando e as verificações são feitas à mão. Detalhes e configuração para outros clientes MCP em
[mcp-server/README.md](mcp-server/README.md).

**Apps do Claude (claude.ai, desktop)**: compacte cada pasta de `skills/` em um .zip e envie em
Configurações → Capacidades → Skills. Mantenha `templates/` e `profiles/` nos arquivos do projeto
ou no repositório.

**Outros assistentes**: as skills seguem o formato aberto Agent Skills (`SKILL.md` com nome e
descrição), que vários assistentes de programação leem. Onde isso não for suportado, passe ao
assistente como contexto o `skills/edf-start/references/framework-base.md` e o `SKILL.md` da fase em
que estiver.

As skills estão em inglês para servir a equipes de qualquer país; o assistente responde no idioma de
quem pergunta.

## Escopo

**Framework base:** eletrônica de baixa tensão: instrumentação, aquisição e registro de dados,
telemetria, interfaces com o piloto e com a equipe de apoio e a alimentação desses sistemas.

**Módulo de segurança opcional** (`skills/edf-safety`): inclui no escopo os sistemas de baixa
tensão críticos para a segurança: controladora de voo e failsafes, armamento e acionamento da
recuperação de foguetes, ignição, parada de emergência, circuito de desligamento. Ele acrescenta às
mesmas sete fases a análise de perigos, os níveis de integridade L1 a L3, o estado seguro, a
independência, uma verificação mais rigorosa e um **revisor de segurança independente obrigatório**.
É inspirado na ISO 26262 e na IEC 61508, mas não é conformidade com elas, não foi avaliado no TCC, e
o regulamento da categoria sempre prevalece. A IA organiza a análise; **quem assina a segurança é uma
pessoa**.

A tração de alta tensão fica fora em qualquer caso.

## Próximos passos

1. ~~Skills, modelos e perfis~~ (v0.1) e ~~módulo de segurança~~ (v0.2)
2. ~~**Servidor MCP** com verificações determinísticas~~ (v0.3), que também roda pela linha de
   comando, em integração contínua
3. **Busca opcional no material da própria equipe** (regulamentos, folhas de dados, ciclos
   anteriores) como ferramenta do MCP
4. Validação com uma equipe de outra categoria

## Aplicação de referência

O framework foi aplicado de ponta a ponta ao sistema de aquisição de dados e telemetria CAN da
Equipe Poli Baja: [baja-can-telemetry](https://github.com/competition-embedded-framework/baja-can-telemetry).

## Autores e licença

Calebe Mignella Gutirrez ([CalebeMG](https://github.com/CalebeMG)) e Rodrigo Massao Tibana
([massaotibana](https://github.com/massaotibana)). Orientador: Prof. Dr. Renato Machado Monaro.

[CC BY 4.0](LICENSE): use e adapte para a sua equipe, só dê o crédito aos autores.
