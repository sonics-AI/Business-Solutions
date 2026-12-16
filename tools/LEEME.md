# Casos de éxito: cómo actualizar

Todo sale de `data/cases.json`. Las páginas /en/results/ y /es/resultados/ se generan con:

    python3 tools/build_results.py

Cada semana: mándale a Claude el CSV exportado de Ads Manager (desglose por semana) o la captura,
y Claude actualiza los datos, regenera las páginas y te da un zip para subir a GitHub.

Importar un CSV directo:

    python3 tools/build_results.py import sonics-ai semana.csv

Reglas: las métricas se guardan como texto tal como vienen de Meta. El script no calcula, redondea ni corrige nada.
Capturas: súbelas a assets/results/<id-del-caso>/ y agrégalas en "screenshots" con su fecha.
Estado de un caso: preparing, first_results, active o completed.
