# Sistema de Lead Scoring para la identificación de oportunidades comerciales en proyectos de infraestructura en Latinoamérica

**Trabajo Fin de Máster en Data Science**

**Autora:** [Nombre de la estudiante]  
**Tutor/a:** [Nombre del tutor/a]  
**Universidad:** [Nombre de la universidad]  
**Curso académico:** [Curso]  
**Fecha:** [Fecha de entrega]

---

## Resumen

El presente Trabajo Fin de Máster desarrolla un sistema de *Lead Scoring* orientado a la identificación y priorización de oportunidades comerciales en proyectos de infraestructura en Latinoamérica. El caso de uso se plantea desde la perspectiva de una empresa industrial del sector de maquinaria pesada, cimentación y perforación, interesada en detectar señales tempranas de inversión en infraestructuras a partir de datos abiertos internacionales.

Para ello, se ha diseñado e implementado un pipeline completo de datos basado en información pública del Banco Mundial. El sistema realiza la extracción de proyectos desde la *World Bank Projects API*, incorpora indicadores macroeconómicos, transforma y consolida la información en un dataset analítico histórico, genera variables comerciales y entrena modelos de Machine Learning supervisado para priorizar oportunidades recientes.

La principal dificultad metodológica del proyecto es la ausencia de una variable real de conversión comercial, como oportunidades ganadas, ventas cerradas o información CRM. Para resolver este problema, se define una variable objetivo *proxy* basada en criterios de negocio observables: estado del proyecto, país, sector, presupuesto, recencia y disponibilidad de contexto macroeconómico. Esta aproximación permite formular el problema como una clasificación supervisada, manteniendo explícita la limitación de que el modelo identifica alto potencial comercial según una definición analítica, no ventas reales observadas.

Se compararon cuatro modelos: Regresión Logística, Árbol de Decisión, Random Forest y XGBoost. El modelo con mejor equilibrio entre rendimiento e interpretabilidad fue la Regresión Logística, con una *accuracy* de 0,958, *precision* para la clase *high* de 0,844, *recall* de 0,966, F1 de 0,901, ROC-AUC de 0,990 y PR-AUC de 0,965. Posteriormente, se realizó una auditoría metodológica de posibles fugas de información (*data leakage*), sin detectarse leakage relevante, y se calibró el umbral operativo de clasificación, seleccionando un *threshold* de 0,70 por su equilibrio entre precisión comercial y cobertura.

El resultado final es una tabla de oportunidades recientes priorizadas mediante Machine Learning, con 136 oportunidades clasificadas como alta prioridad, 16 como prioridad media y 120 como baja prioridad. El sistema demuestra cómo los datos abiertos pueden transformarse en inteligencia comercial accionable para apoyar decisiones de prospección en mercados de infraestructura.

**Palabras clave:** Lead Scoring, Machine Learning, datos abiertos, Banco Mundial, infraestructura, Latinoamérica, inteligencia comercial, Regresión Logística.

---

## Abstract

This Master's Thesis develops a Lead Scoring system aimed at identifying and prioritizing commercial opportunities in infrastructure projects across Latin America. The use case is framed from the perspective of an industrial company operating in the heavy machinery, foundation, and drilling sector, interested in detecting early investment signals from international open data sources.

The project implements a complete data pipeline based on public information from the World Bank. The system extracts project data from the World Bank Projects API, incorporates macroeconomic indicators, transforms and consolidates the information into a historical analytical dataset, generates business-oriented features, and trains supervised Machine Learning models to prioritize recent opportunities.

The main methodological challenge is the lack of a real commercial conversion target, such as closed sales, won opportunities, or CRM data. To address this limitation, a proxy target is defined using observable business criteria: project status, country, sector, budget, recency, and macroeconomic context availability. This makes it possible to formulate the problem as a supervised classification task, while explicitly acknowledging that the model identifies high commercial potential according to an analytical definition rather than observed sales outcomes.

Four models were compared: Logistic Regression, Decision Tree, Random Forest, and XGBoost. Logistic Regression achieved the best balance between performance and interpretability, with an accuracy of 0.958, high-class precision of 0.844, recall of 0.966, F1-score of 0.901, ROC-AUC of 0.990, and PR-AUC of 0.965. A subsequent leakage audit found no relevant data leakage, and the operational classification threshold was calibrated, selecting 0.70 as the recommended threshold due to its balance between commercial precision and coverage.

The final output is a Machine Learning-based prioritized opportunity table, classifying 136 recent opportunities as high priority, 16 as medium priority, and 120 as low priority. The system demonstrates how open data can be transformed into actionable commercial intelligence to support prospecting decisions in infrastructure markets.

