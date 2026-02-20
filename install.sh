#!/bin/bash

echo "🌱 Instalación del Agente RAG Local"
echo "===================================="
echo ""

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 no está instalado"
    echo "Por favor instala Python 3.8 o superior"
    exit 1
fi

echo "✓ Python encontrado: $(python3 --version)"

# Verificar Ollama
if ! command -v ollama &> /dev/null; then
    echo "⚠️  Ollama no está instalado"
    echo ""
    echo "Instalando Ollama..."
    curl -fsSL https://ollama.ai/install.sh | sh
    
    if [ $? -ne 0 ]; then
        echo "❌ Error al instalar Ollama"
        exit 1
    fi
fi

echo "✓ Ollama encontrado"

# Iniciar Ollama en segundo plano
ollama serve > /dev/null 2>&1 &
sleep 2

# Verificar si el modelo está instalado
if ! ollama list | grep -q "llama3.2"; then
    echo ""
    echo "📥 Descargando modelo llama3.2 (esto puede tardar varios minutos)..."
    ollama pull llama3.2
    
    if [ $? -ne 0 ]; then
        echo "❌ Error al descargar el modelo"
        exit 1
    fi
fi

echo "✓ Modelo llama3.2 disponible"

# Crear entorno virtual
echo ""
echo "📦 Creando entorno virtual..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "❌ Error al crear entorno virtual"
    exit 1
fi

# Activar entorno virtual
source venv/bin/activate

# Instalar dependencias
echo ""
echo "📚 Instalando dependencias Python..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Error al instalar dependencias"
    exit 1
fi

echo ""
echo "✅ ¡Instalación completada!"
echo ""
echo "Para ejecutar el agente:"
echo "  1. source venv/bin/activate"
echo "  2. python agente_rag.py"
echo ""
echo "O usa el script: ./run.sh"
