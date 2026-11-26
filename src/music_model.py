import pandas as pd

TABLA_MODELO_MUSIC = {
    "Mellow": {
        "personalidad": "Empatía alta, introversión y preferencia por reflexionar",
        "sonido": "Música acústica, pausada, electrónica tranquila, R&B"
    },
    "Unpretentious": {
        "personalidad": "Alta afabilidad, conformismo social y extroversión moderada",
        "sonido": "Pop acústico, ritmos estándar, letras directas"
    },
    "Sophisticated": {
        "personalidad": "Alta apertura a la experiencia y curiosidad intelectual",
        "sonido": "Música instrumental, jazz, soundtracks, arreglos elaborados"
    },
    "Intense": {
        "personalidad": "Búsqueda de sensaciones, canalización de estrés y neuroticismo variable",
        "sonido": "Música fuerte, distorsionada, ritmo rápido (rock, metal)"
    },
    "Contemporary": {
        "personalidad": "Extraversión alta, orientación hacia eventos sociales y alta asertividad",
        "sonido": "Hip-hop, reggaetón, electrónica con bajo pesado"
    }
}

def clasificar_dimension_music(pista: dict) -> str:
    if pista["instrumentalness"] > 0.50 and pista["acousticness"] > 0.40:
        return "Sophisticated"
    elif pista["energy"] > 0.72 and pista["acousticness"] < 0.35:
        return "Intense"
    elif pista["danceability"] > 0.65 and (pista["speechiness"] > 0.15 or pista["energy"] > 0.60):
        return "Contemporary"
    elif pista["energy"] < 0.45 and pista["acousticness"] > 0.45:
        return "Mellow"
    else:
        return "Unpretentious"

def diagnosticar_estudiante(hora: int, skips: int, min_dormir: int, horas_sueno: float) -> dict:
    puntos = 0
    observaciones = []

    if skips >= 8:
        puntos += 2
        observaciones.append(
            f"**Disrupción del flujo (Skips altos: {skips}/h):** El estudiante salta canciones constantemente. "
            "Según el planteamiento del problema, la música está dejando de ser un apoyo y se convierte en una distracción sonora que fragmenta su atención."
        )
    elif skips >= 4:
        puntos += 1
        observaciones.append(
            f"**Inquietud moderada ({skips} skips/h):** Existe búsqueda activa de estímulo auditivo; el sistema debe estabilizar el ritmo antes de que afecte su rendimiento."
        )

    if horas_sueno < 6.0:
        puntos += 2
        observaciones.append(
            f"**Ruptura del equilibrio Tiempo/Energía ({horas_sueno}h de sueño):** El déficit de descanso reduce la energía disponible para tareas académicas, "
            "aumentando el riesgo de entrar en un ciclo de deficiencia académica y estrés acumulado."
        )

    if 0 <= hora <= 4:
        puntos += 1
        observaciones.append(
            f"**Trasnocho académico ({hora:02d}:00h):** Escuchar estímulos intensos en esta franja horaria perjudica la arquitectura del sueño y agrava el agotamiento del día siguiente."
        )

    nivel_estres = "Alto" if puntos >= 3 else ("Moderado" if puntos >= 1 else "Bajo")

    if min_dormir <= 60 or (22 <= hora or hora <= 4):
        escenario = "Sueno_Inminente"
    elif 8 <= hora <= 18 and nivel_estres in ["Bajo", "Moderado"]:
        escenario = "Estudio_Enfoque"
    else:
        escenario = "Regulacion_Estres"

    return {
        "nivel_estres": nivel_estres,
        "puntaje": puntos,
        "escenario": escenario,
        "observaciones": observaciones
    }

