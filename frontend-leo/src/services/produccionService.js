/**
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */



 
import { aIsoLocal, normalizarCodigoApi, sumarDias } from '../utils/formatters';

const LOTES_STORAGE_KEY = 'tabien_produccion_lotes_v1';

/**
 * Lotes iniciales sincronizados con el diseño del mockup (fechas relativas a hoy o históricas).
 */
const LOTES_INICIALES = [
  {
    id: 1,
    lote: 'LOT-0251',
    codigo_producto: 'EMP001',
    nombre_producto: 'Empanada de carne',
    cantidad: 240,
    fecha_fabricacion: '2026-12-14',
    fecha_vencimiento: '2026-12-19',
    estado: 'En proceso',
  },
  {
    id: 2,
    lote: 'LOT-0250',
    codigo_producto: 'EMP004',
    nombre_producto: 'Empanada de queso',
    cantidad: 150,
    fecha_fabricacion: '2026-12-13',
    fecha_vencimiento: '2026-12-17',
    estado: 'Listo',
  },
  {
    id: 3,
    lote: 'LOT-0249',
    codigo_producto: 'EMP003',
    nombre_producto: 'Empanada vegetariana',
    cantidad: 96,
    fecha_fabricacion: '2026-12-12',
    fecha_vencimiento: '2026-12-16',
    estado: 'Listo',
  },
  {
    id: 4,
    lote: 'LOT-0248',
    codigo_producto: 'EMP002',
    nombre_producto: 'Empanada de pollo',
    cantidad: 180,
    fecha_fabricacion: '2026-12-10',
    fecha_vencimiento: '2026-12-15',
    estado: 'Listo',
  },
  {
    id: 5,
    lote: 'LOT-0247',
    codigo_producto: 'EMP006',
    nombre_producto: 'Empanada de iglesia',
    cantidad: 84,
    fecha_fabricacion: '2026-12-11',
    fecha_vencimiento: '2026-12-14',
    estado: 'Listo',
  },
  {
    id: 6,
    lote: 'LOT-0246',
    codigo_producto: 'EMP002',
    nombre_producto: 'Empanada de pollo',
    cantidad: 200,
    fecha_fabricacion: '2026-12-06',
    fecha_vencimiento: '2026-12-11',
    estado: 'Vencido',
  },
];

function leerLotes() {
  try {
    const raw = localStorage.getItem(LOTES_STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (Array.isArray(parsed)) return parsed;
    }
  } catch {
    // fallback a iniciales
  }
  try {
    localStorage.setItem(LOTES_STORAGE_KEY, JSON.stringify(LOTES_INICIALES));
  } catch {
    // ignora cuota
  }
  return LOTES_INICIALES;
}

function guardarLotes(lotes) {
  try {
    localStorage.setItem(LOTES_STORAGE_KEY, JSON.stringify(lotes));
  } catch {
    // ignora cuota
  }
}

/**
 * Calcula estado efectivo de un lote respecto a la fecha actual (si venció, marca 'Vencido').
 */
function normalizarEstadoLote(lote) {
  const hoy = aIsoLocal(new Date());
  if (lote.fecha_vencimiento && lote.fecha_vencimiento < hoy) {
    return { ...lote, estado: 'Vencido' };
  }
  return lote;
}

/**
 * Nota de arquitectura: El backend actual (api/main.py) aún no expone endpoints REST para /produccion.
 * Este servicio mantiene el contrato asíncrono listo para conectarse a axios en cuanto existan,
 * operando con persistencia local sincronizada con los productos reales del catálogo.
 */
export async function listarLotes() {
  const lotes = leerLotes().map(normalizarEstadoLote);
  return [...lotes].sort((a, b) => {
    if (a.fecha_fabricacion !== b.fecha_fabricacion) {
      return b.fecha_fabricacion.localeCompare(a.fecha_fabricacion);
    }
    return Number(b.id) - Number(a.id);
  });
}

export async function sugerirSiguienteCodigoLote() {
  const lotes = leerLotes();
  let maxNum = 251;
  for (const item of lotes) {
    const match = String(item.lote || '').match(/(\d+)/);
    if (match) {
      maxNum = Math.max(maxNum, Number.parseInt(match[1], 10));
    }
  }
  return `LOT-${String(maxNum + 1).padStart(4, '0')}`;
}

export async function registrarLote({
  producto,
  cantidad,
  lote,
  fecha_fabricacion,
  estado = 'En proceso',
}) {
  if (!producto) {
    throw new Error('Debes seleccionar un producto válido.');
  }
  const cantNum = Number.parseInt(cantidad, 10);
  if (Number.isNaN(cantNum) || cantNum <= 0) {
    throw new Error('La cantidad debe ser un número entero mayor que cero.');
  }
  const codigoLote = String(lote || '').trim().toUpperCase();
  if (!codigoLote) {
    throw new Error('El código de lote es obligatorio.');
  }
  if (!fecha_fabricacion) {
    throw new Error('La fecha de fabricación es obligatoria.');
  }

  const lotesActuales = leerLotes();
  if (lotesActuales.some((item) => item.lote.toUpperCase() === codigoLote)) {
    throw new Error(`Ya existe un registro con el lote ${codigoLote}.`);
  }

  const fecha_vencimiento = sumarDias(fecha_fabricacion, producto.dias_vencimiento || 5);
  const nuevoId = lotesActuales.reduce((max, item) => Math.max(max, Number(item.id) || 0), 0) + 1;

  const nuevoLote = normalizarEstadoLote({
    id: nuevoId,
    lote: codigoLote,
    codigo_producto: normalizarCodigoApi(producto.codigo),
    nombre_producto: producto.nombre,
    cantidad: cantNum,
    fecha_fabricacion,
    fecha_vencimiento,
    estado,
  });

  const actualizados = [nuevoLote, ...lotesActuales];
  guardarLotes(actualizados);
  return nuevoLote;
}

export async function actualizarEstadoLote(id, nuevoEstado) {
  const lotes = leerLotes();
  const actualizados = lotes.map((l) =>
    String(l.id) === String(id) ? { ...l, estado: nuevoEstado } : l
  );
  guardarLotes(actualizados);
  return actualizados.find((l) => String(l.id) === String(id));
}

/**
 * Calcula inventario disponible, último lote y próximo vencimiento por código de producto.
 */
export function calcularInventarioPorProducto(lotes, codigoProducto) {
  const codigo = normalizarCodigoApi(codigoProducto);
  const delProducto = (lotes || []).filter(
    (l) => normalizarCodigoApi(l.codigo_producto) === codigo
  );
  const vigentes = delProducto.filter((l) => l.estado !== 'Vencido');
  const unidadesDisponibles = vigentes.reduce((acc, l) => acc + (Number(l.cantidad) || 0), 0);
  const ordenadosPorFecha = [...delProducto].sort((a, b) =>
    b.fecha_fabricacion.localeCompare(a.fecha_fabricacion)
  );
  const proximosVencer = [...vigentes].sort((a, b) =>
    a.fecha_vencimiento.localeCompare(b.fecha_vencimiento)
  );

  return {
    unidadesDisponibles,
    ultimoLote: ordenadosPorFecha[0]?.lote || null,
    proximoVencimiento: proximosVencer[0]?.fecha_vencimiento || null,
  };
}
