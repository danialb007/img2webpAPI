import os
import subprocess

from flask import Flask, jsonify, request, send_file
from werkzeug.utils import secure_filename

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/convert", methods=["POST"])
def convert_image():
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        input_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(input_path)

        output_filename = os.path.splitext(filename)[0] + ".webp"
        output_path = os.path.join(app.config["UPLOAD_FOLDER"], output_filename)

        try:
            # The img2webp script is a shell script, so we call it directly
            subprocess.run(
                [
                    "img2webp-cli",
                    input_path,
                    "-o",
                    app.config["UPLOAD_FOLDER"],
                ],
                check=True,
            )
            return send_file(output_path, mimetype="image/webp")
        except subprocess.CalledProcessError as e:
            return jsonify({"error": "Conversion failed", "details": str(e)}), 500
        except FileNotFoundError:
            return jsonify(
                {
                    "error": "img2webp script not found. Make sure it is in the root directory and executable."
                }
            ), 500
        finally:
            # Clean up the uploaded and converted files
            if os.path.exists(input_path):
                os.remove(input_path)
            if os.path.exists(output_path):
                os.remove(output_path)

    return jsonify({"error": "File type not allowed"}), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
