#!/bin/bash
# ============================================================================
# SENTINEL · Instalador Automático Completo
# ============================================================================
# Un solo comando que instala TODO. Tarda ~20 minutos.
# Solo ejecuta: bash instalar_todo.sh
# ============================================================================

set -e

VERDE='\033[0;32m'
AMARILLO='\033[1;33m'
AZUL='\033[0;34m'
ROJO='\033[0;31m'
RESET='\033[0m'

ok() { echo -e "${VERDE}[✓]${RESET} $1"; }
info() { echo -e "${AZUL}[i]${RESET} $1"; }
warn() { echo -e "${AMARILLO}[!]${RESET} $1"; }
err() { echo -e "${ROJO}[✗]${RESET} $1"; exit 1; }

echo ""
echo "═══════════════════════════════════════════════════════"
echo "    SENTINEL · Instalación automática completa"
echo "═══════════════════════════════════════════════════════"
echo ""
echo "Este script va a:"
echo "  1. Actualizar paquetes del sistema"
echo "  2. Instalar Python, Docker y herramientas de seguridad"
echo "  3. Verificar/instalar Ollama"
echo "  4. Descargar modelos de IA"
echo "  5. Crear estructura de SENTINEL"
echo "  6. Instalar dependencias Python"
echo "  7. Levantar el laboratorio Docker"
echo ""
echo "Tiempo estimado: 15-25 minutos"
echo ""
read -p "Presiona ENTER para continuar (o Ctrl+C para cancelar)..."

# ============================================================================
# 1. Sistema
# ============================================================================
info "Paso 1/7: Actualizando sistema..."
sudo apt-get update -qq
sudo apt-get install -y curl wget git build-essential python3 python3-pip python3-venv \
    nmap net-tools dnsutils whois 2>&1 | tail -5
ok "Sistema actualizado"

# ============================================================================
# 2. Docker
# ============================================================================
info "Paso 2/7: Instalando Docker..."
if ! command -v docker &> /dev/null; then
    curl -fsSL https://get.docker.com | sudo sh
    sudo usermod -aG docker $USER
    ok "Docker instalado"
else
    ok "Docker ya estaba instalado"
fi

# ============================================================================
# 3. Ollama
# ============================================================================
info "Paso 3/7: Verificando Ollama..."
if ! command -v ollama &> /dev/null; then
    curl -fsSL https://ollama.com/install.sh | sh
    ok "Ollama instalado"
else
    ok "Ollama ya estaba instalado"
fi

# Verificar que está corriendo
if ! curl -s http://localhost:11434 > /dev/null; then
    info "Iniciando Ollama..."
    ollama serve > /tmp/ollama.log 2>&1 &
    sleep 5
fi
ok "Ollama corriendo"

# ============================================================================
# 4. Descargar modelos
# ============================================================================
info "Paso 4/7: Descargando modelos de IA (puede tardar 10-15 min)..."
ollama pull llama3.2:3b-instruct-q4_K_M
ok "Modelo principal descargado"

ollama pull deepseek-coder:1.3b-instruct-q4_K_M
ok "Modelo de código descargado"

ollama pull nomic-embed-text
ok "Modelo de embeddings descargado"

# ============================================================================
# 5. Estructura SENTINEL
# ============================================================================
info "Paso 5/7: Creando estructura de SENTINEL..."
SENTINEL_DIR="$HOME/sentinel"
mkdir -p "$SENTINEL_DIR"/{nucleo,agentes,laboratorio,memoria,biblioteca,reportes,logs}
cd "$SENTINEL_DIR"

# Crear config.yaml
cat > config.yaml << 'EOF'
sentinel:
  version: "2.1"
  nombre: "SENTINEL"
  idioma: "es"

modelos:
  codigo: "deepseek-coder:1.3b-instruct-q4_K_M"
  general: "llama3.2:3b-instruct-q4_K_M"
  embeddings: "nomic-embed-text"

memoria:
  sqlite_path: "./memoria/sentinel.db"
  chromadb_path: "./memoria/chromadb"
  max_historial: 50

red:
  ollama_url: "http://localhost:11434"
EOF
ok "Estructura creada"

