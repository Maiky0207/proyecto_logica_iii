import os
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

REGLAS_CONTEXTO = {
    "Sueno_Inminente": {
        "nombre": "Higiene del Sueño (Descenso Progresivo)",
        "criterio": "50 <= BPM <= 130 | Energy <= 0.90 | Speechiness <= 0.33 (sin exceso de voz)",
        "bpm_min": 50.0, "bpm_max": 130.0,
        "energy_max": 0.90,
        "speechiness_max": 0.33
    },
    "Estudio_Enfoque": {
        "nombre": "Estudio y Concentración Profunda",
        "criterio": "65 <= BPM <= 115 | Energy <= 0.68 | Speechiness <= 0.28 (evita distracción verbal)",
        "bpm_min": 65.0, "bpm_max": 115.0,
        "energy_max": 0.68,
        "speechiness_max": 0.28
    },
    "Regulacion_Estres": {
        "nombre": "Regulación Emocional y Descompresión",
        "criterio": "55 <= BPM <= 125 | Energy <= 0.85 | Speechiness <= 0.45",
        "bpm_min": 55.0, "bpm_max": 125.0,
        "energy_max": 0.85,
        "speechiness_max": 0.45
    }
}

def _fase_map(paquete):
    worker_id, sublista, escenario = paquete
    regla = REGLAS_CONTEXTO[escenario]
    pares_kv = []

    for pista in sublista:
        if (regla["bpm_min"] <= pista["bpm"] <= regla["bpm_max"] and
            pista["energy"] <= regla["energy_max"] and
            pista["speechiness"] <= regla["speechiness_max"]):
            pares_kv.append((escenario, pista))

    return {
        "worker": f"Nodo-{worker_id + 1}",
        "evaluadas": len(sublista),
        "emitidas": len(pares_kv),
        "pares": pares_kv
    }

def ejecutar_mapreduce(registros: list, escenario: str) -> dict:
    t0 = time.perf_counter()
    num_workers = min(4, max(1, (os.cpu_count() or 2) - 1))
    tam_chunk = max(1, len(registros) // num_workers)

    chunks = [
        (idx, registros[i:i + tam_chunk], escenario)
        for idx, i in enumerate(range(0, len(registros), tam_chunk))
    ]

    # ThreadPoolExecutor evita el error BrokenProcessPool en Windows + Streamlit
    with ThreadPoolExecutor(max_workers=num_workers) as pool:
        salidas_map = list(pool.map(_fase_map, chunks))

    # Shuffle & Sort
    shuffle_map = defaultdict(list)
    resumen_nodos = []
    for s in salidas_map:
        resumen_nodos.append({
            "Nodo Map": s["worker"],
            "Bloque Entrada": s["evaluadas"],
            "Pares (K,V) Emitidos": s["emitidas"],
            "Descartadas": s["evaluadas"] - s["emitidas"],
            "Eficiencia Filtro (%)": round((s["emitidas"] / max(1, s["evaluadas"])) * 100, 1)
        })
        for clave, valor in s["pares"]:
            shuffle_map[clave].append(valor)

    # Reduce
    matriz_reducida = shuffle_map[escenario]
    duracion_ms = round((time.perf_counter() - t0) * 1000, 2)

    return {
        "candidatas": matriz_reducida,
        "nodos": resumen_nodos,
        "tiempo_ms": duracion_ms,
        "info_regla": REGLAS_CONTEXTO[escenario]
    }