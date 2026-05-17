from flask import Flask, request, jsonify
import json
import os

app = Flask(__name__)

# ==============================
# CONFIGURACOES
# ==============================
ARQUIVO_KEYS = "keys.json"
ADMIN_TOKEN  = "HASHZ-3242bypass"  # TROQUE ISSO POR UM TOKEN SECRETO SEU
# ==============================

def carregar_keys():
    if not os.path.exists(ARQUIVO_KEYS):
        return {}
    with open(ARQUIVO_KEYS, "r") as f:
        return json.load(f)

def salvar_keys(keys):
    with open(ARQUIVO_KEYS, "w") as f:
        json.dump(keys, f, indent=2)

def admin_autorizado(req):
    token = req.headers.get("Authorization", "")
    return token == ADMIN_TOKEN

# ==============================
# ROTAS PUBLICAS (usadas pelo .exe)
# ==============================

@app.route("/validar", methods=["POST"])
def validar():
    dados = request.get_json()
    if not dados or "key" not in dados:
        return jsonify({"valida": False, "motivo": "Key nao informada"}), 400

    key = dados["key"].strip().upper()
    keys = carregar_keys()

    if key not in keys:
        return jsonify({"valida": False, "motivo": "Key nao encontrada"}), 200

    if not keys[key]["ativa"]:
        return jsonify({"valida": False, "motivo": "Key desativada"}), 200

    return jsonify({"valida": True}), 200

# ==============================
# ROTAS DE ADMIN (so voce usa)
# ==============================

@app.route("/admin/keys", methods=["GET"])
def listar_keys():
    if not admin_autorizado(request):
        return jsonify({"erro": "Nao autorizado"}), 401
    keys = carregar_keys()
    return jsonify(keys), 200

@app.route("/admin/keys/adicionar", methods=["POST"])
def adicionar_key():
    if not admin_autorizado(request):
        return jsonify({"erro": "Nao autorizado"}), 401
    dados = request.get_json()
    if not dados or "key" not in dados:
        return jsonify({"erro": "Key nao informada"}), 400
    key = dados["key"].strip().upper()
    keys = carregar_keys()
    if key in keys:
        return jsonify({"erro": "Key ja existe"}), 400
    keys[key] = {"ativa": True}
    salvar_keys(keys)
    return jsonify({"ok": True, "key": key, "ativa": True}), 200

@app.route("/admin/keys/ativar", methods=["POST"])
def ativar_key():
    if not admin_autorizado(request):
        return jsonify({"erro": "Nao autorizado"}), 401
    dados = request.get_json()
    key = dados.get("key", "").strip().upper()
    keys = carregar_keys()
    if key not in keys:
        return jsonify({"erro": "Key nao encontrada"}), 404
    keys[key]["ativa"] = True
    salvar_keys(keys)
    return jsonify({"ok": True, "key": key, "ativa": True}), 200

@app.route("/admin/keys/desativar", methods=["POST"])
def desativar_key():
    if not admin_autorizado(request):
        return jsonify({"erro": "Nao autorizado"}), 401
    dados = request.get_json()
    key = dados.get("key", "").strip().upper()
    keys = carregar_keys()
    if key not in keys:
        return jsonify({"erro": "Key nao encontrada"}), 404
    keys[key]["ativa"] = False
    salvar_keys(keys)
    return jsonify({"ok": True, "key": key, "ativa": False}), 200

@app.route("/admin/keys/remover", methods=["POST"])
def remover_key():
    if not admin_autorizado(request):
        return jsonify({"erro": "Nao autorizado"}), 401
    dados = request.get_json()
    key = dados.get("key", "").strip().upper()
    keys = carregar_keys()
    if key not in keys:
        return jsonify({"erro": "Key nao encontrada"}), 404
    del keys[key]
    salvar_keys(keys)
    return jsonify({"ok": True, "removida": key}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
