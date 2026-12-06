# Guia de uso para a equipe

[English](USAGE.md) · **Português**

Como usar o plugin EDF no dia a dia do projeto. Para instalar, veja o [README](../README.pt-BR.md#instalação).

## A ideia em uma frase

Você conversa normalmente com o assistente e ele escolhe sozinho a parte do framework que serve
para o assunto. Tudo o que ele produz vira **arquivo no repositório da equipe**, não fica só na
conversa, para que a próxima equipe herde o projeto.

## 1. Abra a pasta do projeto

No **Cowork** (app desktop do Claude) ou no **Claude Code**, comece pela pasta do repositório da
equipe, o clone do GitHub. É nela que o assistente lê e escreve os documentos.

No **kit de Projeto** (plano grátis) o assistente não vê a pasta: cole ou envie os arquivos que ele
pedir e salve no repositório o que ele devolver.

## 2. Primeira vez: comece o projeto

> *"Quero começar o projeto de eletrônica do nosso Baja usando o EDF."*

Se você não conhece o framework, o assistente primeiro explica em poucas linhas (para que serve,
as sete fases, os arquivos que ele cria, quem aprova) e pergunta se você quer mais detalhes.
Depois faz uma rodada curta de perguntas:

1. Categoria, competição e **o regulamento em vigor** (envie o PDF: o assistente lê o documento de
   vocês em vez de citar itens de memória)
2. O objetivo do sistema em uma frase (por exemplo, "aquisição de dados e telemetria do carro")
3. Quantas pessoas trabalham na eletrônica, até quando, e quem de fora pode revisar
4. O que existe de ciclos anteriores (documentos, placas, código, dados, lições)
5. O prazo do ciclo
6. Se a equipe vai projetar algum sistema **crítico de segurança**, e quem pode revisá-lo

Depois ele monta a estrutura no repositório:

- `edf.yaml`: o estado do projeto, o primeiro arquivo que um membro novo lê
- `edf/profile.yaml`: o perfil da categoria (Baja SAE, Fórmula SAE, drones, foguetes ou um novo)
- as pastas das sete fases, `records/`, `reviews/` e `trace/traceability.csv`
- `DEC-001`: o registro do que foi adaptado ao tamanho e ao prazo da equipe

## 3. No dia a dia: peça o que precisa

| Você diz | O que acontece |
|---|---|
| "Em que pé está o projeto?" | Lê o `edf.yaml` e mostra fase atual, pendências e próximo passo |
| "Sou novo na equipe, por onde começo?" | Resume o projeto a partir dos documentos e indica o que ler |
| "Vamos levantar os requisitos da telemetria" | Conduz a Fase 1 com os métodos do framework e preenche o DPR |
| "Compara CAN e RS-485 para o nosso carro" | Faz a análise da Fase 2 e registra a escolha em um DEC |
| "Escolhemos o ESP32 em vez do STM32, registra isso" | Cria o próximo DEC com o número certo |
| "Monta o roteiro de bring-up da placa do painel" | Prepara o log de bring-up da Fase 3 |
| "O sensor de rotação falhou no teste" | Abre uma NC e liga a falha ao requisito |
| "Calcula o fusível e a bitola do chicote do painel" | Faz o memorial de cálculo da Fase 5 |
| "Planeja os ensaios de validação" | Monta o DVP&R da Fase 6 a partir dos requisitos |
| "O que falta para fechar a fase?" | Roda as verificações e lista o que está faltando |
| "Audita a rastreabilidade" | Lista, por identificador, os requisitos sem origem, projeto ou ensaio |
| "Mostra a situação do projeto" | Gera o relatório visual (abaixo) |
| "Já temos os requisitos numa planilha" (anexe o .xlsx ou .csv) | Mostra como vai importar (qual coluna vai para onde, o que fica de fora) e só grava na matriz depois que a equipe concorda |
| "Me dá a matriz em Excel" | Gera `reports/traceability.xlsx` com as lacunas em vermelho |
| "Algo não está funcionando" | Roda o diagnóstico (`doctor`) e explica o que falta |

Quanto mais concreto o pedido (valores medidos, trecho do regulamento, foto do esquema), melhor o
resultado. Quando um valor vier do regulamento ou de uma norma, mande o documento: o assistente não
inventa itens de regra nem valores medidos e marca como *preliminar* o que for estimativa.

## 4. Fechar uma fase

> *"Vamos fechar a Fase 2."*

O assistente confere os critérios de transição e prepara o registro de revisão em `reviews/`.
**Quem aprova é uma pessoa da equipe**, de preferência alguém que não escreveu os documentos da fase
(outro membro, o orientador); se não der, os próprios autores revisam e o registro diz
*autorrevisão*. O resultado é um de três: aprovada, aprovada com pendências, não aprovada.
O plugin aponta o que falta; ele nunca aprova.

## Vendo o projeto

Depois de cada etapa, o assistente termina com um resumo visual curto no chat (as sete fases como
✅ 🔶 ⬜, o que mudou) e desenha diagramas, como o da arquitetura, na própria conversa.

Quando você pede a situação, no fim de cada sessão e em toda revisão de fase, ele também gera o
**`reports/edf-status.html`**: linha do tempo das fases, indicadores (requisitos verificados,
críticos, NCs abertas, decisões), o que falta na fase atual e a matriz de rastreabilidade com cada
lacuna em vermelho. Abre em qualquer navegador; **Ctrl+P → Salvar como PDF** gera o PDF para o
orientador ou a reunião da equipe. O relatório é montado por código a partir dos arquivos, então
mostra sempre a situação real.

O relatório também mostra a **evolução**: cada geração guarda um ponto por dia em
`reports/history.json` (requisitos, % verificados, lacunas, NCs). Faça commit desse arquivo para o
gráfico crescer ao longo da temporada.

**Planilhas.** A matriz oficial é o `trace/traceability.csv`. Se a equipe já tem os requisitos numa
planilha (Excel, Google Sheets → *Arquivo → Fazer download → .xlsx*), o assistente importa, aceitando
nomes de coluna em português ou inglês. Para mostrar a matriz a quem prefere Excel, ele exporta uma
cópia com as lacunas em vermelho; mudanças feitas na cópia voltam pela importação.

**Verificação automática no GitHub.** Copie
[`templates/ci/edf-check.yml`](../templates/ci/edf-check.yml) para `.github/workflows/` do
repositório da equipe. A cada push, a página da execução (aba *Actions*) mostra as lacunas e o
critério da fase atual, e o relatório e a planilha ficam anexados para download. Não bloqueia nada,
a menos que a equipe acrescente `--strict`.

## 5. Salve no GitHub

O que o assistente cria são arquivos comuns (Markdown e CSV). Revise, faça commit e push. Na
próxima temporada, quem entrar abre a mesma pasta e pergunta *"em que pé está o projeto?"*.

## Sistemas críticos de segurança

Controle de voo, ignição, acionamento de recuperação, parada de emergência, circuito de
desligamento: esses sistemas só entram no projeto com o **módulo de segurança** ligado. Ele
acrescenta análise de perigos e ensaios mais rigorosos e pede que a equipe indique um **revisor de
segurança** (recomendado: alguém qualificado que não projetou o sistema; se não houver, uma
autorrevisão registrada em um DEC). Sem o módulo, o assistente documenta apenas as interfaces
deles. Tração de alta tensão fica sempre fora. O assistente nunca declara um sistema
seguro.

## Regras para a equipe

- **O assistente ajuda a escrever e a verificar; as decisões de engenharia são da equipe.**
  Componentes, limites e o resultado de um ensaio são decididos por pessoas.
- **"A IA disse que está certo" não é revisão.** A revisão de fase é sempre de uma pessoa que não é
  autora.
- **Pedir para ele decidir gera uma proposta.** Se você disser "decide você", a DEC sai como
  *proposta* (proposta pelo assistente, aprovação pendente) e aparece como pendência até alguém da
  equipe aprovar, mudar ou substituir.
- **Os números dele vão para o ensaio.** Valores que o assistente calcula numa revisão de projeto
  são preliminares; cada correção vem com um ensaio de bancada planejado.
- **Nada fica só na conversa.** Se uma decisão foi tomada no chat, peça para registrar em um DEC.
- **Identificadores nunca mudam nem são reaproveitados.** O número de um item apagado nunca vai
  para outro.
- **Perfis marcados "a confirmar"** precisam ser conferidos no regulamento atual antes do uso.

## Problemas comuns

| Sintoma | O que fazer |
|---|---|
| O assistente não usa o framework | Diga "usando o EDF" no pedido, ou confira se o plugin está instalado e ativo |
| "Não tenho as ferramentas edf" / sem relatório | O servidor MCP não subiu: conecte o **edf** na aba *Connectors* do plugin e confira se há Python 3.10 ou mais novo (não precisa de pacotes). Enquanto isso, onde o assistente roda comandos (Cowork, Claude Code), ele usa a linha de comando do plugin para as verificações e o relatório; nos outros, conta à mão |
| Algo não funciona e não sei por quê | Peça "roda o diagnóstico do EDF" e cole o resultado se for pedir ajuda: ele mostra o Python, se as ferramentas carregaram e onde está o `edf.yaml` |
| Ele numerou um DEC ou REQ repetido | Peça para conferir com `next_id`, ou informe o maior número existente |
| A conversa ficou longa e ele "esqueceu" coisas | Peça o resumo do estado, salve no `edf.yaml` e comece uma conversa nova |
