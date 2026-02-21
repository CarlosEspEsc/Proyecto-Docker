// Configuración
const API_URL = 'http://localhost:5000';  // Backend en el puerto 5000

// Elementos del DOM
const resultadoDiv = document.getElementById('resultado');
const historialBody = document.getElementById('historial-body');
const botones = document.querySelectorAll('.btn');

// Función para mostrar mensajes en el área de resultado
function mostrarResultado(mensaje, esError = false) {
    resultadoDiv.innerHTML = `<p style="color: ${esError ? 'red' : 'inherit'};">${mensaje}</p>`;
}

// Función para cargar el historial desde el backend
async function cargarHistorial() {
    try {
        const response = await fetch(`${API_URL}/historial`);
        
        if (!response.ok) {
            throw new Error('Error al cargar el historial');
        }
        
        const historial = await response.json();
        
        // Limpiar tabla
        historialBody.innerHTML = '';
        
        if (historial.length === 0) {
            historialBody.innerHTML = '<tr><td colspan="5" class="cargando">No hay partidas jugadas aún</td></tr>';
            return;
        }
        
        // Llenar tabla con los datos
        historial.forEach(partida => {
            const fila = document.createElement('tr');
            
            // Emojis para las jugadas
            const emojiUsuario = getEmoji(partida.jugada_usuario);
            const emojiPC = getEmoji(partida.jugada_computadora);
            
            fila.innerHTML = `
                <td>#${partida.id}</td>
                <td>${emojiUsuario} ${partida.jugada_usuario}</td>
                <td>${emojiPC} ${partida.jugada_computadora}</td>
                <td data-resultado="${partida.resultado}">${partida.resultado}</td>
                <td>${partida.fecha}</td>
            `;
            
            historialBody.appendChild(fila);
        });
        
    } catch (error) {
        console.error('Error:', error);
        historialBody.innerHTML = `<tr><td colspan="5" style="color: red; text-align: center;">
            Error al cargar el historial. Asegúrate de que el backend esté corriendo en ${API_URL}
        </td></tr>`;
    }
}

// Función para obtener emoji según la jugada
function getEmoji(jugada) {
    switch(jugada) {
        case 'piedra': return '✊';
        case 'papel': return '✋';
        case 'tijera': return '✌️';
        default: return '';
    }
}

// Función para jugar una partida
async function jugar(jugada) {
    try {
        mostrarResultado('Pensando... 🤔');
        
        const response = await fetch(`${API_URL}/jugar`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ jugada: jugada })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Error al procesar la jugada');
        }
        
        // Mostrar resultado con emojis
        const emojiUsuario = getEmoji(jugada);
        const emojiPC = getEmoji(data.jugada_pc);
        
        let colorResultado = 'black';
        if (data.resultado === 'Ganaste') colorResultado = 'green';
        else if (data.resultado === 'Perdiste') colorResultado = 'red';
        else if (data.resultado === 'Empate') colorResultado = 'orange';
        
        resultadoDiv.innerHTML = `
            <p style="font-size: 1.2em;">
                Tú: ${emojiUsuario} ${jugada} | PC: ${emojiPC} ${data.jugada_pc}
            </p>
            <p style="font-size: 1.5em; color: ${colorResultado}; font-weight: bold; margin-top: 10px;">
                ${data.resultado}!
            </p>
            <p style="font-size: 0.9em; color: #666; margin-top: 10px;">
                Partida #${data.id} guardada
            </p>
        `;
        
        // Recargar historial para mostrar la nueva partida
        await cargarHistorial();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarResultado(`Error: ${error.message}`, true);
    }
}

// Función para verificar que el backend está funcionando
async function verificarBackend() {
    try {
        const response = await fetch(`${API_URL}/health`);
        if (response.ok) {
            console.log('✅ Backend conectado correctamente');
            return true;
        }
    } catch (error) {
        console.error('❌ No se puede conectar al backend:', error);
        mostrarResultado('⚠️ No se puede conectar al backend. Asegúrate de que esté corriendo en ' + API_URL, true);
        return false;
    }
}

// Event listeners para los botones
botones.forEach(boton => {
    boton.addEventListener('click', async () => {
        const jugada = boton.dataset.jugada;
        
        // Verificar conexión antes de jugar
        const backendOk = await verificarBackend();
        if (backendOk) {
            await jugar(jugada);
        }
    });
});

// Cargar historial al iniciar la página
document.addEventListener('DOMContentLoaded', async () => {
    await verificarBackend();
    await cargarHistorial();
});

// Recargar historial cada 30 segundos (opcional)
setInterval(cargarHistorial, 30000);