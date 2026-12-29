from flask import Flask, jsonify, request
import logging
from threading import Lock

app = Flask(__name__)

LAB_ID = "7318"
DEVICE_ID = "device-7318"

devices = {}
processed_event_ids = set()
invalid_events = []

total_received = 0
total_processed = 0
duplicates_ignored = 0
invalid_count = 0

lock = Lock()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

@app.after_request
def identify_lab(response):
    response.headers["X-Lab-ID"] = LAB_ID
    return response

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "project": "iot-pipeline-7318",
        "device_id": DEVICE_ID,
        "status": "online",
        "lab_id": LAB_ID
    }), 200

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
            "error": "Campo obrigatorio: nome",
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

@app.route("/events", methods=["POST"])
def receive_event():
    global total_received, total_processed
    global duplicates_ignored, invalid_count

    data = request.get_json(silent=True)

    with lock:
        total_received += 1

    logging.info("INGESTAO | Evento recebido: %s", data)

    if not isinstance(data, dict):
        with lock:
            invalid_count += 1
            invalid_events.append("JSON invalido")
        logging.warning("PROCESSAMENTO | Evento rejeitado: JSON invalido")
        return jsonify({"status": "invalid", "lab_id": LAB_ID}), 400

    event_id = data.get("event_id")
    device_id = data.get("device_id")
    temperature = data.get("temperature_c")

    valid_temperature = (
        isinstance(temperature, (int, float))
        and not isinstance(temperature, bool)
    )

    if (
        not isinstance(event_id, str) or not event_id.strip()
        or device_id != DEVICE_ID
        or not valid_temperature
    ):
        with lock:
            invalid_count += 1
            invalid_events.append(event_id or "sem_event_id")
        logging.warning(
            "PROCESSAMENTO | Evento invalido isolado: %s", event_id
        )
        return jsonify({
            "status": "invalid",
            "message": "Evento rejeitado",
            "lab_id": LAB_ID
        }), 400

    with lock:
        if event_id in processed_event_ids:
            duplicates_ignored += 1
            logging.warning(
                "PROCESSAMENTO | Duplicata ignorada: %s", event_id
            )
            return jsonify({
                "status": "duplicate_ignored",
                "event_id": event_id,
                "lab_id": LAB_ID
            }), 200

        processed_event_ids.add(event_id)
        total_processed += 1

    logging.info(
        "PROCESSAMENTO | Evento processado: %s | temperatura: %s",
        event_id, temperature
    )

    return jsonify({
        "status": "processed",
        "event_id": event_id,
        "lab_id": LAB_ID
    }), 201

@app.route("/summary", methods=["GET"])
def summary():
    with lock:
        return jsonify({
            "device_id": DEVICE_ID,
            "lab_id": LAB_ID,
            "total_received": total_received,
            "total_processed": total_processed,
            "duplicates_ignored": duplicates_ignored,
            "invalid_events": invalid_count,
            "final_count": total_processed,
            "invalid_event_ids": invalid_events,
            "status": "success"
        }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
