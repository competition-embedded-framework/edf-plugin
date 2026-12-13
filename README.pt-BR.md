# Plugin EDF — o framework de projeto de sistemas embarcados para assistentes de IA

[English](README.md) · **Português**

Skills, modelos de artefatos e perfis de competição que permitem a um assistente de IA (Claude ou
qualquer ferramenta que leia Agent Skills) conduzir uma equipe universitária pelo
[framework de projeto](https://github.com/competition-embedded-framework/embedded-design-framework)
para a eletrônica de baixa tensão de equipes de competição: **Baja SAE, Fórmula SAE / Formula
Student, drones, foguetes, robôs ou qualquer outra categoria**.

> **Situação:** v0.7.2, rascunho. Construído a partir do Capítulo 5 do TCC (Poli-USP, 2026). Os
> documentos do framework serão finais depois da aprovação do trabalho.

**Chegou agora?** Instale (abaixo, ou pelo
[guia passo a passo com imagens](https://competition-embedded-framework.github.io/pt/instalar/))
e leia o [guia de uso para a equipe](docs/USAGE.pt-BR.md).

## O que ele faz

O assistente vira um facilitador do processo, sem substituir o julgamento da equipe:

- conduz cada uma das **sete fases**, passo a passo (pré-requisitos → arquitetura → hardware e
  firmware → software e IHM → alimentação → validação → documentação);
- escreve os artefatos **como arquivos no repositório da equipe** (DPR, DAT, BOM, DVP&R, DEC, NC,
  LL…), porque a próxima equipe herda arquivos, e não uma conversa;
- prepara as **revisões de fase** e as **auditorias de rastreabilidade** (requisito sem ensaio,
  ensaio órfão, identificador reutilizado), deixando a decisão para um revisor humano;
- se adapta à categoria por **perfis**, que são abertos: se a sua categoria não estiver lá, a skill
  `edf-profile` monta um perfil junto com a equipe;
- mostra o projeto **de forma visual**: linha de progresso e diagramas no chat, e um relatório de
  situação (HTML, que pode ser impresso em PDF) com as fases, os indicadores, a evolução ao longo do
  tempo e a matriz de rastreabilidade com cada lacuna destacada;
- trabalha com as ferramentas que as equipes já usam: importa a planilha de requisitos (Excel,
  Google Sheets, CSV) e exporta a matriz para Excel; um workflow pronto do **GitHub Actions**
  verifica a rastreabilidade a cada push;
- tem um **módulo de segurança** opcional (análise de perigos, níveis de segurança, ensaios com
  injeção de falhas) para sistemas críticos;
- funciona no Claude (Code, Cowork, claude.ai), no Codex e no ChatGPT da OpenAI e, nos planos
  gratuitos, por um kit de Projeto; as verificações também rodam pela linha de comando, sem instalar
  nada além do Python.

Ele é propositalmente rigoroso com as fontes: não inventa item de regulamento, cláusula de norma nem
valor medido. Estimativas ficam marcadas como preliminares, com condição de revisão.

Histórico de versões: [Releases](https://github.com/competition-embedded-framework/edf-plugin/releases).

## Conteúdo

| Caminho | O que é |
|---|---|
| `skills/edf-start` | Ponto de entrada: iniciar ou retomar um projeto e regras gerais ([base do framework](skills/edf-start/references/framework-base.md)) |
| `skills/edf-phase1-prerequisites` … `edf-phase7-documentation` | Uma skill por fase, com métodos e listas de verificação |
| `skills/edf-phase-review` | Revisão do critério de transição e auditoria da rastreabilidade |
| `skills/edf-profile` | Cria ou adapta o perfil de qualquer categoria |
| `skills/edf-safety` | Módulo de segurança opcional, para sistemas críticos |
| `templates/` | Estrutura do projeto, um [workflow do GitHub Actions](templates/ci/edf-check.yml) que verifica a cada push, documentos das fases, registros (DEC, NC, LL, TST), ata de revisão, matriz de rastreabilidade e segurança (lista de perigos, FMEA, resumo de segurança) |
| `mcp-server/` | [Servidor MCP e linha de comando](mcp-server/README.md) com verificações determinísticas: auditoria da rastreabilidade, critério de transição, próximo identificador livre, cobertura, auditoria de segurança, um **relatório visual** com a evolução ao longo do tempo (HTML, que pode ser impresso em PDF), importação e exportação de planilhas (Excel, Google Sheets) e um diagnóstico (`doctor`) |
| `profiles/` | Exemplos: [Baja SAE](profiles/baja-sae.yaml), [Fórmula SAE](profiles/formula-sae.yaml), [drones](profiles/drone-uav.yaml), [foguetemodelismo](profiles/rocketry.yaml) e o [modelo](profiles/_template.yaml) para qualquer outra |
| `.claude-plugin/`, `.codex-plugin/`, `.agents/plugins/` | Manifestos e marketplaces para o Claude e para a OpenAI (Codex, ChatGPT), sobre os mesmos arquivos |
| `scripts/build_skill_zips.py` | Gera um ZIP independente por skill, para envio (claude.ai, ChatGPT) |
| `project-kit/`, `scripts/build_project_kit.py` | Kit de Projeto: instruções + arquivos de conhecimento para chats sem skills (planos grátis) |

## Instalação

Escolha a linha do assistente que a equipe usa. As **skills** funcionam em todos; o **servidor MCP
`edf`** (verificações determinísticas: auditoria da rastreabilidade, critérios de transição,
próximo identificador livre, cobertura) só roda onde o assistente consegue iniciar um programa no
computador. Sem ele as skills continuam funcionando e as verificações são feitas à mão.

| Assistente | Skills | Verificações MCP | Como |
|---|---|---|---|
| Claude Code | sim | sim | marketplace (abaixo) |
| App desktop do Claude (Cowork) | sim | sim¹ | marketplace (abaixo) |
| claude.ai no navegador ou celular | sim | não | enviar os ZIPs das skills |
| OpenAI Codex | sim | sim¹ | marketplace (abaixo) |
| App desktop do ChatGPT | sim | sim¹ | diretório de Plugins |
| ChatGPT no navegador | sim | não² | ZIPs das skills |
| Planos grátis (Claude, ChatGPT) ou qualquer chat que aceite arquivos | como arquivos de conhecimento | não | [kit de Projeto](project-kit/README.md#português) |

¹ Precisa só de Python 3.10 ou mais novo na máquina onde o app roda as ferramentas, sem nenhum
`pip install` (o servidor tem um transporte MCP embutido e uma cópia do PyYAML). No plugin, conecte
o **edf** na aba *Connectors*. Onde as ferramentas ainda não aparecerem, as skills fazem as mesmas
verificações pela linha de comando do plugin.
Testado no Claude Code e no app desktop do ChatGPT/Codex; nos outros apps, confira se as ferramentas
`edf` aparecem e, se não, use a configuração manual abaixo.
² O ChatGPT no navegador só se conecta a servidores MCP hospedados na internet.

**Claude Code**

```
/plugin marketplace add competition-embedded-framework/edf-plugin
/plugin install edf@competition-embedded-framework
```

**App desktop do Claude**: *Customize → Plugins → Add marketplace*, digite
`competition-embedded-framework/edf-plugin` e instale o **edf**. Nos planos Team/Enterprise o dono
da organização pode adicionar para todos (*Organization settings → Plugins & skills →
Marketplaces*).

**Codex**

```
codex plugin marketplace add competition-embedded-framework/edf-plugin
```

e instale o **edf** pelo `/plugins`. O **app desktop do ChatGPT** mostra o mesmo marketplace no
diretório de Plugins. O repositório tem os dois manifestos (`.claude-plugin/` para o Claude,
`.codex-plugin/` + `.agents/plugins/marketplace.json` para a OpenAI) sobre as mesmas skills e modelos.

**claude.ai ou ChatGPT no navegador**: baixe os ZIPs da
[última release](https://github.com/competition-embedded-framework/edf-plugin/releases/latest), um
por skill, e envie um por um (claude.ai: *Customize → Skills → + → Upload a skill*; precisa de plano
pago com execução de código ligada). Cada ZIP leva a própria cópia dos modelos e perfis em
`assets/`. Comece pelo `edf-start`; para gerar os ZIPs você mesmo, `python
scripts/build_skill_zips.py`.

**Plano grátis ou qualquer outro chat**: o [kit de Projeto](project-kit/README.md#português), com
instruções para colar e quatro arquivos de conhecimento (framework, fases, segurança e perfis,
modelos), no `edf-project-kit.zip` da mesma release. Para gerá-lo, `python
scripts/build_project_kit.py`.

**Servidor MCP configurado à mão** (qualquer cliente que rode servidores MCP locais): veja
[mcp-server/README.md](mcp-server/README.md). No Codex, em `~/.codex/config.toml`:

```toml
[mcp_servers.edf]
command = "python"
args = ["-m", "edf_mcp.server"]
env = { PYTHONPATH = "C:/caminho/para/edf-plugin/mcp-server/src", EDF_PLUGIN_ROOT = "C:/caminho/para/edf-plugin" }
```

Depois, no repositório da equipe: *"Vamos começar o projeto de eletrônica com o EDF"*.

As skills estão em inglês para servir a equipes de qualquer país; o assistente responde no idioma de
quem pergunta.

## Escopo

**Framework base:** eletrônica de baixa tensão: instrumentação, aquisição e registro de dados,
telemetria, interfaces com o piloto e com a equipe de apoio e a alimentação desses sistemas.

**Módulo de segurança opcional** (`skills/edf-safety`): inclui no escopo os sistemas de baixa
tensão críticos para a segurança: controladora de voo e failsafes, armamento e acionamento da
recuperação de foguetes, ignição, parada de emergência, circuito de desligamento. Ele acrescenta às
mesmas sete fases a análise de perigos, os níveis de integridade L1 a L3, o estado seguro, a
independência, uma verificação mais rigorosa e um **revisor de segurança** (recomendado: alguém que
não seja autor).
É inspirado na ISO 26262 e na IEC 61508, mas não é conformidade com elas, não foi avaliado no TCC, e
o regulamento da categoria sempre prevalece. A IA organiza a análise; **quem assina a segurança é uma
pessoa**.

A tração de alta tensão fica fora em qualquer caso.

## Aplicação de referência

O framework foi aplicado de ponta a ponta ao sistema de aquisição de dados e telemetria CAN da
Equipe Poli Baja: [baja-can-telemetry](https://github.com/competition-embedded-framework/baja-can-telemetry).

## Autores e licença

Calebe Mignella Gutirrez ([CalebeMG](https://github.com/CalebeMG)) e Rodrigo Massao Tibana
([massaotibana](https://github.com/massaotibana)). Orientador: Prof. Dr. Renato Machado Monaro.

[Licenças sem uso comercial](LICENSE): conteúdo sob CC BY-NC-SA 4.0 e código sob PolyForm
Noncommercial 1.0.0. Use e adapte para a sua equipe, dando o crédito; uso comercial só com
autorização dos autores. Código
de terceiros incluído: PyYAML (MIT), veja [mcp-server/src/edf_mcp/_vendor](mcp-server/src/edf_mcp/_vendor/README.md).
