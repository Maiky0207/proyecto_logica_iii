import random
from src.minhash_synthesizer import similitud_jaccard_minhash

ESTADOS_MARKOV = {
    "A": {"titulo": "Alta Ventana (Estrés/Trabajo)", "bpm": "110-130", "energy": "0.70-0.90"},
    "B": {"titulo": "Transición (Calma inicial)",     "bpm": "85-100",  "energy": "0.40-0.60"},
    "C": {"titulo": "Pre-sueño (Inducción)",         "bpm": "65-80",   "energy": "0.20-0.40"},
    "D": {"titulo": "Sueño profundo",                "bpm": "50-65",   "energy": "< 0.20 (Inst > 0.8)"}
}

MATRICES_MARKOV = {
    "Sueno_Inminente": {
        "A": {"A": 0.1, "B": 0.8, "C": 0.1, "D": 0.0},
        "B": {"A": 0.0, "B": 0.2, "C": 0.7, "D": 0.1},
        "C": {"A": 0.0, "B": 0.0, "C": 0.3, "D": 0.7},
        "D": {"A": 0.0, "B": 0.0, "C": 0.1, "D": 0.9},
    },
    "Estudio_Enfoque": {
        "A": {"A": 0.2, "B": 0.7, "C": 0.1, "D": 0.0},
        "B": {"A": 0.1, "B": 0.7, "C": 0.2, "D": 0.0},
        "C": {"A": 0.0, "B": 0.4, "C": 0.6, "D": 0.0},
        "D": {"A": 0.0, "B": 0.2, "C": 0.8, "D": 0.0},
    },
    "Regulacion_Estres": {
        "A": {"A": 0.2, "B": 0.7, "C": 0.1, "D": 0.0},
        "B": {"A": 0.0, "B": 0.4, "C": 0.6, "D": 0.0},
        "C": {"A": 0.0, "B": 0.2, "C": 0.7, "D": 0.1},
        "D": {"A": 0.0, "B": 0.1, "C": 0.5, "D": 0.4},
    }
}

def asignar_estado_acustico(pista: dict) -> str:
    if pista["bpm"] <= 65 and pista["energy"] < 0.20 and pista["instrumentalness"] > 0.80:
        return "D"
    elif pista["bpm"] <= 80 and pista["energy"] <= 0.40:
        return "C"
    elif pista["bpm"] <= 105 and pista["energy"] <= 0.65:
        return "B"
    else:
        return "A"

def construir_playlist_markov(candidatas: list, escenario: str, estado_inicial: str, pasos: int = 8) -> list:
    grupos = {"A": [], "B": [], "C": [], "D": []}
    for c in candidatas:
        grupos[asignar_estado_acustico(c)].append(c)

    matriz = MATRICES_MARKOV[escenario]
    estado_actual = estado_inicial
    secuencia = []
    ids_usados = set()
    firma_previa = None

    for paso in range(1, pasos + 1):
        pool = [c for c in grupos[estado_actual] if c["track_id"] not in ids_usados]
        if not pool:
            pool = [c for c in candidatas if c["track_id"] not in ids_usados]
        if not pool:
            break

        # Control de diversidad con MinHash: evita seleccionar canciones casi idénticas seguidas
        if firma_previa is not None:
            no_redundantes = [
                c for c in pool
                if similitud_jaccard_minhash(firma_previa, c["minhash_sig"]) < 0.70
            ]
            if no_redundantes:
                pool = no_redundantes

        seleccionada = random.choice(pool)
        sim_jaccard = (
            similitud_jaccard_minhash(firma_previa, seleccionada["minhash_sig"])
            if firma_previa is not None else 0.0
        )

        ids_usados.add(seleccionada["track_id"])
        firma_previa = seleccionada["minhash_sig"]

        probs_salto = matriz[estado_actual]
        siguiente_estado = random.choices(
            list(probs_salto.keys()),
            weights=list(probs_salto.values()),
            k=1
        )[0]

        secuencia.append({
            "Paso": paso,
            "Estado": estado_actual,
            "Siguiente_Estado_Prob": siguiente_estado,
            "Nombre_Estado": ESTADOS_MARKOV[estado_actual]["titulo"],
            "Jaccard_vs_Anterior": sim_jaccard,
            **seleccionada
        })
        estado_actual = siguiente_estado

    return secuencia