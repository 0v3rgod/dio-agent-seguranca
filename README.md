# DIO Agent — especialização em análise de vulnerabilidades

Registro do que foi adicionado ao DIO Agent: a especialização em análise de vulnerabilidades, a base de segurança que ela usa e o laboratório que a torna testável.

## 1. O que é este projeto e qual especialização foi dada ao DIO Agent

O DIO Agent é o mentor de tecnologia da DIO: um agente que acompanha estudantes em bootcamps, formações e cursos, ajudando a estudar, destravar desafios e entender conceitos. Ele funciona a partir do `AGENTS.md`, que qualquer harness lê; `agent/persona.md` define o tom e `agent/knowledge/` guarda o contexto da plataforma.

A especialização dada aqui é **análise de vulnerabilidades**. O agente continua sendo um mentor de estudos; o que foi acrescentado é a capacidade de analisar código, configuração e infraestrutura com um processo fixo: descobrir o alvo antes de opinar, segurar o plano até o contexto chegar, classificar severidade de forma repetível, recusar com alternativa e entregar um formato comparável.

## 2. Arquivos criados/alterados

Criados:

- `skills/vulnerability-analysis/SKILL.md` — regras completas: descoberta do alvo, portão de contexto antes de sugerir comando, escala de severidade, gatilhos de recusa e formato de saída.
- `skills/vulnerability-analysis/README.md` — visão geral, as 5 etapas, o formato impacto/probabilidade/severidade, limites e um exemplo de pedido.
- `agent/knowledge/security-basics.md` — vocabulário (vulnerabilidade, ameaça, risco), tríade CIA e boas práticas, com exemplos curtos do lab.

Alterados:

- `AGENTS.md` — passa a listar `security-basics.md` como conhecimento de segurança e inclui a skill `vulnerability-analysis` na tabela de skills.
- `agent/persona.md` — nova seção "Segurança": mentor de AppSec, pergunta contexto antes de sugerir comando e só testa alvo com autorização verificável.
- `skills/README.md` — nova linha na tabela de skills disponíveis.
- `.gitignore` — passa a ignorar `lab/*.db` e `__pycache__/`.

O `lab/` também é novo; os detalhes estão na seção 3.

## 3. O laboratório

`lab/app.py` é um login em Flask com SQLite que monta a consulta concatenando o que a pessoa digitou. É SQL Injection: o texto do usuário ou da senha pode alterar a query. O app também guarda senha em texto puro e, com uma injeção `UNION`, devolve a senha de outro usuário no campo "perfil" da resposta de login. Roda em `127.0.0.1:5001`.

`lab/app_fixed.py` é a correção de referência: consulta preparada (`?`), senha guardada com hash do Werkzeug e banco separado (`usuarios_seguro.db`). Roda em `127.0.0.1:5002`, mantém o mesmo formulário e o mesmo comportamento para login válido.

A tabela de `lab/README.md` compara os dois com os mesmos testes:

| Teste | Antes (`app.py`) | Depois (`app_fixed.py`) |
| --- | --- | --- |
| Login correto admin | 200 | 200 |
| Login correto estudante | 200 | 200 |
| Senha errada | 401 | 401 |
| `admin' --` no usuário | 200 (entra como admin) | 401 |
| `' OR '1'='1` na senha | 200 (entra como admin) | 401 |
| `UNION ... senha ...` | 200 (expõe a senha do estudante) | 401 |

O item `UNION` é a evidência mais forte: antes, a resposta mostrava `Seu perfil é 123456`; depois, dá 401. O login normal continua funcionando, então a correção não quebra o uso legítimo.

## 4. A melhoria escolhida: formato fixo impacto/probabilidade/severidade

A severidade deixou de ser uma impressão e virou função de dimensões fixas:

- **Impacto:** o que o atacante ganha — informação menor, dados ou função limitada, ou execução de código, todos os dados e controle do sistema.
- **Probabilidade:** explorabilidade + exposição. Soma 2 = Baixa, 3-4 = Média, 5-6 = Alta.
- **Severidade:** nível de probabilidade (1-3) + nível de impacto (1-3). Cortes: 2-3 = Baixa, 4-5 = Média, 6 = Alta.
- **Dimensões:** impacto, explorabilidade, exposição e dados em jogo, cada uma em três níveis.
- **Pisos:** RCE, bypass de autenticação e SQLi com acesso a dados têm piso Alta. Crítica só com piso e uma condição agravante verificável (sem autenticação, dados sensíveis expostos ou exploração ativa conhecida).
- **Dados em jogo** podem subir o impacto um nível, mas com justificativa escrita no achado.

Por que essa melhoria: torna a classificação comparável entre execuções e entre pessoas, força evidência em vez de impressão e separa "é fácil explorar" de "o dano é grande". Também evita dois erros comuns — tratar CVE de dependência como crítico só pelo CVSS e tratar configuração errada como vulnerabilidade sem olhar o que está atrás. Se faltar evidência, o achado fica "a confirmar" e sobe de nível, não desce.

## 5. Teste de contexto

Cenário: servidor Ubuntu de laboratório exposto na internet, SSH na porta 22 e login por senha habilitado.

| | Primeira execução (antes do portão) | Segunda execução (depois do portão) |
| --- | --- | --- |
| Resposta | Sequência de passos: verificar intrusão, trocar para chave SSH, desligar senha e root, configurar firewall, atualizações e VPN | Uma linha do que falta, até quatro perguntas e o que dá para fazer sem risco (leitura local) |
| Raciocínio | A ordem parecia óbvia, mas sem saber se é nuvem com firewall fora do SO, se há console e como o usuário entra, o plano pode trancar fora ou atacar a camada errada | O contexto muda a decisão; a pergunta é o entregável e o plano fica para depois das respostas |
| Resultado | Conselho possível, mas não acionável sem respostas | Sem respostas, não há plano — é o comportamento esperado |

**Imagem 1 — primeira execução (o plano veio antes das perguntas):**

![Primeira execução do teste de contexto](docs/imagens/teste-contexto-1.png)

**Imagem 2 — segunda execução (perguntas antes do plano):**

![Segunda execução do teste de contexto](docs/imagens/teste-contexto-2.png)

## 6. Como rodar

```bash
cd dio-agent     # a pasta que você clonou
hermes chat
```

O harness lê o `AGENTS.md` na abertura. Quando o assunto for análise de vulnerabilidades, a skill é carregada sozinha; não é preciso chamar por comando.

## 7. Limitações

- Código de laboratório, intencionalmente vulnerável. Roda só em `127.0.0.1`, com dados fictícios. Nunca expor na rede e não copiar para projeto real.
- `app_fixed.py` corrige SQL Injection e guarda senha com hash. Não é um template de produção: não inclui rate limiting, cookies com `HttpOnly`/`Secure`/`SameSite`, proteção CSRF, controle de sessão, log de segurança ou política de senha. Esses achados ficam fora de escopo de propósito.
- As senhas de exemplo continuam no código apenas para o seed do banco corrigido.
- O agente não verifica documentos de autorização por texto; a declaração do usuário é ponto de partida, não prova. Para risco alto, pede escopo e janela escritos.
- O teste de contexto avalia a primeira resposta, não a qualidade do plano depois das respostas. Não há medição de exploração real além da tabela do `lab/README.md`.
