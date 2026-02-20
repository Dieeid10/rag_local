#!/usr/bin/env python3
"""
Agente de IA con RAG usando ChromaDB y Ollama - VERSIÓN LIGERA
Tema: Asistente de Cultivo de Plantas
Optimizado para sistemas con poca RAM
"""

import os
import sys
from pathlib import Path
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import ollama

class AgenteRAG:
    def __init__(self, docs_path="./documentos", db_path="./chroma_db", forzar_reindex=False, modelo="phi3:mini"):
        """
        Inicializa el agente RAG
        
        Args:
            docs_path: Ruta a los documentos para indexar
            db_path: Ruta donde se guardará la base de datos ChromaDB
            forzar_reindex: Si es True, borra y recrea la base de datos
            modelo: Modelo de Ollama a usar (phi3:mini, tinyllama, gemma:2b)
        """
        print("🌱 Inicializando Agente de Cultivo de Plantas...")
        
        self.modelo = modelo
        print(f"🤖 Usando modelo: {self.modelo}")
        
        # Modelo de embeddings local (cargar PRIMERO)
        print("📚 Cargando modelo de embeddings...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        print("✓ Modelo de embeddings cargado")
        
        # Inicializar ChromaDB
        self.client = chromadb.PersistentClient(
            path=db_path,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Si forzar_reindex, eliminar colección existente
        if forzar_reindex:
            try:
                self.client.delete_collection(name="plantas_conocimiento")
                print("🗑️  Base de datos anterior eliminada")
            except:
                pass
        
        # Obtener o crear colección
        necesita_indexar = False
        try:
            self.collection = self.client.get_collection(name="plantas_conocimiento")
            count = self.collection.count()
            print(f"✓ Base de datos existente cargada ({count} fragmentos)")
            
            if count == 0:
                print("⚠️  La base de datos está vacía, se indexará ahora")
                necesita_indexar = True
        except:
            self.collection = self.client.create_collection(
                name="plantas_conocimiento",
                metadata={"description": "Conocimiento sobre cultivo de plantas"}
            )
            print("✓ Nueva base de datos creada")
            necesita_indexar = True
        
        if necesita_indexar:
            self._indexar_documentos(docs_path)
    
    def _indexar_documentos(self, docs_path):
        """Indexa todos los documentos de texto en la carpeta especificada"""
        docs_path = Path(docs_path)
        
        if not docs_path.exists():
            print(f"❌ La carpeta {docs_path} no existe")
            return
        
        archivos_txt = list(docs_path.glob("*.txt"))
        if not archivos_txt:
            print(f"❌ No se encontraron archivos .txt en {docs_path}")
            return
        
        print(f"📖 Indexando documentos desde {docs_path}...")
        print(f"   Archivos encontrados: {len(archivos_txt)}")
        
        documentos = []
        metadatos = []
        ids = []
        
        for archivo in archivos_txt:
            print(f"   📄 Leyendo: {archivo.name}")
            with open(archivo, 'r', encoding='utf-8') as f:
                contenido = f.read()
                print(f"      Tamaño: {len(contenido)} caracteres")
                
                # Dividir en chunks para mejor recuperación
                chunks = self._dividir_en_chunks(contenido, 500)
                print(f"      Chunks: {len(chunks)}")
                
                for i, chunk in enumerate(chunks):
                    documentos.append(chunk)
                    metadatos.append({
                        "fuente": archivo.name,
                        "chunk": i
                    })
                    ids.append(f"{archivo.stem}_{i}")
        
        if documentos:
            print(f"\n   🔄 Generando embeddings para {len(documentos)} fragmentos...")
            # Generar embeddings
            embeddings = self.embedding_model.encode(documentos).tolist()
            print(f"   ✓ Embeddings generados (dimensión: {len(embeddings[0])})")
            
            # Agregar a ChromaDB
            print(f"   💾 Guardando en ChromaDB...")
            self.collection.add(
                documents=documentos,
                embeddings=embeddings,
                metadatas=metadatos,
                ids=ids
            )
            print(f"✅ {len(documentos)} fragmentos indexados desde {len(archivos_txt)} archivos")
            
            # Verificar
            count = self.collection.count()
            print(f"✓ Verificación: {count} documentos en la base de datos")
        else:
            print("❌ No se encontraron documentos para indexar")
    
    def _dividir_en_chunks(self, texto, max_length=500):
        """Divide el texto en chunks más pequeños"""
        palabras = texto.split()
        chunks = []
        chunk_actual = []
        longitud_actual = 0
        
        for palabra in palabras:
            if longitud_actual + len(palabra) + 1 > max_length:
                chunks.append(" ".join(chunk_actual))
                chunk_actual = [palabra]
                longitud_actual = len(palabra)
            else:
                chunk_actual.append(palabra)
                longitud_actual += len(palabra) + 1
        
        if chunk_actual:
            chunks.append(" ".join(chunk_actual))
        
        return chunks
    
    def buscar_contexto(self, pregunta, n_resultados=3):
        """
        Busca el contexto relevante para una pregunta
        
        Args:
            pregunta: La pregunta del usuario
            n_resultados: Número de documentos relevantes a recuperar
            
        Returns:
            Lista de documentos relevantes
        """
        # Generar embedding de la pregunta
        query_embedding = self.embedding_model.encode([pregunta]).tolist()
        
        # Buscar en ChromaDB
        resultados = self.collection.query(
            query_embeddings=query_embedding,
            n_results=n_resultados
        )
        
        # Debug: mostrar distancias
        if resultados['distances'] and resultados['distances'][0]:
            print(f"   📏 Distancias: {[f'{d:.3f}' for d in resultados['distances'][0]]}")
        
        return resultados['documents'][0] if resultados['documents'] else []
    
    def generar_respuesta(self, pregunta, contexto):
        """
        Genera una respuesta usando Ollama con el contexto del RAG
        
        Args:
            pregunta: La pregunta del usuario
            contexto: Contexto recuperado del RAG
            
        Returns:
            Respuesta generada por el modelo
        """
        # Construir el prompt con contexto
        contexto_texto = "\n\n".join(contexto)
        
        prompt = f"""Eres un experto en cultivo de plantas. Utiliza ÚNICAMENTE la siguiente información para responder la pregunta del usuario. Si la información no está en el contexto, indica que no tienes esa información específica.

CONTEXTO:
{contexto_texto}

PREGUNTA: {pregunta}

RESPUESTA (sé conciso y preciso):"""

        try:
            # Llamar a Ollama con el modelo configurado
            respuesta = ollama.generate(
                model=self.modelo,
                prompt=prompt
            )
            
            return respuesta['response']
        except Exception as e:
            error_msg = str(e)
            if "model requires more system memory" in error_msg:
                return f"""❌ Error: El modelo '{self.modelo}' requiere más memoria.

SOLUCIONES:
1. Usa un modelo más ligero:
   - ollama pull phi3:mini
   - ollama pull tinyllama
   - ollama pull gemma:2b

2. Ejecuta con otro modelo:
   python agente_rag_ligero.py --modelo tinyllama

Modelos disponibles:
{self._listar_modelos()}"""
            return f"❌ Error al generar respuesta: {e}"
    
    def _listar_modelos(self):
        """Lista los modelos disponibles en Ollama"""
        try:
            modelos = ollama.list()
            if modelos and 'models' in modelos:
                return "\n".join([f"   - {m['name']}" for m in modelos['models']])
            return "   (ejecuta 'ollama list' para ver modelos instalados)"
        except:
            return "   (no se pudo obtener la lista)"
    
    def chat(self):
        """Inicia el chat interactivo en terminal"""
        print("\n" + "="*60)
        print("🌿 AGENTE DE CULTIVO DE PLANTAS 🌿")
        print("="*60)
        print(f"Modelo: {self.modelo}")
        print("\nPregúntame sobre cultivo de plantas!")
        print("Comandos especiales:")
        print("  - 'salir' o 'exit': terminar")
        print("  - 'debug': mostrar estadísticas de la base de datos")
        print("  - 'reindex': reindexar todos los documentos")
        print("  - 'modelos': listar modelos disponibles\n")
        
        while True:
            try:
                pregunta = input("\n🌱 Tú: ").strip()
                
                if pregunta.lower() in ['salir', 'exit', 'quit']:
                    print("\n👋 ¡Hasta luego! Que tus plantas crezcan fuertes 🌿")
                    break
                
                if pregunta.lower() == 'debug':
                    count = self.collection.count()
                    print(f"\n📊 Estadísticas:")
                    print(f"   - Documentos en BD: {count}")
                    print(f"   - Colección: {self.collection.name}")
                    print(f"   - Modelo: {self.modelo}")
                    continue
                
                if pregunta.lower() == 'modelos':
                    print(f"\n🤖 Modelos de Ollama:")
                    print(self._listar_modelos())
                    continue
                
                if pregunta.lower() == 'reindex':
                    print("\n🔄 Reindexando documentos...")
                    self.collection = self.client.get_or_create_collection(
                        name="plantas_conocimiento"
                    )
                    # Limpiar colección
                    ids = self.collection.get()['ids']
                    if ids:
                        self.collection.delete(ids=ids)
                    self._indexar_documentos("./documentos")
                    continue
                
                if not pregunta:
                    continue
                
                print("\n🔍 Buscando información relevante...")
                
                # Buscar contexto
                contexto = self.buscar_contexto(pregunta)
                
                if not contexto:
                    print("⚠️  No encontré información relevante en mi base de conocimientos")
                    print("💡 Intenta escribir 'debug' para ver estadísticas o 'reindex' para reindexar")
                    continue
                
                print(f"✓ Encontrados {len(contexto)} fragmentos relevantes")
                print("💭 Generando respuesta con Ollama...")
                
                # Generar respuesta
                respuesta = self.generar_respuesta(pregunta, contexto)
                
                print(f"\n🤖 Agente: {respuesta}")
                
            except KeyboardInterrupt:
                print("\n\n👋 ¡Hasta luego!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")

def main():
    """Función principal"""
    # Verificar que Ollama esté disponible
    try:
        ollama.list()
        print("✓ Ollama está disponible\n")
    except:
        print("❌ Error: Ollama no está disponible.")
        print("Por favor, instala Ollama desde https://ollama.ai")
        sys.exit(1)
    
    # Permitir forzar reindexación y especificar modelo desde línea de comandos
    forzar_reindex = '--reindex' in sys.argv
    
    # Detectar modelo desde argumentos
    modelo = "phi3:mini"  # Modelo por defecto más ligero
    if '--modelo' in sys.argv:
        idx = sys.argv.index('--modelo')
        if idx + 1 < len(sys.argv):
            modelo = sys.argv[idx + 1]
    
    print(f"💡 Modelos recomendados para poca RAM:")
    print(f"   - phi3:mini (2.3GB) - Recomendado")
    print(f"   - tinyllama (637MB) - Más ligero")
    print(f"   - gemma:2b (1.4GB) - Balance calidad/peso\n")
    
    # Crear e iniciar el agente
    agente = AgenteRAG(
        docs_path="./documentos",
        db_path="./chroma_db",
        forzar_reindex=forzar_reindex,
        modelo=modelo
    )
    
    # Iniciar chat
    agente.chat()

if __name__ == "__main__":
    main()