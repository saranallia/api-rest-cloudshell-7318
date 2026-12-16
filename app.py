from flask import Flask, jsonify, request

app = Flask(__name__)

LAB_ID = "7318"

devices = {}

@app.after_request
def identify_lab(response):
    response.headers["X-Lab-ID"] = LAB_ID
    return response

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "lab_id": LAB_ID
    }), 200

@app.route("/devices/<device_id>", methods=["PUT"])
def update_device(device_id):
    data = request.get_json(silent=True)

    if not data or not data.get("nome"):
        return jsonify({
            "erro": "Campo obrigatorio: nome",
            "lab_id": LAB_ID
        }), 400

    devices[device_id] = {
        "device_id": device_id,
        "nome": data["nome"]
    }

    return jsonify({
        "mensagem": "Device atualizado",
        "device": devices[device_id],
        "lab_id": LAB_ID
    }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
from flask import Flask, jsonify, request

app = Flask(__name__)

LAB_ID = "7318"

devices = {}

@app.after_request
def identify_lab(response):
    response.headers["X-Lab-ID"] = LAB_ID
    return response

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "lab_id": LAB_ID
    }), 200

@app.route("/devices/<device_id>", methods=["PUT"])
def update_device(device_id):
    data = request.get_json(silent=True)

    if not data or not data.get("nome"):
        return jsonify({
            "erro": "Campo obrigatorio: nome",
            "lab_id": LAB_ID
        }), 400

    devices[device_id] = {
        "device_id": device_id,
        "nome": data["nome"]
    }

    return jsonify({
        "mensagem": "Device atualizado",
        "device": devices[device_id],
        "lab_id": LAB_ID
    }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
