# TrazaUNH

Proyecto académico de Ingeniería de Sistemas de la Universidad Nacional de Huancavelica, sede Pampas.

## Objetivo
Simular la atención de trámites universitarios, observar el tiempo de espera e identificar en qué etapa se acumulan las solicitudes.

## Funcionamiento
Los expedientes pasan por Recepción, Revisión, Resolución y Notificación. La simulación permite consultar su estado por código y comparar la atención con uno o dos revisores. Los datos y tiempos son ficticios; no es un sistema oficial de la universidad.

## Herramientas
- Python y Streamlit: simulación e interfaz.
- Draw.io: diagrama del proceso.
- AutoCAD: plano conceptual en 2D y modelo en 3D.

## Ejecutar
En la terminal, desde la carpeta del proyecto:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

El archivo `TrazaUNH.zip` contiene la entrega completa con los planos y diagramas editables.

## Vista del plano conceptual
![Plano 2D](TrazaUNH_plano_2D_monocromo.png)
