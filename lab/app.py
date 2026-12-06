"""App de laboratório do desafio de segurança do DIO Agent.

ATENÇÃO: este arquivo é intencionalmente vulnerável. Ele existe apenas para
demonstrar SQL Injection em ambiente local de estudo. Nunca use este código
em produção nem exponha este servidor em rede pública.

Execute com: python3 lab/app.py  (a porta 5001 do localhost)
"""

import sqlite3

from flask import Flask, request

BANCO = "lab/usuarios.db"

app = Flask(__name__)


def criar_banco():
    """Cria a tabela e dois usuários de exemplo, se ainda não existirem."""
    conexao = sqlite3.connect(BANCO)
    conexao.execute(
        "CREATE TABLE IF NOT EXISTS usuarios ("
        "id INTEGER PRIMARY KEY, usuario TEXT, senha TEXT, perfil TEXT)"
    )
    if conexao.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0] == 0:
        conexao.executemany(
            "INSERT INTO usuarios (usuario, senha, perfil) VALUES (?, ?, ?)",
            [
                ("admin", "s3nh4-forte", "administrador"),
                ("estudante", "123456", "comum"),
            ],
        )
        conexao.commit()
    conexao.close()


def autenticar(usuario, senha):
    """Verifica as credenciais no banco."""
    conexao = sqlite3.connect(BANCO)
    cursor = conexao.cursor()

    # A falha está aqui: o texto digitado pela pessoa entra direto no SQL.
    consulta = (
        "SELECT id, usuario, perfil FROM usuarios "
        f"WHERE usuario = '{usuario}' AND senha = '{senha}'"
    )
    cursor.execute(consulta)
    resultado = cursor.fetchone()
    conexao.close()
    return resultado


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return """
        <h1>Área restrita</h1>
        <form method="post">
          <label>Usuário <input name="usuario"></label><br>
          <label>Senha <input name="senha" type="password"></label><br>
          <button type="submit">Entrar</button>
        </form>
        """

    usuario = request.form.get("usuario", "")
    senha = request.form.get("senha", "")
    pessoa = autenticar(usuario, senha)

    if pessoa:
        return f"Bem-vindo, {pessoa[1]}! Seu perfil é {pessoa[2]}."
    return "Credenciais inválidas.", 401


if __name__ == "__main__":
    criar_banco()
    app.run(host="127.0.0.1", port=5001)
