/**
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */

import api, { esErrorDeConexion, extraerMensajeError } from './api';
import { normalizarCodigoApi } from '../utils/formatters';

const META_STORAGE_KEY = 'tabien_productos_meta_v1';
const DEMO_STORAGE_KEY = 'tabien_productos_demo_v1';

const PRODUCTOS_DEMO_INICIALES = [
  {
    id: 1,
    codigo: 'EMP001',
    nombre: 'Empanada de carne',
    precio: 4200,
    dias_vencimiento: 5,
    descripcion: 'Empanada tradicional preparada con ingredientes seleccionados. Producto de muestra para el catálogo TABien.',
    disponible: true,
  },
  {
    id: 2,
    codigo: 'EMP002',
    nombre: 'Empanada de pollo',
    precio: 4000,
    dias_vencimiento: 5,
    descripcion: 'Empanada artesanal rellena de pollo desmechado sazonado con especias de la casa.',
    disponible: true,
  },
  {
    id: 3,
    codigo: 'EMP003',
    nombre: 'Empanada vegetariana',
    precio: 3900,
    dias_vencimiento: 4,
    descripcion: 'Opción vegetariana con mezcla de vegetales frescos salteados y masa crocante de maíz.',
    disponible: true,
  },
  {
    id: 4,
    codigo: 'EMP004',
    nombre: 'Empanada de queso',
    precio: 3800,
    dias_vencimiento: 4,
    descripcion: 'Empanada rellena de queso campesino derretido con textura suave y dorada.',
    disponible: true,
  },
  {
    id: 5,
    codigo: 'EMP005',
    nombre: 'Empanada ranchera',
    precio: 4500,
    dias_vencimiento: 5,
    descripcion: 'Receta especial estilo ranchero con carne desmechada, chorizo y maíz tierno.',
    disponible: false,
  },
  {
    id: 6,
    codigo: 'EMP006',
    nombre: 'Empanada de iglesia',
    precio: 3600,
    dias_vencimiento: 3,
    descripcion: 'Clásica empanada tradicional de papa y guiso criollo preparada al estilo antioqueño.',
    disponible: true,
  },
];

function leerJson(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    return raw ? JSON.parse(raw) : fallback;
  } catch {
    return fallback;
  }
}

function guardarJson(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // Ignora errores de cuota en localStorage
  }
}

function obtenerDemoProductos() {
  const existentes = leerJson(DEMO_STORAGE_KEY, null);
  if (Array.isArray(existentes) && existentes.length > 0) return existentes;
  guardarJson(DEMO_STORAGE_KEY, PRODUCTOS_DEMO_INICIALES);
  return PRODUCTOS_DEMO_INICIALES;
}

function guardarMetaProducto(id, codigo, meta) {
  const store = leerJson(META_STORAGE_KEY, {});
  const payload = {
    descripcion:
      meta.descripcion ??
      'Empanada tradicional preparada con ingredientes seleccionados. Producto del catálogo TABien.',
    disponible: typeof meta.disponible === 'boolean' ? meta.disponible : true,
  };
  if (id) store[`id:${id}`] = payload;
  if (codigo) store[`cod:${normalizarCodigoApi(codigo)}`] = payload;
  guardarJson(META_STORAGE_KEY, store);
}

function enriquecerProducto(producto) {
  const store = leerJson(META_STORAGE_KEY, {});
  const codigoNorm = normalizarCodigoApi(producto.codigo);
  const meta = store[`id:${producto.id}`] || store[`cod:${codigoNorm}`] || {};
  return {
    ...producto,
    codigo: codigoNorm,
    descripcion:
      producto.descripcion ??
      meta.descripcion ??
      'Empanada tradicional preparada con ingredientes seleccionados. Producto del catálogo TABien.',
    disponible:
      typeof producto.disponible === 'boolean'
        ? producto.disponible
        : typeof meta.disponible === 'boolean'
          ? meta.disponible
          : true,
  };
}

function construirPayloadApi(datos) {
  return {
    codigo: normalizarCodigoApi(datos.codigo),
    nombre: String(datos.nombre || '').trim(),
    precio: Number.parseInt(datos.precio, 10),
    dias_vencimiento: Number.parseInt(datos.dias_vencimiento, 10),
  };
}

