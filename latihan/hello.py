from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)


@app.route("/")
def index():
    return "Halo, Flask!"


@app.route("/salam/<nama>")
def salam(nama):
    return render_template("salam.html", nama=nama, hobi=["membaca", "coding"])


@app.route("/kuadrat/<int:n>")
def kuadrat(n):
    return {"n": n, "hasil": n * n}  


@app.route("/cari")
def cari():
    q = request.args.get("q", "")
    return f"Anda mencari: {q}"


@app.route("/kontak", methods=["GET", "POST"])
def kontak():
    if request.method == "POST":
        nama = request.form.get("nama", "").strip()
        return redirect(url_for("salam", nama=nama))
    return render_template("kontak.html")


if __name__ == "__main__":
    app.run(debug=True)
