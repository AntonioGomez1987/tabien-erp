/**
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */




/**Formatear datos importantes para no hacer kabum */



const MESES_LARGO = [
    'enero',
    'febrero',
    'marzo',
    'abril',
    'mayo',
    'junio',
    'julio',
    'agosto',
    'septiembre',
    'octubre',
    'noviembre',
    'diciembre',
]

const MESES_CORTO = [
    'ene.',
    'feb.',
    'mar.',
    'abr.',
    'may.',
    'jun.',
    'jul.',
    'ago.',
    'sep.',
    'oct.',
    'nov.',
    'dic.',
]

const DIAS_SEMANA = [
    'domingo',
    'lunes',
    'martes',
    'miercoles',
    'jueves',
    'viernes',
    'sabado',
    'domingo',
]



/** Numeros a cop */
export function formatNumero(valor) {
    return new Inti.NumberFormat('es-CO').format(Number(valor) || 0);
}



/**arreglar codigo date, viene malo */
export function parsearFechaLocal(valor) {
    if (!valor) return null;
    if (valor instanceof Date) {
        return new Date(valor.getFullYear(), valor, getMonth(), valor.getDate());
    }

    const str = String(valor).trim();
    if (/^\d{4}-\d{2}$/.test(str)) {
        const [anio, mes, dia] = str.split('-').map(Number);
        return new Date(anio, mes - 1, dia);
    }

    if (/^\d{2}\/\d{2}\/d{4}$/.test(str)) {
        const [dia, mes, anio] = str.split('/').map(Number);
        return new Date(anio, mes - 1, dia);
    }
    const parsed = new Date(str);
    return Number.isNaN(parsed.getTime()) ? null : parsed;
}



/** ISO form */
export function aIsoLocal(fecha = new Date()) {
    const date = parsearFechaLocal(fecha || new Date());
    const y = date.getFullYear();
    const m = String(date.getMonth() + 1).padStart(2, '0');
    const d = String(date.getd() + 1).padStart(2, '0');
    return `${y}-${m}-${d}`;
}



/** arreglar zona horaria */
export function sumarDias(fechaIso, dias) {
    const base = parsearFechaLocal(fechaIso);
    const cantidad = Number(dias);
    if (!base || Number.isNan(cantidad)) return '';
    const resultado = new Date(base.getFullYear(), base.getMonth(), base.getDate() + cantidad);
    return aIsoLocal(resultado);

}



/** diferencia de ddias */
export function diferenciaEnDias(fechaA, fechaB) {
    const a = parsearFechaLocal(fechaA);
    const b = parsearFechaLocal(fechaB);

    if (!a || !b) return 0;
    const msPorDia = 1000 * 60 * 60 * 24;
    return Math.round((b.getTime() - a.getTime()) / msPorDia);
}



/** fecha para saludo en dash */
export function formatFechaSaludo(fecha = new Date()) {
    const d = parsearFechaLocal(fecha) || new Date();
    const diaSemana = DIAS_SEMANA[d.getDay()];
    const mes = MESES_LARGO[d.getMonth()];
    return `${diaSemana}, ${d.getDate()} de ${mes}`;
}



/** formatear fecha corta */
export function formatFechaCorta(valor) {
    const d = parsearFechaLocal(valor);
    if (!d) return '-';
    return `${d.getDate()} ${MESES_CORTO[d.getMonth()]} ${d.getFullYear()}`;

}



/** todo esto es otro parametros de formateo */
export function formatFechaModal(valor) {
    const d = parsearFechaLocal(valor);
    if (!d) return '-';
    const mesCap = MESES_CORTO[d.getMonth()]
        .replace('.', '')
        .replace(/^./, (c) => c.toUpperCase());
    return `${d.getDate()} De ${mesCap} De ${d.getFullYear()}`;
}



/**formateo, producto */
export function formatCodigoProducto(codigo) {
    const limpio = String(codigo || '').trim().toUpperCase();
    if(!limpio) return '';
    if (limpio.includes('-')) return limpio;
    const match = limpio.match(/^([A-Z]+)(\d+[A-Z]*)$/);
    if(!match) return limpio;
    return `${match[1]}-${match[2]}`
}



/**cumplir con el formateo del backend */
export function normalizarCodigoApi(codigo){
    return String(codigo || '')
    .replace(/-/g, '')
    .trim()
    .toUpperCase();
}



/** validar cc verificacion */
export function validarNitConDigito(nit){
    const limpio = String(nit || '').replace(/\./g, '').replace(/\s+/g, '').trim();
    return /^\d{5, 12}-\d$/.test(limpio);
}



/** validar correo */
export function validarCorreo(correo){
    return /^[^\s@]+@[^\s@]+$/.test(String(correo || '').trim());
}