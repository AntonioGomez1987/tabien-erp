/**
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */

import axios from 'axios';

const envBaseUrl = (import.meta.env.VITE_API_URL || '').trim().replace(/\/+$/, '');
const baseURL = envBaseUrl ? `${envBaseUrl}/api/v1` : '/api/v1';

const api = axios.create({
  baseURL,
  timeout: 8000,
  headers: {
    'Content-Type': 'application/json',
  },
});

/** Determina si el error proviene de falta de conexión con el backend o BD caída (503). */
export function esErrorDeConexion(error) {
  if (!error) return false;
  if (!error.response) return true;
  return error.response.status === 503 || error.response.status >= 502;
}

/** Traduce el contrato de errores de FastAPI a un mensaje legible. */
export function extraerMensajeError(
  error,
  respaldo = 'Ocurrió un error al comunicarse con el servidor.'
) {
  const data = error?.response?.data;
  if (data?.error) {
    const detalles = Array.isArray(data.error.detalles) ? data.error.detalles : [];
    if (detalles.length > 0) {
      return detalles
        .map((d) => (d.campo ? `${d.campo}: ${d.mensaje}` : d.mensaje))
        .join(' · ');
    }
    if (data.error.mensaje) return data.error.mensaje;
  }
  if (error?.message) return error.message;
  return respaldo;
}

export default api;
