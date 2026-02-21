import os
import random
import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
import time

app = Flask(__name__)
CORS(app)  # Permitir peticiones del frontend

# Configuración de la base de datos desde variables de entorno
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'db'),
    'port': os.environ.get('DB_PORT', '5432'),
    'database': os.environ.get('POSTGRES_DB', 'ppt_history'),
    'user': os.environ.get('POSTGRES_USER', 'ppt_user'),
    'password': os.environ.get('POSTGRES_PASSWORD', 'changeme')
}

# Opciones del juego
OPCIONES = ['piedra', 'papel', 'tijera']

# Reglas del juego: qué le gana a qué
REGLAS = {
    'piedra': 'tijera',  # piedra le gana a tijera
    'papel': 'piedra',   # papel le gana a piedra
    'tijera': 'papel'    # tijera le gana a papel
}

def get_db_connection():
    """Obtiene una conexión a la base de datos con reintentos"""
    max_retries = 5
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            conn = psycopg2.connect(
                host=DB_CONFIG['host'],
                port=DB_CONFIG['port'],
                database=DB_CONFIG['database'],
                user=DB_CONFIG['user'],
                password=DB_CONFIG['password'],
                cursor_factory=RealDictCursor
            )
            return conn
        except psycopg2.OperationalError as e:
            if attempt == max_retries - 1:
                print(f"Error conectando a la base de datos después de {max_retries} intentos: {e}")
                raise
            print(f"Intento {attempt + 1} falló. Reintentando en {retry_delay} segundos...")
            time.sleep(retry_delay)

def init_db():
    """Inicializa la tabla de historial si no existe"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Crear tabla historial
        cur.execute("""
            CREATE TABLE IF NOT EXISTS historial (
                id SERIAL PRIMARY KEY,
                jugada_usuario VARCHAR(10) NOT NULL,
                jugada_computadora VARCHAR(10) NOT NULL,
                resultado VARCHAR(10) NOT NULL,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        cur.close()
        conn.close()
        print("Base de datos inicializada correctamente")
    except Exception as e:
        print(f"Error inicializando la base de datos: {e}")

def determinar_ganador(jugada_usuario, jugada_pc):
    """Determina el resultado del juego"""
    if jugada_usuario == jugada_pc:
        return "Empate"
    elif REGLAS[jugada_usuario] == jugada_pc:
        return "Ganaste"
    else:
        return "Perdiste"

@app.route('/jugar', methods=['POST'])
def jugar():
    """Endpoint para jugar una partida"""
    try:
        # Obtener jugada del usuario
        data = request.get_json()
        
        if not data or 'jugada' not in data:
            return jsonify({'error': 'Falta el campo "jugada"'}), 400
        
        jugada_usuario = data['jugada'].lower()
        
        # Validar jugada
        if jugada_usuario not in OPCIONES:
            return jsonify({'error': f'Jugada inválida. Debe ser: {", ".join(OPCIONES)}'}), 400
        
        # Generar jugada de la computadora
        jugada_pc = random.choice(OPCIONES)
        
        # Determinar ganador
        resultado = determinar_ganador(jugada_usuario, jugada_pc)
        
        # Guardar en base de datos
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("""
            INSERT INTO historial (jugada_usuario, jugada_computadora, resultado)
            VALUES (%s, %s, %s)
            RETURNING id
        """, (jugada_usuario, jugada_pc, resultado))
        
        partida_id = cur.fetchone()['id']
        conn.commit()
        
        cur.close()
        conn.close()
        
        # Responder con el resultado
        return jsonify({
            'id': partida_id,
            'resultado': resultado,
            'jugada_pc': jugada_pc,
            'mensaje': f'Tú elegiste {jugada_usuario}, la computadora eligió {jugada_pc}. {resultado}!'
        })
        
    except Exception as e:
        print(f"Error en /jugar: {e}")
        return jsonify({'error': 'Error interno del servidor'}), 500

@app.route('/historial', methods=['GET'])
def obtener_historial():
    """Endpoint para obtener todo el historial de partidas"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT id, jugada_usuario, jugada_computadora, resultado, 
                   TO_CHAR(fecha, 'DD/MM/YYYY HH24:MI:SS') as fecha
            FROM historial
            ORDER BY fecha DESC
            LIMIT 50
        """)
        
        historial = cur.fetchall()
        
        cur.close()
        conn.close()
        
        return jsonify(historial)
        
    except Exception as e:
        print(f"Error en /historial: {e}")
        return jsonify({'error': 'Error interno del servidor'}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint para verificar que el backend funciona"""
    return jsonify({'status': 'ok', 'mensaje': 'Backend funcionando correctamente'})

if __name__ == '__main__':
    # Esperar un momento para que la base de datos esté lista
    time.sleep(3)
    # Inicializar base de datos
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)