**Keywords:** Lead Scoring, Machine Learning, open data, World Bank, infrastructure, Latin America, commercial intelligence, Logistic Regression.

---

# Índice recomendado

1. Introducción  
2. Contexto y antecedentes  
3. Objetivos  
4. Materiales y métodos  
5. Desarrollo del sistema  
6. Resultados  
7. Discusión  
8. Conclusiones  
9. Limitaciones y futuras líneas de trabajo  
10. Bibliografía  
11. Anexos  

---

# 1. Introducción

## 1.1 Contexto del problema

La identificación temprana de oportunidades comerciales es una actividad crítica para empresas industriales que operan en mercados B2B complejos. En sectores como maquinaria pesada, cimentación, perforación o equipamiento para grandes obras, las oportunidades comerciales suelen estar asociadas a proyectos de infraestructura de gran escala, financiados por organismos públicos, bancos multilaterales o instituciones internacionales de desarrollo.

En este contexto, el acceso a información temprana sobre proyectos de infraestructura puede convertirse en una ventaja competitiva. Conocer qué países están impulsando nuevas inversiones, qué sectores concentran mayor actividad, qué proyectos se encuentran activos o en fase de preparación y qué presupuestos están asociados a cada iniciativa permite orientar mejor los esfuerzos comerciales, priorizar mercados y anticipar necesidades de maquinaria, servicios o soluciones técnicas.

Sin embargo, esta información suele encontrarse dispersa, con estructuras heterogéneas y en formatos no directamente preparados para análisis comercial. Muchas empresas dependen de fuentes internas, conocimiento experto o procesos manuales de prospección, lo que puede generar ineficiencias, sesgos subjetivos y dificultades para escalar la toma de decisiones.

El presente trabajo aborda este problema mediante el diseño de un sistema de *Lead Scoring* basado en datos abiertos internacionales. En lugar de depender exclusivamente de datos internos de ventas, el proyecto explora cómo una empresa industrial podría utilizar información pública del Banco Mundial para construir una capa analítica de priorización comercial.

## 1.2 Motivación del trabajo

La motivación principal del TFM es demostrar que los datos abiertos pueden utilizarse como fuente de inteligencia comercial avanzada. Organismos como el Banco Mundial publican información estructurada sobre proyectos financiados o supervisados en distintos países, incluyendo datos sobre sector, estado, presupuesto, localización, fechas y documentación asociada. Esta información, si se procesa adecuadamente, puede transformarse en señales relevantes para identificar oportunidades de negocio.

Desde la perspectiva de Data Science, el proyecto resulta especialmente interesante porque combina varias dimensiones:

- Ingeniería de datos para extraer, limpiar y transformar información procedente de APIs públicas.
- Análisis exploratorio para comprender patrones de inversión, países y sectores.
- Feature engineering para traducir variables técnicas en señales comerciales.
- Machine Learning supervisado con una variable objetivo proxy.
- Interpretabilidad del modelo para conectar resultados técnicos con decisiones de negocio.

El valor del proyecto no reside únicamente en entrenar un modelo, sino en desarrollar un sistema completo que transforma datos públicos dispersos en una herramienta de priorización comercial reproducible.

## 1.3 Relevancia para empresas industriales

Las empresas industriales que venden maquinaria pesada, equipos de perforación o soluciones para cimentación necesitan anticiparse al ciclo comercial de los proyectos. En muchos casos, cuando una obra ya está licitada o adjudicada, parte de las decisiones técnicas y de compra ya han sido condicionadas. Por ello, detectar señales tempranas de inversión permite orientar acciones comerciales con mayor anticipación.

Un sistema como el desarrollado en este TFM puede aportar valor en varias áreas:

- Priorización de países con mayor actividad en infraestructura.
- Identificación de sectores relevantes, como agua, energía, transporte, hidro, carreteras o irrigación.
- Detección de proyectos activos o recientemente actualizados.
- Construcción de rankings de oportunidades según potencial comercial.
- Generación de inputs para equipos comerciales, marketing B2B o desarrollo de negocio.

De este modo, el proyecto se sitúa en la intersección entre Data Science, inteligencia comercial y estrategia de internacionalización.

## 1.4 Estructura de la memoria

La memoria se organiza en diez capítulos principales. Tras esta introducción, el capítulo 2 presenta el contexto y los antecedentes relacionados con Lead Scoring, datos abiertos y Machine Learning aplicado a entornos B2B. El capítulo 3 define los objetivos del trabajo. El capítulo 4 describe los materiales y métodos utilizados, incluyendo fuentes de datos, pipeline ETL, construcción del target proxy y modelos evaluados. El capítulo 5 explica el desarrollo técnico del sistema. El capítulo 6 presenta los resultados obtenidos. El capítulo 7 discute la interpretación técnica y de negocio. El capítulo 8 recoge las conclusiones. El capítulo 9 expone limitaciones y futuras líneas de trabajo. Finalmente, se incluyen bibliografía y anexos técnicos.

