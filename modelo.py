"""TrazaUNH: simulación académica de expedientes (datos ficticios).
Cada llamada a avanzar() representa un minuto simulado."""
from statistics import mean

ETAPAS = ["Recepción", "Revisión", "Resolución", "Notificación"]
# Minutos de atención supuestos, NO tiempos oficiales del TUPA.
TIEMPOS = {
    "Constancia de estudios": [2, 5, 3, 1],
    "Récord académico": [2, 7, 4, 1],
    "Corrección de notas": [3, 9, 5, 2],
}
# Se usa un aviso de 5 minutos de espera como regla didáctica, no plazo legal.
ALERTA = 5

def iniciar(revisores=1):
    return {"reloj": 0, "expedientes": [], "capacidades": [1, revisores, 1, 1]}

def registrar(modelo, tipo, incompleto=False):
    numero = len(modelo["expedientes"]) + 1
    e = {
        "id": f"TR-{numero:03d}", "tipo": tipo, "llegada": modelo["reloj"],
        "etapa": 0, "estado": "En cola", "entrada": modelo["reloj"],
        "inicio": None, "restante": 0, "incompleto": incompleto,
        "subsanacion": 0, "fin": None, "historial": []
    }
    modelo["expedientes"].append(e)
    return e["id"]

def avanzar(modelo):
    """1. Devuelve subsanados. 2. Asigna puestos libres FIFO.
    3. Atiende un minuto. 4. Registra salida y siguiente etapa."""
    t = modelo["reloj"]
    expedientes = modelo["expedientes"]

    # El estudiante dispone de 4 minutos ficticios para completar documentos.
    for e in expedientes:
        if e["estado"] == "Observado" and e["subsanacion"] <= t:
            e["historial"].append({"etapa":"Subsanación", "entrada":e["entrada"],
                "inicio":e["entrada"], "salida":t, "espera":0,
                "servicio":t-e["entrada"]})
            e["estado"] = "En cola"
            e["entrada"] = t
            e["etapa"] = 0

    # Cada estación dispone de uno o dos trabajadores.
    for i in range(len(ETAPAS)):
        ocupados = sum(e["estado"]=="En atención" and e["etapa"]==i for e in expedientes)
        cola = [e for e in expedientes if e["etapa"]==i and e["estado"]=="En cola"]
        cola.sort(key=lambda e: (e["entrada"], e["id"]))
        libres = max(0,modelo["capacidades"][i]-ocupados)
        for e in cola[:libres]:
            e["estado"] = "En atención"
            e["inicio"] = t
            e["restante"] = TIEMPOS[e["tipo"]][i]

    # Solo los expedientes que empezaron el minuto en atención progresan.
    for e in expedientes:
        if e["estado"] != "En atención":
            continue
        e["restante"] -= 1
        if e["restante"] > 0:
            continue
        salida = t + 1
        i = e["etapa"]
        e["historial"].append({"etapa":ETAPAS[i], "entrada":e["entrada"],
             "inicio":e["inicio"], "salida":salida,
             "espera":e["inicio"]-e["entrada"], "servicio":salida-e["inicio"]})

        # Una sola subsanación por solicitud incompleta; conserva su ID.
        if i==0 and e["incompleto"]:
            e["incompleto"] = False
            e["estado"] = "Observado"
            e["entrada"] = salida
            e["subsanacion"] = salida + 4
        elif i==len(ETAPAS)-1:
            e["estado"] = "Cerrado"
            e["fin"] = salida
        else:
            e["etapa"] += 1
            e["estado"] = "En cola"
            e["entrada"] = salida
    modelo["reloj"] = t + 1

def avanzar_varios(modelo, minutos):
    for _ in range(minutos):
        avanzar(modelo)

def terminar(modelo):
    for _ in range(5000):
        if all(e["estado"]=="Cerrado" for e in modelo["expedientes"]):
            return True
        avanzar(modelo)
    return False

def indicadores(modelo):
    es = modelo["expedientes"]
    cerrados = [e for e in es if e["estado"]=="Cerrado"]
    duraciones = [e["fin"]-e["llegada"] for e in cerrados]
    etapas = []
    for i, nombre in enumerate(ETAPAS):
        registros = [h for e in es for h in e["historial"] if h["etapa"]==nombre]
        filas = [h["espera"] for h in registros]
        cola = [e for e in es if e["estado"]=="En cola" and e["etapa"]==i]
        # Cuentan las visitas terminadas y la espera acumulada de las colas actuales.
        esperas = filas + [modelo["reloj"]-e["entrada"] for e in cola]
        etapas.append({"Etapa":nombre, "En cola":len(cola),
            "Espera media (min)":round(mean(esperas),1) if esperas else 0.0,
            "Alertas en cola":sum(modelo["reloj"]-e["entrada"]>=ALERTA for e in cola)})
    cuello = max(etapas,key=lambda x:x["Espera media (min)"]) if etapas else None
    return {"ingresados":len(es),"cerrados":len(cerrados),"pendientes":len(es)-len(cerrados),
        "tiempo_medio":round(mean(duraciones),1) if duraciones else None,
        "cuello":cuello["Etapa"] if cuello and cuello["Espera media (min)"]>0 else "Sin espera registrada",
        "etapas":etapas}

def escenario(numero, intervalo, revisores):
    """Comparación reproducible: llegadas y tipos iguales en ambas alternativas."""
    modelo = iniciar(revisores)
    tipos = list(TIEMPOS)
    for i in range(numero):
        registrar(modelo, tipos[i%len(tipos)], incompleto=(i%5==4))
        if i+1 < numero:
            avanzar_varios(modelo,intervalo)
    terminar(modelo)
    return modelo