def interpretar_trayectoria_markov(df_playlist: pd.DataFrame, escenario: str, estado_inicial: str) -> dict:
    if df_playlist.empty:
        return {"delta_bpm": 0, "delta_ener": 0, "dim_dominante": "N/A", "detalles": []}

    bpm_ini = df_playlist.iloc[0]["bpm"]
    bpm_fin = df_playlist.iloc[-1]["bpm"]
    ener_ini = df_playlist.iloc[0]["energy"]
    ener_fin = df_playlist.iloc[-1]["energy"]
    inst_prom = df_playlist["instrumentalness"].mean()
    speech_prom = df_playlist["speechiness"].mean()
    val_prom = df_playlist["valence"].mean()

    delta_bpm = round(bpm_fin - bpm_ini, 1)
    delta_ener = round(ener_fin - ener_ini, 2)
    detalles = []

    if delta_bpm < -10:
        detalles.append(
            f"**Desaceleración Fisiológica Progresiva:** El ritmo desciende de **{bpm_ini} BPM** a **{bpm_fin} BPM** ({delta_bpm} BPM) "
            f"y la energía baja de **{ener_ini}** a **{ener_fin}**. Iniciar en el **Estado {estado_inicial}** evita el rechazo psicológico "
            "de pasar abruptamente de un estado de agitación a una canción lenta."
        )
    elif abs(delta_bpm) <= 10:
        detalles.append(
            f"**Estabilidad Rítmica Sostenida:** El BPM se mantiene controlado alrededor de **{round(df_playlist['bpm'].mean(), 1)} BPM** "
            f"con energía estable ({round(df_playlist['energy'].mean(), 2)}), ideal para sostener el flujo de estudio sin sobresaltos sonoros."
        )
    else:
        detalles.append(
            f"**Activación Gradual:** El ritmo aumenta progresivamente ({delta_bpm:+} BPM) para sacar al estudiante del letargo sin saturarlo."
        )

    if speech_prom < 0.33 and inst_prom > 0.50:
        detalles.append(
            f"**Protección Cognitiva (Instrumentalness = {inst_prom:.2f}, Speechiness = {speech_prom:.2f}):** "
            "Al superar 0.50 en instrumentalidad y mantenerse por debajo de 0.33 en habla, la playlist elimina carga verbal que compite con la lectura o el razonamiento lógico."
        )
    else:
        detalles.append(
            f"**Balance Vocal (Speechiness promedio = {speech_prom:.2f}):** Valores inferiores a 0.66 evitan pistas puramente habladas que interrumpen tareas académicas."
        )

    tono_emocional = "alegre y estimulante" if val_prom > 0.6 else ("serena y reflexiva" if val_prom < 0.4 else "emocionalmente neutra y equilibrada")
    detalles.append(
        f"**Regulación Emocional (Valence promedio = {val_prom:.2f}):** La secuencia proyecta una atmósfera **{tono_emocional}**, "
        f"alineada con el objetivo **{escenario}**."
    )

    dim_dominante = df_playlist["Dimension_MUSIC"].mode()[0]
    info_music = TABLA_MODELO_MUSIC[dim_dominante]
    detalles.append(
        f"**Perfil MUSIC Dominante — {dim_dominante}:** Predominan pistas asociadas a **{info_music['personalidad'].lower()}** ({info_music['sonido']})."
    )

    return {
        "delta_bpm": delta_bpm,
        "delta_ener": delta_ener,
        "dim_dominante": dim_dominante,
        "detalles": detalles
    }