---

# 2. Contexto y antecedentes

## 2.1 Lead Scoring en entornos B2B

El *Lead Scoring* es una técnica utilizada para asignar una puntuación a clientes potenciales u oportunidades comerciales en función de su probabilidad de interés, conversión o valor esperado. En contextos B2C, suele apoyarse en grandes volúmenes de datos de comportamiento digital. En entornos B2B industriales, sin embargo, el proceso es más complejo, ya que las oportunidades suelen estar asociadas a ciclos de venta largos, múltiples decisores, proyectos de alto valor y señales de mercado menos frecuentes.

En una empresa industrial, un lead no siempre es una persona o una empresa concreta, sino que puede ser un proyecto, una licitación, una inversión pública o una iniciativa de infraestructura. Por ello, el scoring debe adaptarse al contexto: no se trata únicamente de predecir una conversión individual, sino de priorizar oportunidades donde exista una combinación favorable de país, sector, presupuesto, estado y momento temporal.

## 2.2 Datos abiertos para inteligencia comercial

Los datos abiertos son una fuente cada vez más relevante para el análisis económico y comercial. Instituciones como el Banco Mundial, el Banco Interamericano de Desarrollo, Naciones Unidas o bancos regionales publican información sobre proyectos, indicadores macroeconómicos, inversiones y programas de desarrollo.

En este trabajo, los datos abiertos se utilizan como sustituto parcial de información comercial privada. Aunque no permiten conocer directamente si una empresa ganará una venta, sí permiten identificar señales del entorno que pueden ser útiles para orientar esfuerzos comerciales. Esta aproximación es especialmente valiosa cuando no se dispone de datos CRM históricos o cuando se quiere explorar nuevos mercados.

## 2.3 Proyectos de infraestructura en Latinoamérica

Latinoamérica presenta una demanda estructural de inversión en infraestructura, especialmente en sectores como transporte, agua y saneamiento, energía, gestión urbana, irrigación y resiliencia climática. Estos sectores son relevantes para empresas de maquinaria pesada, cimentación y perforación, ya que suelen requerir obras civiles, equipamiento especializado y servicios técnicos.

Los proyectos financiados o documentados por el Banco Mundial ofrecen una ventana útil para analizar esta actividad. Aunque no todos los proyectos generan oportunidades directas para una empresa concreta, sí constituyen una fuente estructurada para detectar patrones de inversión y priorizar mercados.

## 2.4 Machine Learning aplicado a priorización comercial

El Machine Learning permite identificar patrones en datos históricos y aplicarlos a nuevos casos. En lead scoring, los modelos supervisados suelen entrenarse con una variable objetivo que indica conversión, compra, oportunidad ganada o cualificación comercial. Sin embargo, en muchos proyectos académicos o etapas iniciales de madurez analítica, dicha variable no está disponible.

En esos casos, puede utilizarse una variable objetivo proxy, construida a partir de conocimiento experto y señales observables. Esta estrategia no sustituye una validación comercial real, pero permite desarrollar una primera versión analítica del sistema, comparar modelos y evaluar su utilidad potencial.

## 2.5 Limitaciones habituales en ausencia de datos CRM

La ausencia de datos CRM es una limitación importante. Sin información de ventas reales, el modelo no puede afirmar que predice conversión comercial. En cambio, predice alto potencial según una definición analítica. Esta distinción es fundamental para la validez metodológica del TFM.

Por ello, el presente trabajo no se plantea como un modelo definitivo de predicción de ventas, sino como un MVP analítico de priorización comercial basado en datos abiertos y criterios de negocio.

---

# 3. Objetivos

## 3.1 Objetivo general

El objetivo general del TFM es diseñar, implementar y validar un sistema de *Lead Scoring* basado en datos abiertos y Machine Learning para identificar y priorizar oportunidades comerciales en proyectos de infraestructura en Latinoamérica.

## 3.2 Objetivos específicos

Los objetivos específicos son:

1. Extraer datos de proyectos del Banco Mundial e indicadores macroeconómicos relevantes.
2. Construir un pipeline ETL reproducible para consolidar la información.
3. Generar un dataset analítico histórico para análisis y entrenamiento.
4. Construir una capa de features comerciales aplicable a proyectos recientes.
5. Definir una variable objetivo proxy defendible académicamente.
6. Entrenar y comparar modelos supervisados de clasificación.
7. Seleccionar un modelo final equilibrando rendimiento e interpretabilidad.
8. Auditar posibles fugas de información metodológica.
9. Calibrar un threshold operativo para uso comercial.
10. Generar una tabla final de oportunidades priorizadas para reporting y dashboard.

## 3.3 Alcance del proyecto

El alcance del proyecto incluye la extracción, transformación, modelado y generación de outputs a partir de datos del Banco Mundial. El sistema se centra en países latinoamericanos seleccionados y en proyectos que puedan contener señales relevantes para sectores de infraestructura.

No forma parte del alcance la integración con sistemas CRM reales, la validación con ventas observadas ni el despliegue productivo del sistema en una plataforma empresarial. Estas actividades se plantean como futuras líneas de trabajo.

## 3.4 Preguntas de investigación

El trabajo busca responder las siguientes preguntas:

- ¿Es posible utilizar datos abiertos del Banco Mundial para construir una capa de inteligencia comercial?
- ¿Puede un modelo supervisado con target proxy priorizar oportunidades de infraestructura de forma defendible?
- ¿Qué variables explican mejor el alto potencial comercial en este contexto?
- ¿Qué modelo ofrece mejor equilibrio entre rendimiento e interpretabilidad?
- ¿Cómo debe calibrarse el threshold para convertir probabilidades en una lista comercial accionable?

---

# 4. Materiales y métodos

## 4.1 Arquitectura general del sistema

El sistema se diseñó como un pipeline modular de datos y Machine Learning. La arquitectura sigue una lógica de capas:

1. Extracción de datos desde APIs públicas.
2. Almacenamiento de datos raw.
3. Transformación y limpieza.
4. Enriquecimiento con indicadores macroeconómicos.
5. Construcción del dataset analítico.
6. Generación de features comerciales.
7. Entrenamiento y comparación de modelos.
8. Inferencia sobre proyectos recientes.
9. Exportación de oportunidades priorizadas.

**Figura recomendada:** arquitectura completa del pipeline.

## 4.2 Fuentes de datos

La fuente principal del proyecto es el Banco Mundial. Se utilizaron dos tipos de información:

| Fuente | Descripción | Uso en el proyecto |
|---|---|---|
| World Bank Projects API | Información de proyectos financiados o documentados por el Banco Mundial | Extracción de proyectos históricos y recientes |
| World Bank Indicators API | Indicadores macroeconómicos por país y año | Enriquecimiento con PIB, población y PIB per cápita |

Los países incluidos fueron Brasil, México, Colombia, Perú, Chile, Argentina, Panamá, Uruguay, Paraguay, Venezuela, Ecuador y Bolivia.

## 4.3 Pipeline ETL

El pipeline ETL se implementó en Python y se estructuró en módulos de extracción, transformación, features, modelado y carga de outputs. La extracción descarga información por país y fuente, mientras que la transformación normaliza estructuras, elimina duplicados, tipifica variables y construye datasets intermedios y procesados.

El dataset histórico consolidado se almacena en:

`data/processed/projects_analytics.csv`

Este archivo contiene 2.368 proyectos y 46 variables, y constituye la base principal para el análisis exploratorio y el entrenamiento del modelo.

## 4.4 Datasets finales del proyecto

| Dataset | Ruta | Descripción | Uso |
|---|---|---|---|
| Dataset analítico histórico | `data/processed/projects_analytics.csv` | 2.368 proyectos consolidados | EDA y entrenamiento |
| Dataset reciente | `data/processed/projects_recent.csv` | Proyectos recientes detectados | Universo actual de oportunidades |
| Feature layer comercial | `data/processed/sales_features_worldbank.csv` | Variables comerciales para proyectos recientes | Inferencia ML |
| Output ML final | `data/processed/sales_opportunities_worldbank_ml.csv` | Oportunidades priorizadas por ML | Reporting y dashboard |

## 4.5 Feature engineering comercial

La fase de feature engineering traduce variables de proyectos en señales comerciales. Entre las variables utilizadas se encuentran:

- País del proyecto.
- Sector principal.
- Estado del proyecto.
- Año de aprobación.
- Año de actualización.
- Presupuesto total.
- Compromiso financiero.
- Antigüedad aproximada del proyecto.
- Señales relacionadas con sectores de infraestructura.

El objetivo de esta fase es transformar datos administrativos en variables útiles para priorización comercial.

## 4.6 Definición de variable objetivo proxy

