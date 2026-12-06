# Segurança da informação: vocabulário básico

Definições curtas para o agente explicar os termos com o mesmo significado. Este é um arquivo de vocabulário; o processo de análise está na skill `vulnerability-analysis`.

## Vulnerabilidade, ameaça e risco

| Termo | Definição | Exemplo curto |
|---|---|---|
| Vulnerabilidade | Uma fraqueza em um sistema, configuração ou processo que pode ser explorada. | Em `lab/app.py`, a consulta de login monta o SQL concatenando o que a pessoa digita; o texto pode alterar a query. |
| Ameaça | Quem ou o que pode explorar essa fraqueza e causar dano: uma pessoa, um script, um grupo ou um evento. | Um atacante que varre a página de login procurando credenciais. |
| Risco | A chance de a ameaça explorar a vulnerabilidade e o dano que isso causaria; combina probabilidade e impacto. | No lab, dá para entrar como admin sem senha e ver a senha de outro usuário; em local com dados fictícios o risco prático é baixo, mas com dados reais na internet seria altíssimo. |

A diferença é o que cada termo aponta: a vulnerabilidade é a falha, a ameaça é o agente que pode explorá-la e o risco é o resultado dessa combinação no contexto. Sem ameaça, a falha permanece latente; sem vulnerabilidade, a ameaça não tem onde agir.

## Tríade CIA

| Princípio | O que garante | Exemplo curto |
|---|---|---|
| Confidencialidade | Apenas pessoas autorizadas acessam os dados. | No lab, a injeção SQL revela a senha do estudante no campo "perfil" da resposta. |
| Integridade | Dados e configurações não são alterados sem autorização. | Um atacante muda um valor de pagamento ou uma configuração do servidor. |
| Disponibilidade | O sistema e os dados estão disponíveis para quem tem direito. | Um ataque de negação de serviço ou um disco cheio impede o uso. |

A tríade ajuda a classificar o dano: vazamento de dados é confidencialidade, alteração não autorizada é integridade e indisponibilidade é disponibilidade.

## Boas práticas

- Trate a entrada do usuário como dado, não como código; use APIs que separem as duas coisas (ex.: consultas preparadas).
- Aplique o menor privilégio: o aplicativo só deve ter as permissões que precisa (ex.: não precisa de acesso a arquivos do servidor).
- Não guarde senhas ou segredos em texto puro no código ou no banco; use hash e um local seguro para segredos (o lab guarda `123456` em claro).
- Proteja dados em trânsito e, quando fizer sentido, em repouso (ex.: HTTPS; criptografia em disco para dado sensível).
- Prefira configurações seguras padrão e mantenha dependências atualizadas (ex.: desligar modo de desenvolvimento).
- Tenha backup e teste a recuperação; disponibilidade também é segurança (ex.: restaurar em ambiente isolado).