def generar_narrativa_completa(
    hora: int,
    min_dormir: int,
    horas_sueno: float,
    skips: int,
    total_catalogo: int,
    total_candidatas: int,
    tiempo_mr: float,
    diagnostico: dict,
    df_playlist: pd.DataFrame,
    estado_inicial: str
) -> dict:
    if diagnostico["nivel_estres"] == "Alto":
        parrafo_estudiante = (
            f"Son las **{hora:02d}:00 horas** y el estudiante se encuentra en un estado de **estrés alto** (puntaje {diagnostico['puntaje']}/5). "
            f"Durante la última hora ha saltado **{skips} canciones**, lo que demuestra que no logra concentrarse ni encontrar estabilidad con su música actual. "
            f"Además, solo durmió **{horas_sueno} horas** la noche anterior y planea acostarse en **{min_dormir} minutos**. "
            "Según el planteamiento del problema, este déficit de descanso y el mal manejo del estrés están rompiendo el equilibrio entre su energía y sus responsabilidades académicas: "
            "si sigue escuchando canciones ruidosas o cambiándolas impulsivamente, su sueño y su rendimiento del día siguiente se verán aún más perjudicados."
        )
    elif diagnostico["nivel_estres"] == "Moderado":
        parrafo_estudiante = (
            f"Son las **{hora:02d}:00 horas** y el estudiante muestra signos de **estrés moderado** (puntaje {diagnostico['puntaje']}/5), "
            f"con **{skips} saltos de canción** en la última hora y **{horas_sueno} horas** de sueño previo. "
            "Aunque todavía conserva energía para sus deberes universitarios, empieza a mostrar señales de dispersión. "
            "Aquí la música actúa como un regulador preventivo: si elegimos mal las siguientes pistas, puede perder el hilo de su actividad; si las acoplamos bien, mantendrá su flujo de trabajo."
        )
    else:
        parrafo_estudiante = (
            f"Son las **{hora:02d}:00 horas** y el estudiante mantiene un **equilibrio saludable (estrés bajo)**. "
            f"Apenas ha saltado **{skips} canciones** en la última hora y cuenta con un buen descanso previo de **{horas_sueno} horas**. "
            "Esto significa que los tres pilares de su vida universitaria (responsabilidades académicas, tiempo/energía y manejo emocional) están en armonía, "
            "por lo que el sistema se enfocará en sostener su concentración sin interrupciones."
        )

    descartadas = total_catalogo - total_candidatas
    parrafo_tecnico = (
        f"Para ayudarlo sin que tenga que buscar canciones manualmente, el sistema tomó una base de **{total_catalogo:,} canciones** generadas mediante firmas **MinHash** "
        f"(que funcionan como 'huellas digitales' acústicas para agrupar canciones parecidas y evitar que se repitan). "
        f"Luego, el motor **MapReduce** dividió esas {total_catalogo:,} canciones en bloques paralelos y descartó **{descartadas:,} pistas** en apenas **{tiempo_mr} milisegundos** "
        f"porque tenían demasiada letra hablada, ruido excesivo o un ritmo inadecuado para el escenario **{diagnostico['escenario']}**. "
        f"Al final, dejó únicamente **{total_candidatas:,} canciones seguras y viables**."
    )

    if not df_playlist.empty:
        primera = df_playlist.iloc[0]
        ultima = df_playlist.iloc[-1]
        dim_dom = df_playlist["Dimension_MUSIC"].mode()[0]
        rasgo_big_five = TABLA_MODELO_MUSIC[dim_dom]["personalidad"].lower()
        
        if ultima["bpm"] < primera["bpm"]:
            efecto_ritmo = (
                f"va bajando gradualmente las revoluciones: empieza con **{primera['track_name']}** a **{primera['bpm']} BPM** "
                f"(energía {primera['energy']}) y termina con **{ultima['track_name']}** a **{ultima['bpm']} BPM** (energía {ultima['energy']}). "
                "De esta manera, el cerebro del estudiante desacelera sin sentir un cambio brusco o incómodo"
            )
        else:
            efecto_ritmo = (
                f"mantiene un pulso controlado entre **{primera['bpm']} BPM** y **{ultima['bpm']} BPM**, "
                "evitando picos de ruido que interrumpan su actividad"
            )

        parrafo_resultado = (
            f"Con esas canciones limpias, la **Cadena de Markov** armó una lista de **{len(df_playlist)} canciones** iniciando en el **Estado {estado_inicial}** "
            f"para igualar el ánimo con el que empieza el estudiante. A medida que avanzan las canciones, la secuencia {efecto_ritmo}. "
            f"Finalmente, al analizar las características acústicas de Spotify (baja presencia de voz con *Speechiness* promedio de **{df_playlist['speechiness'].mean():.2f}** "
            f"e *Instrumentalness* de **{df_playlist['instrumentalness'].mean():.2f}**), el **Modelo MUSIC** identifica que predominan canciones de tipo **{dim_dom}**, "
            f"las cuales se asocian en psicología (modelo de los Cinco Grandes) con **{rasgo_big_five}**."
        )
    else:
        parrafo_resultado = "Con los filtros actuales no quedaron suficientes canciones candidatas para construir la secuencia."

    return {
        "estudiante": parrafo_estudiante,
        "proceso": parrafo_tecnico,
        "resultado": parrafo_resultado
    }