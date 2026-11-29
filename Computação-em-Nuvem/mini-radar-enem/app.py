from flask import Flask, jsonify
import os

app = Flask(__name__)


@app.route("/")
def home():
    return jsonify({
        "projeto": "Radar ENEM",
        "disciplina": "Computacao em Nuvem",
        "status": "online"
    })


@app.route("/health")
def health():
    return jsonify({"status": "healthy"})


@app.route("/aluno/<nome>")
def aluno(nome):
    ambiente = os.getenv("AMBIENTE", "desenvolvimento")
    return jsonify({
        "aluno": nome,
        "ambiente": ambiente,
        "mensagem": "Bem-vindo ao Mini Radar ENEM"
    })


# Desafio Mini Radar ENEM v2.
# Regra didatica: nao representa analise estatistica dos Microdados do ENEM.
@app.route("/nota/<int:nota>")
def consultar_nota(nota):
    if nota >= 600:
        classificacao = "acima de 600"
    else:
        classificacao = "abaixo de 600"

    return jsonify({
        "nota": nota,
        "classificacao": classificacao
    })


# Desafio extra: endpoint criado pelo grupo, com uma segunda variavel de ambiente.
@app.route("/info")
def info():
    return jsonify({
        "versao": os.getenv("VERSAO_APP", "v2"),
        "edicoes_enem": [2019, 2020, 2021, 2022]
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