La principal dificultad metodológica del proyecto es que no se dispone de una variable real de conversión comercial. No existe información sobre ventas ganadas, oportunidades cualificadas por un equipo comercial o contratos adjudicados a una empresa concreta.

Para formular el problema como clasificación supervisada, se construyó una variable objetivo proxy denominada `lead_high_value`. Esta variable identifica proyectos de alto potencial según un `business_proxy_score`, calculado a partir de criterios de negocio observables:

- Estado del proyecto.
- País estratégico.
- Sector de infraestructura.
- Magnitud económica.
- Recencia.
- Actualización reciente.
- Disponibilidad de contexto macroeconómico.
- Documentación disponible.

El target proxy se definió como el 20% superior del `business_proxy_score` histórico. Esta decisión permite generar una clase positiva suficientemente representativa para el entrenamiento, sin afirmar que se trata de conversiones comerciales reales.

Es importante destacar que el target proxy no deriva directamente del scoring heurístico reciente ni de variables como `commercial_score` o `commercial_priority`. La auditoría posterior no detectó leakage relevante.

## 4.7 Preparación de datos para modelado

La preparación para Machine Learning incluyó:

- Análisis de nulos.
- Imputación de variables numéricas mediante mediana.
- Imputación de variables categóricas como `Unknown`.
- Revisión de outliers en variables presupuestarias.
- Transformación logarítmica de importes.
- One Hot Encoding de variables categóricas.
- Escalado para Regresión Logística.
- Partición train/test estratificada.
- Eliminación de identificadores, textos libres y variables con riesgo de leakage.

## 4.8 Modelos evaluados

Se evaluaron cuatro modelos:

| Modelo | Justificación |
|---|---|
| Regresión Logística | Modelo interpretable, robusto y adecuado como baseline profesional |
| Árbol de Decisión | Modelo no lineal e interpretable mediante reglas |
| Random Forest | Ensamble robusto para datos tabulares |
| XGBoost | Modelo avanzado de boosting para comparación de rendimiento |

## 4.9 Métricas de evaluación

En un problema de lead scoring, la *accuracy* no es suficiente, ya que la clase de alto valor puede ser minoritaria. Por ello, se priorizaron:

- Precision para la clase high.
- Recall para la clase high.
- F1-score para la clase high.
- ROC-AUC.
- PR-AUC.

La precision mide la calidad de las oportunidades clasificadas como high. El recall mide la capacidad del modelo para no perder oportunidades relevantes. El F1-score equilibra ambas perspectivas.

## 4.10 Validación metodológica y leakage

Se realizó una auditoría específica para detectar posibles fugas de información. Se revisó si el target proxy había sido construido directa o indirectamente desde el scoring heurístico reciente y si las variables usadas en entrenamiento contenían columnas como `commercial_score`, `commercial_priority` o componentes `score_*`.

La conclusión fue que no se detectó leakage relevante. El target proxy comparte lógica de negocio con el scoring heurístico, pero no deriva directamente de él y no se utilizaron variables del scoring final como features del modelo.

## 4.11 Selección de threshold operativo

El modelo genera probabilidades de alto potencial comercial. Para convertir estas probabilidades en categorías operativas se evaluaron distintos thresholds: 0,50, 0,60, 0,70, 0,80 y 0,90.

El threshold 0,70 fue seleccionado como umbral operativo recomendado, al ofrecer el mejor equilibrio entre precisión y recall, con un F1 de 0,927. La política final es:

- High si probabilidad >= 0,70.
- Medium si 0,40 <= probabilidad < 0,70.
- Low si probabilidad < 0,40.

---

# 5. Desarrollo del sistema

## 5.1 Extracción desde World Bank API

La extracción se realizó mediante scripts Python que consultan las APIs del Banco Mundial. El proceso descarga información de proyectos por país y obtiene indicadores macroeconómicos relevantes. Los datos raw se almacenan en carpetas separadas por fuente y tipo de información.

Durante la extracción se detectaron limitaciones de paginación en la API de proyectos. Para mitigar este problema, se aplicaron reintentos, paginación por offsets y deduplicación por identificador de proyecto.

## 5.2 Transformación y enriquecimiento macroeconómico

La fase de transformación convierte los registros JSON en estructuras tabulares, normaliza nombres de columnas, tipifica variables temporales y numéricas, y genera datasets intermedios. Posteriormente, los proyectos se enriquecen con indicadores macroeconómicos por país y año.

Los indicadores utilizados fueron:

- PIB.
- Población.
- PIB per cápita.

## 5.3 Generación de oportunidades recientes

El sistema identifica proyectos recientes a partir de criterios de recencia, estado y actualización. Este universo reciente constituye la base sobre la que se aplica el modelo final para producir oportunidades comerciales priorizadas.

