import random
import hashlib
import pandas as pd

NUM_PERMUTACIONES = 32
MAX_HASH = (1 << 32) - 1
NUM_BANDAS = 8          # 8 bandas de 4 filas cada una (b * r = 32)
FILAS_POR_BANDA = 4

GENEROS = [
    "ambient", "classical", "jazz", "lo-fi", "pop",
    "rock", "metal", "reggaeton", "hip-hop", "r-n-b"
]

def _hash_a_unitario(valor_hash: int) -> float:
    """Normaliza un entero de 32 bits al intervalo [0.0, 1.0]."""
    return (valor_hash % 10000) / 10000.0

def calcular_buckets_lsh(firma: list) -> list:
    """Divide la firma MinHash en bandas LSH para indexar canciones similares en O(1)."""
    buckets = []
    for b in range(NUM_BANDAS):
        inicio = b * FILAS_POR_BANDA
        subvector = tuple(firma[inicio:inicio + FILAS_POR_BANDA])
        bucket_id = hashlib.md5(str(subvector).encode("utf-8")).hexdigest()[:6]
        buckets.append(f"B{b}:{bucket_id}")
    return buckets

def similitud_jaccard_minhash(firma_a: list, firma_b: list) -> float:
    """Estima la Similitud de Jaccard como la fracción de componentes hash idénticos."""
    iguales = sum(1 for x, y in zip(firma_a, firma_b) if x == y)
    return round(iguales / len(firma_a), 4)

def generar_datos_desde_minhash(cantidad: int = 5000, semilla: int = None) -> pd.DataFrame:
    """
    Genera canciones sintéticas PARTIENDO de una firma MinHash aleatoria:
    1. Construye el vector de firma MinHash de 32 enteros.
    2. Proyecta las bandas LSH.
    3. Decodifica cada componente de la firma en métricas acústicas de Spotify.
    """
    rng = random.Random(semilla)
    registros = []

    # Generamos arquetipos base para que existan colisiones reales en bandas LSH
    num_arquetipos = max(25, cantidad // 40)
    arquetipos = [
        [rng.randint(1, MAX_HASH) for _ in range(NUM_PERMUTACIONES)]
        for _ in range(num_arquetipos)
    ]

    for i in range(1, cantidad + 1):
        # Partimos de un arquetipo MinHash y mutamos aleatoriamente algunas permutaciones
        base = list(rng.choice(arquetipos))
        num_mutaciones = rng.randint(4, 24)
        for idx in rng.sample(range(NUM_PERMUTACIONES), num_mutaciones):
            base[idx] = rng.randint(1, MAX_HASH)

        firma_minhash = base
        buckets_lsh = calcular_buckets_lsh(firma_minhash)

        # Decodificación de los hashes hacia métricas acústicas coherentes
        genero = GENEROS[firma_minhash[0] % len(GENEROS)]
        u_bpm = _hash_a_unitario(firma_minhash[1])
        u_energy = _hash_a_unitario(firma_minhash[2])
        u_valence = _hash_a_unitario(firma_minhash[3])
        u_dance = _hash_a_unitario(firma_minhash[4])
        u_acoustic = _hash_a_unitario(firma_minhash[5])
        u_inst = _hash_a_unitario(firma_minhash[6])
        u_speech = _hash_a_unitario(firma_minhash[7])

        # Ajuste por dominio musical del género decodificado
        if genero in ["ambient", "classical", "lo-fi"]:
            bpm = round(50 + u_bpm * 32, 1)              # 50 - 82 BPM
            energy = round(0.05 + u_energy * 0.35, 3)    # 0.05 - 0.40
            instrumentalness = round(0.55 + u_inst * 0.44, 3)
            acousticness = round(0.50 + u_acoustic * 0.45, 3)
        elif genero in ["rock", "metal", "reggaeton"]:
            bpm = round(108 + u_bpm * 35, 1)             # 108 - 143 BPM
            energy = round(0.68 + u_energy * 0.30, 3)    # 0.68 - 0.98
            instrumentalness = round(u_inst * 0.25, 3)
            acousticness = round(u_acoustic * 0.35, 3)
        else:
            bpm = round(75 + u_bpm * 45, 1)              # 75 - 120 BPM
            energy = round(0.30 + u_energy * 0.45, 3)    # 0.30 - 0.75
            instrumentalness = round(u_inst * 0.55, 3)
            acousticness = round(0.15 + u_acoustic * 0.60, 3)

        registros.append({
            "track_id": f"TRK_{i:05d}",
            "track_name": f"Track_{i}_{genero.upper()}",
            "genre": genero,
            "minhash_sig": firma_minhash,
            "minhash_preview": "[" + ", ".join(str(x)[:4] for x in firma_minhash[:5]) + ", ...]",
            "lsh_banda_0": buckets_lsh[0],
            "lsh_buckets": buckets_lsh,
            "bpm": bpm,
            "valence": round(u_valence, 3),
            "energy": energy,
            "danceability": round(0.10 + u_dance * 0.85, 3),
            "acousticness": acousticness,
            "instrumentalness": instrumentalness,
            "speechiness": round(0.02 + u_speech * 0.60, 3)
        })

    return pd.DataFrame(registros)