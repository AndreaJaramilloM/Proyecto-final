import google.generativeai as genai

from app.config import Config

genai.configure(
    api_key=Config.GEMINI_API_KEY
)


def analizar_gastos(texto):

    modelo = genai.GenerativeModel(
        "gemini-2.5-flash"
    )

    respuesta = modelo.generate_content(
        texto
    )

    return respuesta.text