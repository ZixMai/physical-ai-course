"""Минимальная форма с локальными данными для практики документирования."""
from flask import Flask, render_template_string, request
from .utils import observation

app = Flask(__name__)


@app.get("/")
def index():
    city = request.args.get("city", "").strip()
    return render_template_string("""
    <!doctype html><html lang="ru"><meta charset="utf-8"><title>Учебная погода</title>
    <h1>Погода по городу</h1>
    <p>Демонстрационные данные</p>
    <form><label>Город <input name="city" value="{{ city }}"></label>
    <button>Показать</button></form>
    {% if city %}<p>{{ city }} — {% if value is none %}нет данных{% else %}{{ value }} °C{% endif %}</p>{% endif %}
    </html>""", city=city, value=observation(city))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