## 5.4 Entrenamiento del modelo supervisado

El entrenamiento se realizó sobre el dataset histórico `projects_analytics.csv`. Tras construir la variable objetivo proxy y preparar las features, se entrenaron cuatro modelos supervisados. La Regresión Logística resultó ser el modelo ganador por su combinación de rendimiento e interpretabilidad.

## 5.5 Scoring final de oportunidades

El modelo ganador se aplicó sobre `sales_features_worldbank.csv`, generando una probabilidad de alto potencial para cada oportunidad reciente. Posteriormente, se aplicó el threshold operativo de 0,70 para clasificar las oportunidades en high, medium y low.

## 5.6 Outputs para reporting y dashboard

El output principal del sistema es:

`data/processed/sales_opportunities_worldbank_ml.csv`

Este archivo contiene:

- Identificador del proyecto.
- Nombre del proyecto.
- País.
- Sector.
- Estado.
- Probabilidad ML.
- Score comercial ML.
- Prioridad ML.
- Threshold operativo.
- Indicador booleano de high operacional.

---

# 6. Resultados

## 6.1 Descripción del dataset final

El dataset histórico consolidado contiene 2.368 proyectos y 46 variables. El universo reciente contiene 272 oportunidades sobre las que se aplica el modelo final.

| Elemento | Valor |
|---|---:|
| Proyectos históricos | 2.368 |
| Variables históricas | 46 |
| Oportunidades recientes | 272 |
| Países analizados | 12 |
| Modelos comparados | 4 |

## 6.2 Resultados del análisis exploratorio

El análisis exploratorio permitió identificar la distribución de proyectos por país, sector, estado y año de aprobación. Brasil, México, Colombia, Argentina y Perú concentran un volumen relevante de proyectos históricos. En términos sectoriales, aparecen áreas relacionadas con administración pública, agricultura, carreteras, agua, energía e infraestructura urbana.

**Figuras recomendadas:**

- Proyectos por país.
- Proyectos por sector.
- Proyectos por año de aprobación.
- Distribución de importes.
- Heatmap de correlación.

## 6.3 Comparación de modelos

Los resultados de la comparación de modelos fueron los siguientes:

| Modelo | Accuracy | Precision High | Recall High | F1 High | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|
| Logistic Regression | 0,958 | 0,844 | 0,966 | 0,901 | 0,990 | 0,965 |
| XGBoost | 0,916 | 0,736 | 0,898 | 0,809 | 0,971 | 0,928 |
| Random Forest | 0,858 | 0,600 | 0,864 | 0,708 | 0,950 | 0,854 |
| Decision Tree | 0,764 | 0,455 | 0,949 | 0,615 | 0,899 | 0,644 |

La Regresión Logística obtuvo el mejor rendimiento global, destacando especialmente en F1, ROC-AUC y PR-AUC. Aunque XGBoost también obtuvo resultados elevados, la Regresión Logística presenta una ventaja adicional de interpretabilidad.

## 6.4 Interpretabilidad del modelo ganador

Las variables más relevantes del modelo están asociadas a:

- Estado activo del proyecto.
- Sectores de agua y saneamiento.
- Hidro.
- Irrigación y drenaje.
- Carreteras.
- Energía y transmisión.
- Países como México, Colombia, Brasil, Perú y Chile.

Esta interpretación es coherente con el caso de uso empresarial, ya que los sectores identificados están vinculados a proyectos donde puede existir demanda de maquinaria pesada, cimentación, perforación o servicios técnicos industriales.

## 6.5 Validación de leakage

La auditoría metodológica concluyó que no existe leakage relevante. El dataset histórico no contiene columnas del scoring heurístico reciente y las features usadas por el modelo no incluyen `commercial_score`, `commercial_priority`, `score_*` ni la target proxy.

La limitación metodológica reconocida es que el target proxy comparte lógica de negocio con el sistema heurístico, pero no deriva directamente de sus columnas ni introduce fuga directa de la respuesta.

## 6.6 Calibración del threshold

La evaluación de thresholds fue la siguiente:

| Threshold | High recientes | Precision | Recall | F1 |
|---:|---:|---:|---:|---:|
| 0,50 | 146 | 0,844 | 0,966 | 0,901 |
| 0,60 | 141 | 0,882 | 0,949 | 0,914 |
| 0,70 | 136 | 0,939 | 0,915 | 0,927 |
| 0,80 | 127 | 0,960 | 0,814 | 0,881 |
| 0,90 | 103 | 0,971 | 0,576 | 0,723 |

