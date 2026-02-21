# ✊ Piedra, Papel o Tijera - Juego con Historial Persistente

![Versión](https://img.shields.io/badge/version-1.0.0-blue)
![Docker](https://img.shields.io/badge/docker-✓-brightgreen)
![PostgreSQL](https://img.shields.io/badge/postgresql-✓-brightgreen)
![Flask](https://img.shields.io/badge/flask-✓-brightgreen)

## 📋 Descripción del Proyecto

Aplicación web del clásico juego "Piedra, Papel o Tijera" donde los usuarios pueden jugar contra la computadora. Cada partida se guarda en una base de datos PostgreSQL, permitiendo consultar un historial completo de todas las partidas jugadas.

El proyecto está completamente dockerizado, demostrando conceptos fundamentales de contenerización:
- ✅ Múltiples servicios interconectados
- ✅ Persistencia de datos con volúmenes
- ✅ Comunicación entre contenedores
- ✅ Configuración mediante variables de entorno

## 🏗️ Arquitectura del Proyecto
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│ Frontend │────▶│ Backend │────▶│ DB │
│ (Nginx) │ │ (Flask) │ │ (PostgreSQL)│
└─────────────┘ └─────────────┘ └─────────────┘
│ │ │
▼ ▼ ▼
Puerto 8080 Puerto 5000 Volumen
(Navegador) (API REST) pg_data


### Servicios

| Servicio | Tecnología | Puerto | Descripción |
|----------|------------|--------|-------------|
| **frontend** | Nginx + HTML/CSS/JS | `8080` | Interfaz de usuario con botones y tabla de historial |
| **backend** | Python Flask | `5000` | API REST con lógica del juego y conexión a BD |
| **db** | PostgreSQL 15 | `5432` | Base de datos relacional para el historial |

##  Requisitos Previos

- [Docker](https://docs.docker.com/get-docker/) (versión 20.10 o superior)
- [Docker Compose](https://docs.docker.com/compose/install/) (incluido en Docker Desktop)

Para verificar tu instalación:
docker --version
docker compose version
📦 Instalación y Ejecución
1. Clonar el repositorio (si aplica)
bash

git clone <url-del-repositorio>
cd proyectoDocker

2. Estructura de archivos necesaria

Asegúrate de tener todos los archivos en su lugar:
text

proyectoDocker/
├── docker-compose.yml
├── db/
│   └── init.sql
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app.py
└── frontend/
    ├── Dockerfile
    ├── index.html
    ├── style.css
    └── script.js

3. Levantar los servicios
bash

# Construir y levantar todos los servicios en segundo plano
docker compose up -d

# Ver el estado de los contenedores
docker compose ps

# Ver logs en tiempo real (opcional)
docker compose logs -f

4. Acceder a la aplicación

    Frontend web: http://localhost:8080

    API Backend: http://localhost:5000

    Health Check: http://localhost:5000/health

Cómo Usar la Aplicación

    Abre http://localhost:8080 en tu navegador

    Haz clic en uno de los tres botones: ✊ Piedra, ✋ Papel, o ✌️ Tijera

    La computadora elegirá aleatoriamente su jugada

    El resultado se mostrará inmediatamente (Ganaste/Perdiste/Empate)

    La partida se guarda automáticamente en el historial

    La tabla de historial se actualiza mostrando las últimas 50 partidas

Endpoints de la API
GET /health

Verifica que el backend está funcionando correctamente.
bash

curl http://localhost:5000/health

Respuesta:
json

{
  "status": "ok",
  "mensaje": "Backend funcionando correctamente"
}

POST /jugar

Envía una jugada y recibe el resultado.
bash

curl -X POST http://localhost:5000/jugar \
  -H "Content-Type: application/json" \
  -d '{"jugada": "piedra"}'

Respuesta:
json

{
  "id": 1,
  "resultado": "Ganaste",
  "jugada_pc": "tijera",
  "mensaje": "Tú elegiste piedra, la computadora eligió tijera. Ganaste!"
}

GET /historial

Obtiene el historial completo de partidas.
bash

curl http://localhost:5000/historial

Respuesta:
json

[
  {
    "id": 1,
    "jugada_usuario": "piedra",
    "jugada_computadora": "tijera",
    "resultado": "Ganaste",
    "fecha": "21/02/2026 12:34:56"
  }
]

Persistencia de Datos

Los datos del historial se almacenan en un volumen Docker llamado ppt_pg_data. Esto garantiza que:

    Los datos sobreviven a reinicios de contenedores

    Los datos persisten incluso después de docker compose down

    Puedes eliminar y recrear contenedores sin perder el historial

Para verificar la persistencia:
bash

# Jugar algunas partidas
# Reiniciar los contenedores
docker compose restart
# Los datos del historial seguirán ahí

Comandos Útiles
Gestión de servicios
bash

# Levantar servicios
docker compose up -d

# Ver estado
docker compose ps

# Ver logs de todos los servicios
docker compose logs -f

# Ver logs de un servicio específico
docker compose logs backend -f
docker compose logs db -f
docker compose logs frontend -f

# Detener servicios (sin borrar datos)
docker compose stop

# Reiniciar servicios
docker compose restart

# Detener y eliminar contenedores (los datos persisten)
docker compose down

# Detener, eliminar contenedores y BORRAR DATOS (¡cuidado!)
docker compose down -v

Acceso a contenedores
bash

# Acceder al backend
docker compose exec backend /bin/sh

# Acceder a la base de datos
docker compose exec db psql -U postgres

# Ver logs de la base de datos
docker compose logs db