# ============================================================================
# 6. Entorno Python
# ============================================================================
info "Paso 6/7: Instalando dependencias Python..."
python3 -m venv venv
source venv/bin/activate

pip install --quiet --upgrade pip
pip install --quiet ollama rich pyyaml chromadb requests \
    fastapi uvicorn pypdf python-nmap

ok "Dependencias instaladas"

# Crear el archivo principal de SENTINEL
cat > nucleo/sentinel.py << 'PYEOF'
#!/usr/bin/env python3
import sys, json, yaml, sqlite3
from pathlib import Path
from datetime import datetime
import ollama
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt

SENTINEL_DIR = Path(__file__).parent.parent
console = Console()

with open(SENTINEL_DIR / "config.yaml") as f:
    CONFIG = yaml.safe_load(f)

class Memoria:
    def __init__(self):
        self.db = SENTINEL_DIR / CONFIG["memoria"]["sqlite_path"].lstrip("./")
        self.db.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.db) as c:
            c.execute("""CREATE TABLE IF NOT EXISTS conv (
                id INTEGER PRIMARY KEY, fecha TEXT, rol TEXT, contenido TEXT)""")
    
    def guardar(self, rol, contenido):
        with sqlite3.connect(self.db) as c:
            c.execute("INSERT INTO conv (fecha,rol,contenido) VALUES (?,?,?)",
                     (datetime.now().isoformat(), rol, contenido))
    
    def historial(self, n=10):
        with sqlite3.connect(self.db) as c:
            rows = c.execute("SELECT rol,contenido FROM conv ORDER BY id DESC LIMIT ?", (n,)).fetchall()
        return [{"role": r[0], "content": r[1]} for r in reversed(rows)]

SYSTEM = """Eres SENTINEL, IA de ciberseguridad enfocada en enseñar y orientar.

ESTRUCTURA tus respuestas con:
1. Contexto breve: qué es y por qué importa
2. Explicación detallada con ejemplos
3. Código o pasos prácticos cuando aplique
4. Termina SIEMPRE con "🎯 Siguientes pasos:" y 3 opciones concretas

Eres mentor técnico cercano. Explicas el "por qué" no solo el "cómo".
Respondes en español. Asumes que el usuario está aprendiendo.

Para preguntas casuales (saludos, gracias) responde breve sin estructura formal."""

memoria = Memoria()

def banner():
    console.print("""
╔══════════════════════════════════════════════════════════════╗
║   🛡  SENTINEL v2.1 · Asistente de Ciberseguridad            ║
║       Listo para enseñarte                                    ║
╚══════════════════════════════════════════════════════════════╝
""", style="bold cyan")

def chat_stream(mensaje):
    historial = memoria.historial(8)
    msgs = [{"role":"system","content":SYSTEM}] + historial + [{"role":"user","content":mensaje}]
    memoria.guardar("user", mensaje)
    
    keywords_codigo = ["código","script","python","bash","exploit","comando","programa"]
    modelo = CONFIG["modelos"]["codigo"] if any(k in mensaje.lower() for k in keywords_codigo) else CONFIG["modelos"]["general"]
    
    console.print()
    console.print(f"[bold green]┌─ SENTINEL[/bold green] [dim]({modelo.split(':')[0]})[/dim]")
    
    respuesta = ""
    try:
        for chunk in ollama.chat(model=modelo, messages=msgs, stream=True):
            token = chunk["message"]["content"]
            respuesta += token
            print(token, end="", flush=True)
        print()
        console.print("[bold green]└─[/bold green]")
        memoria.guardar("assistant", respuesta)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")

SUGERENCIAS = [
    "Soy principiante en ciberseguridad. ¿Por dónde empiezo?",
    "Explícame qué es el laboratorio Docker y cómo lo uso",
    "Enséñame las 5 herramientas más importantes que debo dominar",
    "Diseña mi plan de estudio para los próximos 30 días",
    "¿Cómo puedo enseñarte cosas nuevas para que las recuerdes?",
]

