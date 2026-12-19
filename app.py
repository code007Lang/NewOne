from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from pathlib import Path
import uuid

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # 8 MB
UPLOAD_FOLDER = Path(app.root_path) / "static" / "uploads"
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/", methods=["GET", "POST"])
def home():
    image_url = None
    if request.method == "POST":
        photo = request.files.get("photo")
        if not photo or photo.filename == "":
            flash("Please choose a picture first.")
            return redirect(url_for("home"))
        if not allowed_file(photo.filename):
            flash("Please upload a PNG, JPG, JPEG, GIF, or WEBP image.")
            return redirect(url_for("home"))

        ext = secure_filename(photo.filename).rsplit(".", 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        photo.save(app.config["UPLOAD_FOLDER"] / filename)
        image_url = url_for("static", filename=f"uploads/{filename}")
        return render_template("index.html", image_url=image_url)

    return render_template("index.html", image_url=image_url)

@app.errorhandler(413)
def too_large(_error):
    flash("That picture is too large. Please choose an image under 8 MB.")
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
