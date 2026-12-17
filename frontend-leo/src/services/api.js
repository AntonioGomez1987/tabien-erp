/**
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */




import axios from 'axios';

const envBaseUrl = (import.meta.env.VITE_API_URL || '').trim().replace(/\/+$/, '');
const baseUrl = envBaseUrl ? `${envBaseUrl}/api/v1` : '/api/v1';
const api = axios.create({
    baseUrl,
    timeout : 8000,
    headers: {
        'Content-Type': 'application/json',
    }
})

/** Saber de donde viene el error */
export function esErrorDeConexion(error){
    if (!error) return false;
    if (!error.response) return true;
    return error.response.status === 503 || error.response.status >= 502
}


/** esto es para 'traducir' el error, NO TOCAR */
export function extraerMensajeError(error, respaldo = 'Ocurrió un error al comunicarse con el servidor') {
    const data = error?.response?.data;
    if (data?.error) {
        const detalles = Array.isArray(data.error.detalles) ? data.error.detalles : [];

        if(detalles.length > 0){
            return detalles
            .map((d) => (d.campo ? `${d.campo} : ${d.mensaje})` : d,mensaje))
            .join( ' . ');

        }
        if (data.error.mensaje) return data.error.mensaje;
    }
    if(error?.mensaje) return error.mensaje;
    return respaldo;
}



export default api;