export async function listarProductos() {
  try {
    const { data } = await api.get('/productos');
    return {
      items: (Array.isArray(data) ? data : []).map(enriquecerProducto),
      isDemoMode: false,
    };
  } catch (error) {
    if (!esErrorDeConexion(error)) {
      throw new Error(extraerMensajeError(error, 'No se pudieron cargar los productos.'), { cause: error });
    }
    return {
      items: obtenerDemoProductos().map(enriquecerProducto),
      isDemoMode: true,
    };
  }
}

export async function obtenerProducto(id) {
  try {
    const { data } = await api.get(`/productos/${id}`);
    return { item: enriquecerProducto(data), isDemoMode: false };
  } catch (error) {
    if (!esErrorDeConexion(error)) {
      throw new Error(extraerMensajeError(error, 'No se encontró el producto solicitado.'), { cause: error });
    }
    const lista = obtenerDemoProductos();
    const encontrado = lista.find((p) => String(p.id) === String(id));
    if (!encontrado) {
      throw new Error('No se encontró el producto solicitado.', { cause: error });
    }
    return { item: enriquecerProducto(encontrado), isDemoMode: true };
  }
}

export async function crearProducto(datos) {
  const payload = construirPayloadApi(datos);
  try {
    const { data } = await api.post('/productos', payload);
    guardarMetaProducto(data.id, data.codigo, {
      descripcion: datos.descripcion,
      disponible: datos.disponible,
    });
    return { item: enriquecerProducto(data), isDemoMode: false };
  } catch (error) {
    if (!esErrorDeConexion(error)) {
      throw new Error(extraerMensajeError(error, 'No se pudo crear el producto.'), { cause: error });
    }
    const lista = obtenerDemoProductos();
    if (lista.some((p) => normalizarCodigoApi(p.codigo) === payload.codigo)) {
      throw new Error(`Ya existe un producto con el código ${payload.codigo}.`, { cause: error });
    }
    const nuevoId = lista.reduce((max, p) => Math.max(max, Number(p.id) || 0), 0) + 1;
    const nuevo = {
      id: nuevoId,
      ...payload,
      descripcion:
        datos.descripcion ||
        'Empanada tradicional preparada con ingredientes seleccionados. Producto del catálogo TABien.',
      disponible: typeof datos.disponible === 'boolean' ? datos.disponible : true,
    };
    guardarJson(DEMO_STORAGE_KEY, [...lista, nuevo]);
    guardarMetaProducto(nuevo.id, nuevo.codigo, nuevo);
    return { item: enriquecerProducto(nuevo), isDemoMode: true };
  }
}

export async function actualizarProducto(id, datos) {
  const payload = construirPayloadApi(datos);
  try {
    const { data } = await api.put(`/productos/${id}`, payload);
    guardarMetaProducto(data.id, data.codigo, {
      descripcion: datos.descripcion,
      disponible: datos.disponible,
    });
    return { item: enriquecerProducto(data), isDemoMode: false };
  } catch (error) {
    if (!esErrorDeConexion(error)) {
      throw new Error(extraerMensajeError(error, 'No se pudo actualizar el producto.'), { cause: error });
    }
    const lista = obtenerDemoProductos();
    const idx = lista.findIndex((p) => String(p.id) === String(id));
    if (idx === -1) throw new Error('No se encontró el producto solicitado.', { cause: error });
    const duplicado = lista.some(
      (p) => String(p.id) !== String(id) && normalizarCodigoApi(p.codigo) === payload.codigo
    );
    if (duplicado) {
      throw new Error(`Ya existe un producto con el código ${payload.codigo}.`, { cause: error });
    }
    const actualizado = {
      ...lista[idx],
      ...payload,
      descripcion: datos.descripcion ?? lista[idx].descripcion,
      disponible:
        typeof datos.disponible === 'boolean' ? datos.disponible : lista[idx].disponible,
    };
    const nuevaLista = [...lista];
    nuevaLista[idx] = actualizado;
    guardarJson(DEMO_STORAGE_KEY, nuevaLista);
    guardarMetaProducto(actualizado.id, actualizado.codigo, actualizado);
    return { item: enriquecerProducto(actualizado), isDemoMode: true };
  }
}

export async function eliminarProducto(id) {
  try {
    await api.delete(`/productos/${id}`);
    return { ok: true, isDemoMode: false };
  } catch (error) {
    if (!esErrorDeConexion(error)) {
      throw new Error(extraerMensajeError(error, 'No se pudo eliminar el producto.'), { cause: error });
    }
    const lista = obtenerDemoProductos();
    guardarJson(
      DEMO_STORAGE_KEY,
      lista.filter((p) => String(p.id) !== String(id))
    );
    return { ok: true, isDemoMode: true };
  }
}
