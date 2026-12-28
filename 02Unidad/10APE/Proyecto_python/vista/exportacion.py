import pandas as pd


def guardar(resultados, carpeta, semilla):
    tabla = pd.DataFrame(resultados)
    tabla.to_csv(carpeta / "comparacion.csv", index=False, float_format="%.6f")
    texto = ["APE 10 - DISTRIBUCIONES", f"Semilla: {semilla}",
             "Propuesta g=f; envolvente 2*f. Aceptacion teorica: 50%.",
             "La propuesta ya tiene la distribucion objetivo; el rechazo es didactico, no una optimizacion.",
             "Varianza experimental con divisor N-1."]
    (carpeta / "resumen.txt").write_text("\n".join(texto), encoding="utf-8")
    return tabla
