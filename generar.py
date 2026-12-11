import os, json, re, urllib.request, urllib.error
from datetime import date

API_KEY = os.environ["GEMINI_API_KEY"].strip()
MODELS = ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]
BASE_URL = "https://JBrayhanG.github.io/calculadoras-finanzas"

TEMAS = [
    ("calculadora-hipoteca-eeuu-espana.html", "Calculadora de Cuota Hipotecaria (USD y EUR)", "Calcula el pago mensual de una hipoteca fija, intereses totales y tabla resumen para compradores en EE. UU. y España."),
    ("calculadora-regla-50-30-20.html", "Calculadora de Presupuesto 50/30/20", "Distribuye tu ingreso neto mensual en necesidades, gastos personales y ahorro en dólares o euros."),
    ("calculadora-tarifa-freelance-remoto.html", "Calculadora de Tarifa por Hora Freelance", "Calcula cuánto cobrar por hora en USD o EUR según tu meta mensual, vacaciones e impuestos estimados."),
    ("calculadora-fondo-emergencia.html", "Calculadora de Fondo de Emergencia", "Determina cuánto ahorrar para cubrir de 3 a 12 meses de gastos esenciales en EE. UU. o España."),
    ("calculadora-amortizacion-prestamo.html", "Calculadora de Préstamo Personal y Cuotas", "Simula la cuota mensual y el costo total de financiación de un préstamo en USD o EUR."),
    ("calculadora-roi-inversion.html", "Calculadora de Retorno de Inversión (ROI)", "Mide la rentabilidad neta y el porcentaje de ganancia de cualquier inversión o proyecto."),
    ("calculadora-ahorro-jubilacion.html", "Calculadora de Ahorro para el Retiro / Jubilación", "Estima el capital acumulado a largo plazo para planes tipo 401(k), IRA o planes de pensiones."),
    ("calculadora-punto-equilibrio.html", "Calculadora de Punto de Equilibrio para Negocios", "Calcula cuántas unidades o servicios debes vender para cubrir costos fijos y variables.")
]

def llamar_gemini(prompt):
    ultimo_error = None
    for modelo in MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent?key={API_KEY}"
        data = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                res = json.loads(resp.read().decode("utf-8"))
                return res["candidates"][0]["content"]["parts"][0]["text"]
        except urllib.error.HTTPError as e:
            cuerpo = e.read().decode("utf-8", errors="replace")
            print(f"Error HTTP {e.code} con modelo {modelo}: {cuerpo}")
            ultimo_error = e
    raise ultimo_error

def limpiar_html(texto):
    texto = re.sub(r"^```(?:html)?\s*", "", texto.strip())
    texto = re.sub(r"\s*```$", "", texto.strip())
    return texto

os.makedirs("calculadoras", exist_ok=True)
pendiente = next((t for t in TEMAS if not os.path.exists(f"calculadoras/{t[0]}")), None)

if not pendiente:
    print("Todas las calculadoras de la lista ya fueron generadas.")
    exit(0)

archivo, titulo, descripcion = pendiente

prompt_generador = f"""
Genera únicamente código HTML5 completo y válido (sin markdown ni explicaciones extra) para una página web de calculadora financiera titulada "{titulo}".
Descripción SEO: "{descripcion}".
Requisitos estrictos:
1. Enlaza exactamente a <link rel="stylesheet" href="../styles.css"> y un enlace de regreso <a href="../index.html">← Todas las calculadoras</a>.
2. Usa las clases CSS existentes: container, topbar, brand, calc-box, field, result-box.
3. Incluye selector de moneda entre Dólares (USD $) y Euros (EUR €), inputs numéricos con valores por defecto realistas y cálculo automático en JavaScript puro al cambiar cualquier campo (sin botones obligatorios).
4. Añade una sección explicativa breve con contexto útil tanto para usuarios hispanos en Estados Unidos como en España, más 3 preguntas frecuentes (FAQ).
5. No uses librerías externas ni enlaces rotos.
"""

html_generado = limpiar_html(llamar_gemini(prompt_generador))

prompt_auditor = f"""
Actúa como auditor estricto de calidad web y seguridad. Revisa este código HTML/JS:
{html_generado}

Verifica:
1. ¿Es HTML5 válido con <script> funcional sin errores de sintaxis evidentes?
2. ¿Enlaza correctamente a ../styles.css y ../index.html?
3. ¿Está libre de código malicioso, redirecciones externas o texto roto?

Responde ÚNICAMENTE con la palabra APROBADO o RECHAZADO.
"""

veredicto = llamar_gemini(prompt_auditor).strip().upper()
print(f"Auditoría para {archivo}: {veredicto}")

if "APROBADO" not in veredicto:
    print("Archivo descartado por la IA Auditora.")
    exit(0)

with open(f"calculadoras/{archivo}", "w", encoding="utf-8") as f:
    f.write(html_generado)

with open("index.html", "r", encoding="utf-8") as f:
    index_html = f.read()

nueva_tarjeta = f"""        <a class="card" href="calculadoras/{archivo}">
          <h3>{titulo}</h3>
          <p>{descripcion}</p>
        </a>
        <!-- FIN_TARJETAS -->"""

if f"calculadoras/{archivo}" not in index_html:
    index_html = index_html.replace("        <!-- FIN_TARJETAS -->", nueva_tarjeta)
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(index_html)

archivos_calc = sorted(os.listdir("calculadoras"))
urls = [f"{BASE_URL}/index.html"] + [f"{BASE_URL}/calculadoras/{c}" for c in archivos_calc if c.endswith(".html")]
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for u in urls:
    sitemap += f"  <url><loc>{u}</loc><lastmod>{date.today().isoformat()}</lastmod></url>\n"
sitemap += "</urlset>\n"

with open("sitemap.xml", "w", encoding="utf-8") as f:
    f.write(sitemap)

print(f"Publicado correctamente: {archivo}")
