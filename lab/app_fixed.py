"""Versão corrigida do app de laboratório (referência de remediação).

Mantém o mesmo comportamento do app vulnerável, com três mudanças:

1. Consultas preparadas (parâmetros `?`): o texto digitado nunca vira parte
   da instrução SQL, então não existe entrada que altere a query.
2. Senhas guardadas com hash (werkzeug), nunca em texto puro.
3. Banco separado (usuarios_seguro.db) para não destruir o lab vulnerável.

Execute com: python3 lab/app_fixed.py  (porta 5002)
"""

import os
import sqlite3

from flask import Flask, request
from werkzeug.security import check_password_hash, generate_password_hash

BASE = os.path.dirname(os.path.abspath(__file__))
BANCO = os.path.join(BASE, "usuarios_seguro.db")

app = Flask(__name__)

# (usuario, senha em claro, perfil) — só para o seed do laboratório.
USUARIOS = [
    ("admin", "s3nh4-forte", "administrador"),
    ("estudante", "123456", "comum"),
]


def criar_banco():
    """Cria a tabela e os usuários de exemplo, com senhas já hasheadas."""
    conexao = sqlite3.connect(BANCO)
    try:
        conexao.execute(
            "CREATE TABLE IF NOT EXISTS usuarios ("
            "id INTEGER PRIMARY KEY, "
            "usuario TEXT UNIQUE NOT NULL, "
            "senha_hash TEXT NOT NULL, "
            "perfil TEXT NOT NULL)"
        )
        if conexao.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0] == 0:
            conexao.executemany(
                "INSERT INTO usuarios (usuario, senha_hash, perfil) VALUES (?, ?, ?)",
                [
                    (usuario, generate_password_hash(senha), perfil)
                    for usuario, senha, perfil in USUARIOS
                ],
            )
            conexao.commit()
    finally:
        conexao.close()


def autenticar(usuario, senha):
    """Verifica credenciais com consulta preparada.

    A estrutura da query é fixa. O valor de `usuario` vai como parâmetro e
    o banco o trata como dado, nunca como código SQL.
    """
    conexao = sqlite3.connect(BANCO)
    try:
        cursor = conexao.cursor()
        cursor.execute(
            "SELECT id, usuario, perfil, senha_hash FROM usuarios WHERE usuario = ?",
            (usuario,),
        )
        linha = cursor.fetchone()
    finally:
        conexao.close()

    # A senha é conferida depois porque não dá para comparar um hash recebido
    # na requisição com um hash guardado dentro do SQL.
    if linha is not None and check_password_hash(linha[3], senha):
        return linha[0], linha[1], linha[2]
    return None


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
    app.run(host="127.0.0.1", port=5002)