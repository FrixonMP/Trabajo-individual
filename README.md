# TA-TAR-02-SUM: Priorización de Requisitos con MoSCoW, Kano y Votación Ponderada

**Asignatura:** Ingeniería de Requerimientos (ISR-401) — Paralelo A 4to nivel  
**Universidad:** Universidad Técnica Estatal de Quevedo  
**Estudiante:** Morán Pilaguano Frixon Fernando   
**Dominio asignado:** Dominio 10 — *Laboratorio clínico: órdenes, muestras y resultados*  
**Fecha límite de commits:** Miércoles 16 de diciembre de 2026, 23:59  

## Estructura del Repositorio

```text
TA-TAR-02/
├── main.tex                     # Documento fuente LaTeX del informe
├── referencias.bib              # Bibliografía en formato IEEE
├── main.pdf                     # Informe compilado final
├── README.md                    # Este archivo con instrucciones de compilación y uso
├── datos/
│   ├── moscow.csv               # 20 requisitos, categoría MoSCoW, esfuerzo en horas y justificación
│   ├── kano_respuestas.csv      # Respuestas completas del cuestionario Kano
│   ├── votacion_ponderada.csv   # Distribución de 100 puntos por cada uno de los 3 votantes
│   ├── calcular_spearman.py     # Script reproducible para rangos promediados, índice Better y Spearman
│   ├── resumen_spearman.csv     # Correlaciones de Spearman generadas por el script
│   └── kano_resumen_requisitos.csv # Conteo por categoría Kano e índice Better por requisito
└── evidencias/
    └── MANIFIESTO.md            # Registro anonimizado de participantes por rol sin datos personales
```

---

## Instrucciones de Compilación (Criterio P2)

### Requisitos previos
* Distribución de LaTeX completa (por ejemplo, **TeX Live**, **MiKTeX** o **MacTeX**).
* Paquetes utilizados: `inputenc`, `fontenc`, `babel` (spanish), `geometry`, `longtable`, `booktabs`, `array`, `hyperref`.
* Compilador: **`pdflatex`** y gestor bibliográfico **`bibtex`**.
* Archivo principal: **`main.tex`**.

### Orden exacto de comandos
Desde una terminal ubicada dentro de la carpeta `TA-TAR-02/`, ejecute:

```bash
pdflatex -interaction=nonstopmode main.tex
bibtex main
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex
```

Esto resolverá todas las citas IEEE desde `referencias.bib` y generará el archivo `main.pdf` sin referencias pendientes (`[?]`).

---

## Reproducibilidad de Cálculos

Para verificar las sumas de puntos (100 por votante), recalcular el índice *Better* de Kano y regenerar los archivos `resumen_spearman.csv` y `kano_resumen_requisitos.csv` a partir de los CSV fuente, ejecute (requiere Python 3.x sin librerías externas):

```bash
python datos/calcular_spearman.py
```

## Declaración de Uso de Inteligencia Artificial

* **Herramienta y versión:** Google Gemini (modelo Gemini 3 Flash, versión de diciembre de 2026).
* **Finalidad de uso:** Apoyo limitado exclusivamente a la revisión ortográfica y gramatical, así como al diagnóstico de errores de compilación en LaTeX.
* **Forma de verificación:** Cotejo directo línea por línea de `main.tex` y `main.pdf`, compilación local con `pdflatex` / `bibtex` y verificación manual de todos los datos y cálculos.