El threshold 0,70 se seleccionó como escenario balanceado. Aunque thresholds superiores aumentan la precisión, reducen excesivamente el recall. Por el contrario, thresholds inferiores aumentan la cobertura, pero generan una lista menos precisa. El umbral 0,70 ofrece el mejor equilibrio para un uso comercial inicial.

## 6.7 Output comercial final

La clasificación final de oportunidades recientes fue:

| Prioridad ML | Número de oportunidades |
|---|---:|
| High | 136 |
| Medium | 16 |
| Low | 120 |

Este resultado proporciona una lista priorizada de oportunidades comerciales. Las oportunidades high representan proyectos que, según el modelo, presentan mayor potencial comercial en función de las señales históricas y de negocio aprendidas.

## 6.8 Lectura de negocio por país y sector

Los resultados muestran que el modelo otorga relevancia a países con alto volumen de proyectos o con señales sectoriales alineadas con infraestructura. Brasil destaca por volumen absoluto, mientras que otros países como Perú, Colombia, Argentina y Ecuador presentan oportunidades relevantes en sectores específicos.

Desde el punto de vista sectorial, agua, energía, transporte, hidro, irrigación y carreteras aparecen como áreas especialmente relevantes. Esta lectura es coherente con el posicionamiento de una empresa industrial orientada a maquinaria pesada y soluciones para grandes proyectos de infraestructura.

---

# 7. Discusión

## 7.1 Valor del sistema para la toma de decisiones

El sistema desarrollado permite transformar datos abiertos en una capa de inteligencia comercial. En lugar de revisar manualmente cientos de proyectos, una empresa puede utilizar el ranking generado para priorizar el análisis de oportunidades con mayor potencial.

El valor del sistema no reside únicamente en la predicción, sino en estructurar información dispersa, enriquecerla, generar variables comerciales y convertirla en una salida accionable.

## 7.2 Comparación entre scoring heurístico y Machine Learning

El scoring heurístico inicial permitió construir una primera aproximación basada en reglas explícitas. La fase de Machine Learning aporta una evolución metodológica, ya que permite aprender patrones a partir del histórico y comparar modelos con métricas objetivas.

El modelo ML identifica oportunidades que el scoring heurístico clasificaba como medium o low, pero que presentan patrones similares a los proyectos de alto potencial histórico. Esto sugiere que el enfoque supervisado puede ampliar la capacidad de detección, aunque siempre bajo la limitación de trabajar con target proxy.

## 7.3 Interpretabilidad frente a rendimiento

La selección de Regresión Logística se justifica por el equilibrio entre rendimiento e interpretabilidad. En contextos de negocio, especialmente cuando el modelo debe ser entendido por usuarios no técnicos, la explicabilidad resulta fundamental.

Aunque modelos más complejos como XGBoost pueden ser atractivos, en este caso no superaron a la Regresión Logística y ofrecen menor transparencia. Por tanto, la elección del modelo ganador es coherente tanto técnica como empresarialmente.

## 7.4 Implicaciones para una empresa industrial

Para una empresa de maquinaria pesada, el sistema puede servir como herramienta de prospección temprana. El equipo comercial podría revisar periódicamente el output, filtrar por país o sector, analizar los proyectos high y preparar acciones comerciales más focalizadas.

Además, el sistema podría integrarse en un dashboard o CRM en fases posteriores, permitiendo actualizar oportunidades a medida que se publiquen nuevos proyectos o se modifiquen los existentes.

---

# 8. Conclusiones

## 8.1 Conclusiones técnicas

El trabajo ha permitido construir un pipeline completo y reproducible que extrae, transforma, enriquece y modela datos abiertos del Banco Mundial. Se ha generado un dataset histórico de 2.368 proyectos y una capa de oportunidades recientes de 272 registros.

Desde el punto de vista de Machine Learning, se ha formulado un problema supervisado mediante una variable objetivo proxy y se han comparado cuatro modelos. La Regresión Logística obtuvo el mejor rendimiento global, con una *accuracy* de 0,958, F1 para la clase high de 0,901, ROC-AUC de 0,990 y PR-AUC de 0,965.

## 8.2 Conclusiones de negocio

El sistema final permite priorizar oportunidades comerciales en proyectos de infraestructura latinoamericanos. Con el threshold operativo de 0,70, se identifican 136 oportunidades de alta prioridad, 16 de prioridad media y 120 de baja prioridad.

Las variables más relevantes están alineadas con sectores de interés para empresas industriales: agua, energía, transporte, hidro, irrigación y carreteras. Esto refuerza la coherencia de negocio del modelo.

## 8.3 Contribución del TFM