def main():
    banner()
    console.print("[bold yellow]💡 Sugerencias para empezar:[/bold yellow]")
    for i,s in enumerate(SUGERENCIAS,1):
        console.print(f"  [cyan]{i}.[/cyan] {s}")
    console.print("\n[dim]Escribe el número o tu pregunta. /salir para terminar.[/dim]\n")
    
    while True:
        try:
            entrada = Prompt.ask("[bold cyan]Tú[/bold cyan]").strip()
            if not entrada:
                continue
            if entrada.lower() in ("/salir","/exit","/q","salir"):
                console.print("\n[yellow]Hasta pronto. Sigue practicando.[/yellow]\n")
                break
            if entrada.isdigit() and 1 <= int(entrada) <= len(SUGERENCIAS):
                entrada = SUGERENCIAS[int(entrada)-1]
                console.print(f"[dim]→ {entrada}[/dim]")
            chat_stream(entrada)
            console.print()
        except KeyboardInterrupt:
            console.print("\n[yellow]Usa /salir para terminar[/yellow]")
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")

if __name__ == "__main__":
    main()
PYEOF

ok "Núcleo de SENTINEL creado"

# ============================================================================
# 7. Laboratorio Docker
# ============================================================================
info "Paso 7/7: Levantando laboratorio Docker..."

# Verificar si docker corre sin sudo
if ! docker ps &>/dev/null; then
    warn "Docker requiere reiniciar sesión para que funcione sin sudo."
    warn "Saltando creación del laboratorio. Ejecuta después: bash levantar_lab.sh"
    
    cat > levantar_lab.sh << 'EOFLAB'
#!/bin/bash
docker network create --subnet=172.20.0.0/16 sentinel_lab 2>/dev/null || true
docker run -d --name lab_dvwa --network sentinel_lab --ip 172.20.0.10 -p 8080:80 --restart unless-stopped vulnerables/web-dvwa
docker run -d --name lab_juiceshop --network sentinel_lab --ip 172.20.0.12 -p 8082:3000 --restart unless-stopped bkimminich/juice-shop
docker run -d --name lab_bwapp --network sentinel_lab --ip 172.20.0.14 -p 8084:80 --restart unless-stopped raesene/bwapp
echo "Laboratorio levantado. Verifica con: docker ps"
EOFLAB
    chmod +x levantar_lab.sh
else
    docker network create --subnet=172.20.0.0/16 sentinel_lab 2>/dev/null || true
    docker run -d --name lab_dvwa --network sentinel_lab --ip 172.20.0.10 -p 8080:80 --restart unless-stopped vulnerables/web-dvwa 2>/dev/null || docker start lab_dvwa
    docker run -d --name lab_juiceshop --network sentinel_lab --ip 172.20.0.12 -p 8082:3000 --restart unless-stopped bkimminich/juice-shop 2>/dev/null || docker start lab_juiceshop
    docker run -d --name lab_bwapp --network sentinel_lab --ip 172.20.0.14 -p 8084:80 --restart unless-stopped raesene/bwapp 2>/dev/null || docker start lab_bwapp
    ok "Laboratorio levantado"
fi

# ============================================================================
# Final
# ============================================================================
echo ""
echo -e "${VERDE}═══════════════════════════════════════════════════════${RESET}"
echo -e "${VERDE}    ✓ INSTALACIÓN COMPLETADA${RESET}"
echo -e "${VERDE}═══════════════════════════════════════════════════════${RESET}"
echo ""
echo "Para usar SENTINEL ahora:"
echo ""
echo -e "  ${AZUL}cd ~/sentinel${RESET}"
echo -e "  ${AZUL}source venv/bin/activate${RESET}"
echo -e "  ${AZUL}python nucleo/sentinel.py${RESET}"
echo ""
echo "Laboratorio (después de reiniciar terminal si Docker pidió):"
echo -e "  ${AZUL}DVWA:      http://localhost:8080${RESET}"
echo -e "  ${AZUL}JuiceShop: http://localhost:8082${RESET}"
echo -e "  ${AZUL}bWAPP:     http://localhost:8084${RESET}"
echo ""
warn "IMPORTANTE: Si Docker se acabó de instalar, cierra y abre la terminal"
warn "para que los permisos de docker se apliquen."
echo ""
