# Guion de defensa oral del TFM

## Título

Sistema de Lead Scoring para la identificación de oportunidades comerciales en proyectos de infraestructura en Latinoamérica.

## Mensaje central

Este TFM demuestra cómo una empresa industrial puede transformar datos abiertos internacionales en inteligencia comercial accionable mediante un pipeline reproducible de datos y Machine Learning.

## Estructura recomendada de la presentación

### 1. Portada

- Título del TFM.
- Nombre de la estudiante.
- Máster, universidad y tutor/a.

Mensaje oral:

> En este trabajo desarrollo un sistema de Lead Scoring para priorizar oportunidades comerciales en proyectos de infraestructura en Latinoamérica usando datos abiertos del Banco Mundial.

### 2. Problema de negocio

- Empresas industriales necesitan detectar oportunidades antes de que sean evidentes.
- La información pública existe, pero está dispersa.
- Revisar manualmente proyectos no escala.

Mensaje oral:

> El problema no es solo técnico; es comercial. Se busca convertir información pública dispersa en una lista accionable de oportunidades.

### 3. Objetivo del TFM

- Construir un sistema completo de priorización comercial.
- Usar datos abiertos.
- Aplicar Machine Learning supervisado.
- Generar un output útil para negocio.

### 4. Fuentes de datos

- World Bank Projects API.
- World Bank Indicators API.
- Países latinoamericanos seleccionados.

### 5. Arquitectura del sistema

Mostrar figura:

```text
APIs Banco Mundial -> ETL -> Dataset analítico -> Feature layer -> ML -> Oportunidades priorizadas
```

Mensaje oral:

> El proyecto no se limita a entrenar un modelo. Incluye todo el ciclo: extracción, transformación, modelado, validación y salida de negocio.

### 6. Dataset y feature engineering

- 2.368 proyectos históricos.
- 272 oportunidades recientes.
- Variables de país, sector, estado, presupuesto, recencia y contexto macroeconómico.

### 7. Target proxy

Explicar con claridad:

- No hay datos CRM reales.
- Se construye una proxy de alto potencial.
- No predice ventas reales.
- Predice potencial según criterios analíticos de negocio.

Respuesta breve:

> Esta es una limitación reconocida, pero también una decisión metodológica necesaria para formular una primera versión supervisada del sistema.

### 8. Modelos evaluados

Tabla:

| Modelo | Rol |
|---|---|
| Logistic Regression | Modelo interpretable y ganador |
| Decision Tree | Reglas simples |
| Random Forest | Ensamble robusto |
| XGBoost | Modelo avanzado de comparación |

### 9. Resultados del modelo ganador

Mostrar métricas:

- Accuracy: 0,958.
- Precision High: 0,844.
- Recall High: 0,966.
- F1 High: 0,901.
- ROC-AUC: 0,990.
- PR-AUC: 0,965.

Mensaje oral:

> La Regresión Logística obtiene el mejor equilibrio entre rendimiento e interpretabilidad, por eso se selecciona como modelo final.

### 10. Validación metodológica

- Auditoría de leakage.
- No se detecta leakage relevante.
- El target proxy no deriva directamente del scoring heurístico reciente.

Mensaje oral:

> Esta validación es importante porque evita que el modelo aprenda la respuesta a partir de variables filtradas.

### 11. Threshold operativo

Mostrar tabla de thresholds:

| Threshold | High recientes | Precision | Recall | F1 |
|---:|---:|---:|---:|---:|
| 0,50 | 146 | 0,844 | 0,966 | 0,901 |
| 0,70 | 136 | 0,939 | 0,915 | 0,927 |
| 0,90 | 103 | 0,971 | 0,576 | 0,723 |

Mensaje oral:

> Se selecciona 0,70 porque ofrece el mejor equilibrio entre precisión comercial y cobertura.

### 12. Output comercial final

- 136 high.
- 16 medium.
- 120 low.

Mostrar top oportunidades.

### 13. Interpretación de negocio

- Sectores relevantes: agua, energía, transporte, hidro, irrigación.
- Países destacados: Brasil, Colombia, Perú, México, Chile, entre otros.

Mensaje oral:

> El sistema permite priorizar dónde mirar primero, no sustituye la decisión comercial final.

### 14. Limitaciones

- No hay ventas reales.
- Target proxy.
- API pública con limitaciones.
- Falta validación CRM.

Mensaje oral:

> Estas limitaciones no invalidan el trabajo; delimitan su alcance como MVP analítico.

### 15. Conclusión final

Mensaje final:

> El TFM demuestra que los datos abiertos pueden convertirse en una herramienta de inteligencia comercial accionable para empresas industriales, combinando ingeniería de datos, Machine Learning e interpretación de negocio.

## Preguntas difíciles y respuestas breves

### ¿El modelo predice ventas?

No. Predice alto potencial comercial según una variable proxy. Para predecir ventas reales sería necesario integrar datos CRM.

### ¿Por qué Regresión Logística?

Porque obtuvo el mejor rendimiento global y es interpretable. En un contexto aplicado, explicar el modelo es tan importante como optimizar métricas.

### ¿Por qué usar threshold 0,70?

Porque fue el punto con mejor equilibrio entre precision y recall, con F1 de 0,927 y una lista comercial accionable de 136 oportunidades.

### ¿Hay leakage?

No se detectó leakage relevante. Las variables del scoring heurístico no se usaron como features del modelo.

### ¿Qué aportaría una siguiente versión?

Integrar CRM real, validar conversiones, añadir fuentes como IDB y desplegar un dashboard operativo.