La principal contribución del TFM es demostrar que los datos abiertos internacionales pueden convertirse en una herramienta de inteligencia comercial avanzada. El proyecto no se limita a entrenar un modelo, sino que desarrolla un sistema integral que conecta fuentes públicas, ingeniería de datos, feature engineering, Machine Learning, validación metodológica y generación de outputs accionables.

En síntesis, el trabajo demuestra que la analítica avanzada puede ayudar a empresas industriales a anticipar oportunidades comerciales en mercados internacionales de infraestructura.

---

# 9. Limitaciones y futuras líneas de trabajo

## 9.1 Limitaciones de datos

La principal limitación es la ausencia de datos reales de conversión comercial. No se dispone de información CRM, ventas ganadas, oportunidades cualificadas o contratos cerrados. Por ello, el modelo no predice ventas reales, sino alto potencial comercial según una definición proxy.

También existen limitaciones asociadas a la API del Banco Mundial, especialmente en términos de estabilidad de paginación, cobertura y completitud de algunos campos.

## 9.2 Limitaciones metodológicas

El target proxy comparte lógica de negocio con el sistema heurístico, aunque no deriva directamente del scoring reciente ni introduce leakage relevante. Esta aproximación es válida como MVP académico y analítico, pero debería sustituirse por una variable real en un entorno empresarial maduro.

Además, la validación del modelo se realiza sobre la propia definición proxy, por lo que las métricas deben interpretarse como rendimiento respecto a esa definición, no como rendimiento comercial real.

## 9.3 Limitaciones operativas

El sistema genera oportunidades priorizadas, pero no automatiza acciones comerciales ni integra información cualitativa de mercado. La decisión final debería complementarse con análisis experto, revisión documental y conocimiento local.

## 9.4 Futuras líneas de trabajo

Las principales líneas futuras son:

- Integrar datos CRM reales.
- Incorporar datos del Banco Interamericano de Desarrollo.
- Desarrollar un dashboard interactivo.
- Automatizar actualizaciones periódicas.
- Añadir feedback comercial al modelo.
- Evaluar modelos calibrados con ventas observadas.
- Incorporar técnicas de explicabilidad adicionales.

---

# 10. Bibliografía inicial recomendada

Esta sección debe completarse con el formato exigido por la universidad. Referencias recomendadas:

- World Bank. World Bank Projects API Documentation.
- World Bank. World Development Indicators.
- Hastie, Tibshirani y Friedman. *The Elements of Statistical Learning*.
- James, Witten, Hastie y Tibshirani. *An Introduction to Statistical Learning*.
- scikit-learn documentation. Model evaluation and Logistic Regression.
- Chen y Guestrin. XGBoost: A Scalable Tree Boosting System.
- Literatura sobre Lead Scoring B2B y Machine Learning aplicado a ventas.
- Artículos sobre data leakage y validación de modelos predictivos.

---

# 11. Anexos propuestos

## Anexo A. Estructura del repositorio

Incluir captura o tabla con la estructura final del proyecto.

## Anexo B. Diccionario de datos

Incluir el diccionario extendido de variables principales.

## Anexo C. Fuentes de datos

Documentar endpoints, países e indicadores utilizados.

## Anexo D. Resultados EDA

Incluir gráficos principales del análisis exploratorio.

## Anexo E. Comparación completa de modelos

Incluir métricas y visualizaciones exportadas.

## Anexo F. Auditoría de leakage

Incluir tabla de auditoría y conclusión metodológica.

## Anexo G. Evaluación de thresholds

Incluir evaluación de thresholds y justificación de 0,70.

## Anexo H. Top oportunidades comerciales

Incluir top 25 oportunidades ML.

## Anexo I. Fragmentos de código relevante

Incluir solo fragmentos clave: target proxy, pipeline de preprocesamiento, entrenamiento y export final.

---

# Figuras y tablas pendientes de insertar

## Figuras

1. Arquitectura general del sistema.
2. Pipeline ETL.
3. Proyectos por país.
4. Proyectos por sector.
5. Proyectos por año.
6. Distribución del target proxy.
7. Comparación de modelos.
8. Matriz de confusión.
9. Curva ROC.
10. Curva Precision-Recall.
11. Feature importance.
12. Distribución del score ML.
13. Distribución final high/medium/low.
14. Comparación heurístico vs ML.
15. Threshold trade-off.

## Tablas

1. Fuentes de datos.
2. Países analizados.
3. Datasets finales.
4. Variables principales.
5. Variables incluidas y excluidas del modelo.
6. Modelos comparados.
7. Métricas finales.
8. Evaluación de thresholds.
9. Output comercial final.
10. Top oportunidades.
11. Limitaciones y mitigaciones.

