import api, { extraerMensajeError } from './api';
import { aIsoLocal } from '../utils/formatters';

function fechaIso(fecha) {
  const [dia, mes, anio] = String(fecha || '').split('/');
  return dia && mes && anio ? `${anio}-${mes}-${dia}` : '';
}

export async function listarInventarioLotes() {
  try {
    const { data } = await api.get('/inventario/lotes');
    return data.map((item) => ({
      codigo_producto: item.codigo,
      cantidad: item.cantidad,
      lote: item.lote,
      fecha_fabricacion: fechaIso(item.fecha_fabricacion),
      fecha_vencimiento: fechaIso(item.fecha_vencimiento),
      estado: fechaIso(item.fecha_vencimiento) < aIsoLocal()
        ? 'Vencido'
        : 'Listo',
    }));
  } catch (error) {
    throw new Error(extraerMensajeError(error, 'No se pudo consultar el inventario.'), {
      cause: error,
    });
  }
}

export function calcularInventarioPorProducto(lotes, codigoProducto) {
  const codigo = String(codigoProducto || '').trim().toUpperCase();
  const delProducto = (lotes || []).filter(
    (item) => String(item.codigo_producto || '').trim().toUpperCase() === codigo
  );
  const vigentes = delProducto.filter(
    (item) => item.estado !== 'Vencido' && Number(item.cantidad) > 0
  );
  const porFabricacion = [...delProducto].sort(
    (a, b) => b.fecha_fabricacion.localeCompare(a.fecha_fabricacion)
  );
  const porVencimiento = [...vigentes].sort(
    (a, b) => a.fecha_vencimiento.localeCompare(b.fecha_vencimiento)
  );

  return {
    unidadesDisponibles: vigentes.reduce((total, item) => total + Number(item.cantidad || 0), 0),
    ultimoLote: porFabricacion[0]?.lote || null,
    proximoVencimiento: porVencimiento[0]?.fecha_vencimiento || null,
  };
}
