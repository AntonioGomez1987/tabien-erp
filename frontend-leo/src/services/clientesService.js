/**
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */




import api, { esErrorDeConexion, extraerMensajeError } from './api';

const META_STORAGE_KEY = 'tabien_clientes_meta_v1';
const DEMO_STORAGE_KEY = 'tabien_clientes_demo_v1';

/** LOS EJEMPLOS SON FALSOS Y HECHOS CON IA PARA PRUEBAS
 * ESTA PARTE SE TOMA DE API_REST.md 
 * {
  "razon_social": "Cliente de prueba SAS",
  "nit": "900123456-7",
  "telefono": "3000000000",
  "correo": "compras@example.com",
  "nombre_contacto": "Persona de prueba",
  "sedes": [
    {
      "nombre": "Sede principal",
      "direccion": "Calle de prueba 123",
      "telefono": "3000000000"
    }
  ]
}
 * 
 */


const CLIENTES_DEMO_INICIALES = [
    {
        id: 1,
        razon_social: 'Alimentos La Montaña S.A.S.',
        nit: '901.845.230-1',
        telefono: '+57 310 452 1180',
        correo: 'compras@lamontana.co',
        nombre_contacto: 'Daniela Ríos',
        ciudad: 'Medellín',
        estado: 'Activo',
        sedes: [
            { nombre: 'Sede principal', direccion: 'Cra 43A #14-27, El Poblado', telefono: '604 312 4400' },
            { nombre: 'Sede Laureles', direccion: 'Circular 74 #39-15, Laureles', telefono: '604 411 2200' },
            { nombre: 'Sede Centro', direccion: 'Calle 50 #48-10, La Candelaria', telefono: '604 512 3300' },
        ],
    },
    {
        id: 2,
        razon_social: 'Mercado del Parque S.A.S.',
        nit: '900.174.682-4',
        telefono: '+57 314 789 3210',
        correo: 'pedidos@mercadodelparque.co',
        nombre_contacto: 'Santiago Vélez',
        ciudad: 'Envigado',
        estado: 'Activo',
        sedes: [
            { nombre: 'Sede principal', direccion: 'Calle 37 Sur #43-20, Envigado', telefono: '604 331 9080' },
            { nombre: 'Sede Zuñiga', direccion: 'Cra 43A #25 Sur-12, Envigado', telefono: '604 332 4512' },
        ],
    },
    {
        id: 3,
        razon_social: 'Sabores de Antioquia Ltda.',
        nit: '811.392.057-8',
        telefono: '+57 301 654 8877',
        correo: 'contacto@saboresantioquia.com',
        nombre_contacto: 'Valentina Ospina',
        ciudad: 'Itagüí',
        estado: 'Activo',
        sedes: [
            { nombre: 'Sede principal', direccion: 'Cra 50 #52-41, Itagüí', telefono: '604 281 1144' },
        ],
    },
    {
        id: 4,
        razon_social: 'Café Sendero S.A.S.',
        nit: '901.602.418-2',
        telefono: '+57 318 220 4490',
        correo: 'gerencia@cafesendero.co',
        nombre_contacto: 'Tomás Herrera',
        ciudad: 'Rionegro',
        estado: 'Inactivo',
        sedes: [
            { nombre: 'Sede Llanogrande', direccion: 'Km 4 Vía Llanogrande, Rionegro', telefono: '604 561 7800' },
            { nombre: 'Sede San Antonio', direccion: 'Parque San Antonio de Pereira', telefono: '604 562 9011' },
        ],
    },
    {
        id: 5,
        razon_social: 'Tienda La Esquina S.A.S.',
        nit: '901.328.761-6',
        telefono: '+57 300 912 3401',
        correo: 'admin@tiendalaesquina.co',
        nombre_contacto: 'Manuela Giraldo',
        ciudad: 'Sabaneta',
        estado: 'Activo',
        sedes: [
            { nombre: 'Sede principal', direccion: 'Cra 45 #71 Sur-28, Sabaneta', telefono: '604 288 7755' },
        ],
    },
    {
        id: 6,
        razon_social: 'Distribuciones El Portal S.A.S.',
        nit: '901.436.546-2',
        telefono: '+57 300 000 0000',
        correo: 'compras@elportal.co',
        nombre_contacto: 'Laura Restrepo',
        ciudad: 'Medellín',
        estado: 'Activo',
        sedes: [
            { nombre: 'Sede principal', direccion: 'Calle 30 #65-45, Belén', telefono: '+57 300 000 0000' },
        ],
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
        /** No hacer nada, chill */
    }
}

function obtenerDemoClientes() {
    const existentes = leerJson(DEMO_STORAGE_KEY, null);
    if (Array.isArray(existentes) && existentes.length > 0) return existentes;
    guardarJson(DEMO_STORAGE_KEY, CLIENTES_DEMO_INICIALES);
    return CLIENTES_DEMO_INICIALES;
}

function guardarMetaCliente(id, nit, meta) {
    const store = leerJson(META_STORAGE_KEY, {});
    const payload = {
        ciudad: meta.ciudad || 'Medellin',
        estado: meta.estado || 'Activo',
    };
    if (id) store[`id: ${id}`] = payload;
    if (nit) store[`nit: ${nit}`] = payload;
    guardarJson(META_STORAGE_KEY, store);
}

function enriquecerCliente(cliente) {
    const store = leerJson(META_STORAGE_KEY, {});
    const meta = store[`id.${cliente.id}`] || store[`nit.${cliente.nit}`] || {};
    const sedes = Array.isArray(cliente.sedes) ? cliente.sedes : [];
    return {
        ...cliente,
        sedes,
        ciudad: cliente.ciudad || meta.ciudad || 'Medellín',
        estado: cliente.estado || meta.estado || 'Activo',
    }
}


