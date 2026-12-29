import api, { extraerMensajeError } from './api';
import { aIsoLocal } from '../utils/formatters';

function fechaIso(fecha) {
  const [dia, mes, anio] = String(fecha || '').split('/');
  return dia && mes && anio ? `${anio}-${mes}-${dia}` : '';
}

function estadoProduccion(fechaVencimiento) {
  return fechaIso(fechaVencimiento) < aIsoLocal()
    ? 'Vencido'
    : 'Listo';
}

export async function listarProducciones() {
  try {
    const { data } = await api.get('/producciones');
    return data
      .map((item) => ({
        id: item.id,
        orden: item.orden,
        codigo_producto: item.codigo,
        nombre_producto: item.nombre,
        cantidad: item.cantidad,
        lote: item.lote,
        fecha_fabricacion: fechaIso(item.fecha_fabricacion),
        fecha_vencimiento: fechaIso(item.fecha_vencimiento),
        estado: estadoProduccion(item.fecha_vencimiento),
      }))
      .sort((a, b) => b.fecha_fabricacion.localeCompare(a.fecha_fabricacion) || b.id - a.id);
  } catch (error) {
    throw new Error(extraerMensajeError(error, 'No se pudieron cargar las producciones.'), {
      cause: error,
    });
  }
}

export async function editarProduccion(id, datos) {
  try {
    const { data } = await api.put(`/producciones/${id}`, datos);
    return data;
  } catch (error) {
    throw new Error(extraerMensajeError(error, 'No se pudo editar la producción.'), {
      cause: error,
    });
  }
}
