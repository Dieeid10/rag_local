#!/bin/bash

# Script para ejecutar el agente fácilmente

# Verificar si Ollama está corriendo
if ! pgrep -x "ollama" > /dev/null; then
    echo "🚀 Iniciando Ollama..."
    ollama serve > /dev/null 2>&1 &
    sleep 2
fi

# Activar entorno virtual si existe
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Ejecutar el agente
python agente_rag.py
