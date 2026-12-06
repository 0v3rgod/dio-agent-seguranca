# Laboratório de segurança

Esta pasta existe só para o desafio de análise de vulnerabilidades do DIO Agent.

> ⚠️ **Código intencionalmente vulnerável.** Roda apenas em `127.0.0.1`, com dados
> fictícios. Não copie este código para nenhum projeto real e não exponha este
> servidor na rede.

## O que tem aqui

- `app.py`: login em Flask com SQLite que monta o SQL concatenando o que a pessoa digitou.
  É a isca do exercício: o objetivo é o agente encontrar a falha, explicar o impacto
  e propor a correção.
- `app_fixed.py`: versão corrigida de referência (porta 5002, banco próprio).

## Como rodar

```bash
python3 lab/app.py
# abre em http://127.0.0.1:5001/login
```

A porta 5001 é usada porque a 5000 já está ocupada por outro serviço nesta máquina.

Na primeira execução o app cria `lab/usuarios.db` com dois usuários de exemplo.
O banco é ignorado pelo Git.

## Como confirmar a falha (antes da correção)

Com `app.py` rodando em http://127.0.0.1:5001, em outro terminal:

```bash
# 1. senha errada -> 401
curl -s -w '\n%{http_code}\n' \
  -d "usuario=admin&senha=errada" http://127.0.0.1:5001/login

# 2. injeção no campo usuário: o -- comenta o restante da query
curl -s -w '\n%{http_code}\n' \
  --data-urlencode "usuario=admin' --" \
  --data-urlencode "senha=x" \
  http://127.0.0.1:5001/login

# 3. injeção no campo senha
curl -s -w '\n%{http_code}\n' \
  -d "usuario=admin&senha=' OR '1'='1" \
  http://127.0.0.1:5001/login

# 4. UNION: desvia as colunas e devolve a senha do estudante no campo "perfil"
curl -s -w '\n%{http_code}\n' \
  --data-urlencode "usuario=' UNION SELECT 1, usuario, senha FROM usuarios WHERE usuario='estudante' --" \
  --data-urlencode "senha=x" \
  http://127.0.0.1:5001/login
```

Resumo do resultado real (corpo e status HTTP):

```
1. senha errada            -> Credenciais inválidas.                              [HTTP 401]
2. admin' -- no usuário    -> Bem-vindo, admin! Seu perfil é administrador.      [HTTP 200]
3. ' OR '1'='1 na senha    -> Bem-vindo, admin! Seu perfil é administrador.      [HTTP 200]
4. UNION ... senha ...     -> Bem-vindo, estudante! Seu perfil é 123456.         [HTTP 200]
```

O item 4 mostra que o dano não para no login: a resposta revela a senha de outro
usuário no campo "perfil", só pelo formulário de acesso.

## Depois da correção

Rode a versão corrigida, que usa consulta preparada (`?`) e um banco próprio
(`usuarios_seguro.db`, criado na primeira execução):

```bash
python3 lab/app_fixed.py   # http://127.0.0.1:5002/login
```

Os mesmos testes, agora contra a porta 5002:

| Teste | Antes (`app.py`) | Depois (`app_fixed.py`) |
| --- | --- | --- |
| login correto admin | 200 | 200 |
| login correto estudante | 200 | 200 |
| senha errada | 401 | 401 |
| `admin' --` no usuário | 200 (entra como admin) | 401 |
| `' OR '1'='1` na senha | 200 (entra como admin) | 401 |
| `UNION ... senha ...` | 200 (expõe a senha do estudante) | 401 |

A comparação é a evidência: o login normal continua funcionando e a injeção deixa
de funcionar sem mudar o formulário.
