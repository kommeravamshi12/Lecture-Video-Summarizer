import os, uuid, json
from flask import Blueprint, request, current_app, jsonify, send_file
from werkzeug.utils import secure_filename
from .tasks import process_video
from .config import Settings

api_bp = Blueprint("api", __name__)

@api_bp.get("/health")
def health():
    return {"status":"ok"}

@api_bp.post("/upload")
def upload():
    settings: Settings = current_app.config["SETTINGS"]
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs(settings.RESULT_DIR, exist_ok=True)

    if "file" not in request.files:
        return jsonify({"error":"missing file field"}), 400

    f = request.files["file"]
    if f.filename == "":
        return jsonify({"error":"empty filename"}), 400

    filename = secure_filename(f.filename)
    uid = uuid.uuid4().hex[:8]
    saved = os.path.join(settings.UPLOAD_DIR, f"{uid}_{filename}")
    f.save(saved)

    chunk_seconds = int(request.form.get("chunk_seconds", "60"))
    task = process_video.delay(saved, settings.RESULT_DIR, chunk_seconds)

    return jsonify({"task_id": task.id, "filename": filename})

@api_bp.get("/status/<task_id>")
def status(task_id: str):
    res = process_video.AsyncResult(task_id)
    data = {"task_id": task_id, "state": res.state}
    if res.info:
        if isinstance(res.info, dict):
            data["meta"] = res.info
        else:
            data["meta"] = {"error": str(res.info)}
    if res.failed():
        data["error"] = str(res.result)
    if res.successful():
        data["result"] = res.result
    return jsonify(data)

@api_bp.get("/result/<job_id>")
def result(job_id: str):
    settings: Settings = current_app.config["SETTINGS"]
    path = os.path.join(settings.RESULT_DIR, f"{job_id}.json")
    if not os.path.exists(path):
        return jsonify({"error":"not found"}), 404
    with open(path, "r", encoding="utf-8") as f:
        return jsonify(json.load(f))

@api_bp.get("/download/<job_id>")
def download(job_id: str):
    settings: Settings = current_app.config["SETTINGS"]
    path = os.path.join(settings.RESULT_DIR, f"{job_id}.json")
    if not os.path.exists(path):
        return jsonify({"error":"not found"}), 404
    return send_file(path, as_attachment=True, download_name=f"{job_id}.json")
