# 🌱 Agente RAG Local con ChromaDB y Ollama

Sistema de preguntas y respuestas sobre cultivo de plantas que funciona 100% en local sin generar gastos.

## 🎯 Características

- **RAG (Retrieval Augmented Generation)**: Recupera información relevante de documentos antes de generar respuestas
- **ChromaDB**: Base de datos vectorial para almacenar embeddings de documentos
- **Ollama**: Motor de inferencia local para LLMs (sin costos)
- **Interfaz de terminal**: Simple y fácil de usar
- **100% Local**: No requiere internet ni APIs de pago

## 📋 Requisitos Previos

### 1. Instalar Python 3.8+

```bash
python --version  # Verificar versión
```

### 2. Instalar Ollama

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**macOS:**
```bash
brew install ollama
```

**Windows:**
Descarga desde https://ollama.ai/download

### 3. Descargar un modelo de Ollama

```bash
# Iniciar el servicio de Ollama (si no está corriendo)
ollama serve

# En otra terminal, descargar el modelo (recomendado: ligero y eficiente)
ollama pull llama3.2

# Alternativas si quieres otros modelos:
# ollama pull mistral
# ollama pull llama2
# ollama pull phi3
```

## 🚀 Instalación

### 1. Clonar o descargar este proyecto

```bash
cd agente_rag_local
```

### 2. Crear entorno virtual (recomendado)

```bash
python -m venv venv

# Activar en Linux/Mac:
source venv/bin/activate

# Activar en Windows:
venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

**Nota:** La primera vez, se descargarán modelos de embeddings (~80MB). Esto ocurre automáticamente.

## 📂 Estructura del Proyecto

```
agente_rag_local/
├── agente_rag.py           # Código principal del agente
├── requirements.txt        # Dependencias Python
├── README.md              # Este archivo
├── documentos/            # Documentos de conocimiento
│   ├── tomates.txt
│   ├── hierbas_aromaticas.txt
│   ├── suculentas_cactus.txt
│   └── compostaje.txt
└── chroma_db/            # Base de datos (se crea automáticamente)
```

## 💻 Uso

### Ejecutar el agente

```bash
python agente_rag.py
```

### Ejemplo de interacción

```
🌱 AGENTE DE CULTIVO DE PLANTAS 🌱
==================================================

Pregúntame sobre cultivo de plantas!
Escribe 'salir' o 'exit' para terminar

🌱 Tú: ¿Cómo debo regar los tomates?

🔍 Buscando información relevante...
💭 Generando respuesta...

🤖 Agente: Los tomates necesitan riego regular y consistente. 
Se recomienda regar profundamente 2-3 veces por semana, 
manteniendo el suelo húmedo pero no encharcado. La falta de 
agua puede causar rajaduras en los frutos y la pudrición apical.

🌱 Tú: ¿Qué temperatura necesita la albahaca?

🔍 Buscando información relevante...
💭 Generando respuesta...

🤖 Agente: La albahaca necesita temperaturas superiores a 15°C 
y al menos 6 horas de sol directo. Es sensible al frío y debe 
protegerse de las heladas.
```

### Salir del programa

Escribe: `salir`, `exit` o presiona `Ctrl+C`

## 📚 Agregar tus propios documentos

1. Crea archivos `.txt` en la carpeta `documentos/`
2. Escribe tu contenido (usa texto plano, UTF-8)
3. Borra la carpeta `chroma_db/` si existe
4. Ejecuta el agente nuevamente - se reindexará todo

**Ejemplo:**

```bash
echo "GUÍA DE ROSAS

Las rosas necesitan al menos 6 horas de sol directo..." > documentos/rosas.txt

rm -rf chroma_db/  # Forzar reindexación
python agente_rag.py
```

## 🔧 Configuración Avanzada

### Cambiar el modelo de Ollama

Edita `agente_rag.py` línea ~133:

```python
respuesta = ollama.generate(
    model='llama3.2',  # Cambia aquí: 'mistral', 'llama2', etc.
    prompt=prompt
)
```

### Ajustar número de documentos recuperados

Edita `agente_rag.py` línea ~108:

```python
def buscar_contexto(self, pregunta, n_resultados=3):  # Cambia el 3
```

### Cambiar tamaño de chunks

Edita `agente_rag.py` línea ~84:

```python
chunks = self._dividir_en_chunks(contenido, 500)  # Cambia el 500
```

## 🐛 Solución de Problemas

### Error: "Ollama no está disponible"

```bash
# Verificar si Ollama está corriendo
ps aux | grep ollama

# Iniciar Ollama
ollama serve
```

### Error: modelo no encontrado

```bash
# Listar modelos instalados
ollama list

# Instalar el modelo necesario
ollama pull llama3.2
```

### Error: dependencias no instaladas

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### El agente no encuentra información

- Verifica que los archivos `.txt` estén en `documentos/`
- Borra `chroma_db/` y reinicia el agente
- Revisa que tus preguntas estén relacionadas con el contenido

## 🎓 Cómo Funciona

### 1. **Indexación (primera ejecución)**
   - Lee todos los archivos `.txt` de `documentos/`
   - Divide el texto en chunks de ~500 palabras
   - Genera embeddings vectoriales usando `sentence-transformers`
   - Guarda embeddings en ChromaDB

### 2. **Búsqueda (cada pregunta)**
   - Convierte tu pregunta en un embedding
   - Busca los 3 documentos más similares en ChromaDB
   - Recupera el texto de esos documentos

### 3. **Generación (respuesta)**
   - Crea un prompt con el contexto recuperado
   - Envía el prompt a Ollama (modelo local)
   - Recibe y muestra la respuesta generada

## 💡 Ventajas de este Sistema

✅ **Sin costos**: Todo corre en tu computadora
✅ **Privacidad**: Tus datos no salen de tu máquina
✅ **Personalizable**: Agrega tus propios documentos
✅ **Educativo**: Código simple para aprender RAG
✅ **Escalable**: Funciona con cientos de documentos

## 📊 Recursos del Sistema

- **RAM mínima**: 4GB (8GB recomendado)
- **Disco**: ~2GB para modelos y dependencias
- **GPU**: Opcional (acelera inferencia con Ollama)

## 🤝 Mejoras Futuras

Ideas para expandir el proyecto:

- [ ] Agregar soporte para PDFs y DOCX
- [ ] Interfaz web con Gradio o Streamlit
- [ ] Sistema de evaluación de respuestas
- [ ] Caché de respuestas frecuentes
- [ ] Modo multiidioma
- [ ] Búsqueda con filtros por metadatos

## 📝 Licencia

Este proyecto es de código abierto para fines educativos.

## 🙋 Preguntas Frecuentes

**P: ¿Necesito GPU?**
R: No es necesario, pero acelera las respuestas de Ollama.

**P: ¿Puedo usar otros temas además de plantas?**
R: ¡Sí! Solo reemplaza los archivos en `documentos/`

**P: ¿Qué tan grandes pueden ser mis documentos?**
R: ChromaDB maneja eficientemente millones de embeddings.

**P: ¿Funciona sin internet?**
R: Sí, una vez descargados los modelos, funciona 100% offline.

---

**¡Feliz cultivo de conocimiento! 🌿🤖**