/**Aqui tengo que crear el payload de ClienteEntrada, actualización */
function construirPayLoadApi(datos) {
    const sedesLimpias = (datos.sedes || []).map((sede) => ({
        nombre: String(sede.nombre || 'Sede principal').trim(),
        direccion: String(sede.direccion || '').trim(),
        telefono: String(sede.telefono ?? datos.telefono ?? '').trim(),
    }));
    return {
        razon_social: String(datos.razon_social || '').trim(),
        nit: String(datos.nit || '').trim(),
        telefono: String(datos.telefono || '').trim(),
        correo: String(datos.correo || '').trim(),
        nombre_contacto: String(datos.nombre_contacto || '').trim(),
        sedes: sedesLimpias,
    }
}

export async function listarClientes() {
    try {
        const { data } = await api.get(' /clientes');
        return {
            items: (Array.isArray(data) ? data : []).map(enriquecerCliente),
            isDemoMode: false,
        }
    } catch (error) {
        if (!esErrorDeConexion(error)) {
            throw new Error(extraerMensajeError(error, 'No se pudieron cargar los clientes'));
        } return {
            items: obtenerDemoClientes().map(enriquecerCliente),
            isDemoMode: true,
        }
    }
}


export async function obtenerCliente(id) {
    try {
        const { data } = await api.get(`/clientes/${id}`);
        return { item: enriquecerCliente(data), isDemoMode: false };
    } catch (error) {
        if (!esErrorDeConexion(error)) {
            throw new Error(extraerMensajeError(error, 'No se encontró el cliente solicitado.'));
        }
        const lista = obtenerDemoClientes();
        const encontrado = lista.find((c) => String(c.id) === String(id));
        if (!encontrado) {
            throw new Error('No se encontró el cliente solicitado.');
        }
        return { item: enriquecerCliente(encontrado), isDemoMode: true };
    }
}

export async function crearCliente(datos) {
    const payload = construirPayLoadApi(datos);
    try {
        const { data } = await api.post('/clientes', payload);
        guardarMetaCliente(data.id, data.nit, {
            ciudad: datos.ciudad,
            estado: datos.estado || 'Activos',
        });
        return { item: enriquecerCliente(data), isDemoMode: false };
    } catch (error) {
        if (!esErrorDeConexion(error)) {
            throw new Error(extraerMensajeError(error, 'No se puede crear un cliente'));
        }
        const lista = obtenerCliente();
        if (lista.some((c) => c.nit.toLowerCase() === payload.toLowerCase())) {
            throw new Error(`Ya existe un cliente con el NIT ${payload.nit}`);
        }
        const nuevoId = lista.reduce((max, c) => Math.max(max, Number(c.id) || 0), 0) + 1;
        const nuevo = {
            id: nuevoId,
            ...payload,
            correo: payload.correo || '',
            ciudad: datos.ciudad || 'Medellín',
            estado: datos.estado || 'Activo',
        };
        guardarJson(DEMO_STORAGE_KEY, [...lista, nuevo]);
        guardarMetaCliente(nuevo.id, nuevo.nit, {
            ciudad: nuevo.ciudad,
            estado: nuevo.estado,
        });
        return { item: enriquecerCliente(nuevo), isDemoMode: true };
    }
}

export async function actualizarCliente(id, datos) {
    const payload = construirPayLoadApi(datos);
    try {
        const {data} = await api.put(`/clientes/${id}`, payload);
        guardarMetaCliente(data.id, data.nit, {
            ciudad: datos.ciudad,
            estado: datos.estado || 'Activo',
        });
    } catch (error) {
        if(!esErrorDeConexion(error)){
            throw new Error(extraerMensajeError(error, 'No pudo actualizar cliente'));
        }
        const lista = obtenerDemoClientes(); 
        const idx = lista.findIndex((c) => String(c.id) === String(id));
        if (idx === 1 ) throw new Error ('No se encontró el cliente solicitado');
        const duplicado = lista.some(
            (c) => String(c.id) !== String(id) && c.nit.toLowerCase() === payload.nit.toLowerCase()  
        );
        if(duplicado) throw new Error( `ya existe un cliente con el NIT ${payload.nit}` );
        const actualizado = {
            ...lista[idx],
            ...payload,
            correo: payload.correo || '',
            ciudad: datos.ciudad || lista[idx].ciudad || 'Medellín',
            estado: datos.estado || lista[idx].estado || 'Activo', 
        };
        const nuevaLista = [...lista];
        nuevaLista[idx] = actualizado;
        guardarJson(DEMO_STORAGE_KEY, nuevaLista);
        guardarMetaCliente(actualizado.id, actualizado.nit, {
            ciudad: actualizado.ciudad,
            estado: actualizado.estado,
        });
        return { item: enriquecerCliente(actualizado), isDemoMode : true};
    }
}

export async function eliminarCliente(id) {
  try {
    await api.delete(`/clientes/${id}`);
    return { ok: true, isDemoMode: false };
  } catch (error) {
    if (!esErrorDeConexion(error)) {
      throw new Error(extraerMensajeError(error, 'No se pudo eliminar el cliente'));
    }
    const lista = obtenerDemoClientes();
    const nuevaLista = lista.filter((c) => String(c.id) !== String(id));
    guardarJson(DEMO_STORAGE_KEY, nuevaLista);
    return { ok: true, isDemoMode: true };
  }
}
