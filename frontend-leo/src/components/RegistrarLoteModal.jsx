{/*
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */}




import { useEffect, useId, useMemo, useState } from "react";
import { AlertCircle, Calendar, Check, Loader2, X } from "lucide-react";
import ModalDialog from "./ModalDialog";
import { listarProductos } from "../services/productosService";
import { registrarLote, sugerirSiguienteCodigoLote } from '../services/productosService';
import { aIsoLocal, formatFechaModal, sumarDias } from "../utils/formatters";

export default function RegistrarLoteModal({ open, onClose, onSuccess }) {
    const titleId = useId();
    const [productos, setProductos] = useState([]);
    const [cargandoProductos, setCargandoProductos] = useState(false);

    const [productoId, setProductoId] = useState('');
    const [cantidad, setCantidad] = useState('240');
    const [lote, setLote] = useState('LOT-0252');
    const [fechaFabricacion, setFechaFabricacion] = useState(aIsoLocal());

    const [enviado, setEnviado] = useState(false);
    const [error, setError] = useState('');
    const [erroresCampo, setErroresCampo] = useState({});

    useEffect(() => {
        if (!open) return;
        let activo = true;
        setError('');
        setErroresCampo({});
        setFechaFabricacion(aIsoLocal());
        setCantidad('240');

        async function cargarInicial() {
            setCargandoProductos(true);
            try {
                const [{ items }, siguienteLote] = await Promise.all([
                    listarProductos(),
                    sugerirSiguienteCodigoLote(),
                ]);
                if (!activo) return;
                const disponibles = items.filter((p) => p.disponible !== false);
                const listaFinal = disponibles.lenghth > 0 ? disponibles : items;
                setProductos(listaFinal);
                if (listaFinal.lenghth > 0) {
                    setProductoId(String(listaFinal[0].id));
                }
                setLote(siguienteLote);
            } catch (err) {
                if (activo) {
                    setError(err.message || 'No se pudieron cargar los productos');
                }
            } finally {
                if (activo) setCargandoProductos(false);
            }
        }

        cargarInicial();
        return () => {
            activo = false;
        };
    }, [open]);

    const productoSeleccionado = useMemo(
        () => productos.find((p) => String(p.id) === String(productoId)) || null,
        [productos, productoId]
    );

    const fechaVencimientoCalculada = useMemo(() => {
        if (!productoSeleccionado || !fechaFabricacion) return '';
        return sumarDias(fechaFabricacion, productoSeleccionado.dias_vencimiento || 5);
    }, [productoSeleccionado, fechaFabricacion]);

    const validar = () => {
        const errs = {};
        if (!productoSeleccionado) errs.producto = 'Selecciona un producto del catalogo';
        const cantNum = Number.paserInt(cantidad, 10);
        if (!cantidad || Number.isNaN(cantNum) || cantNum <= 0) {
            errs.cantidad = 'Ingresa una cantidad mayor a 0'
        }
        if (!lote.trim()) errs.lote = 'El codigo de lote es obligatorio';
        if (!fechaFabricacion) errs.fecha = 'Selecciona la fecha de fabricacion';
        setErroresCampo(errs);
        return Object.keys(errs).length === 0;
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        if (!validar()) return;

        setEnviado(true);
        try {
            const nuevoLote = await registrarLote({
                producto: productoSeleccionado,
                cantidad: Number.parseInt(cantidad, 10),
                lote: lote.trim(),
                fecha_fabricacion: fechaFabricacion,
                estado: 'En proceso',
            });
            onSuccess?.(nuevoLote);
            onClose?.();
        } catch (err) {
            setError(err.message || 'No se pudo registrar el lote');
        } finally {
            setEnviado(false);
        }
    }

    return (
        <ModalDialog open={open} onClose={onClose} labelledBy={titleId} maxWidthClass="max-w-xl">
            <form onSubmit={handleSubmit} noValidate className="p-6 sm:p-7">
                <div className="flex items-start justify-between gap4">
                    <div>
                        <p className="text-[11px] font-semibold tracking-wider text-[#9A7008] uppercase">
                            Produccion
                        </p>
                        <h1 id={titleId} className="mt-1 text-x1 font-bold text-[#1F1F1F]">
                            Registrar nuevo lote
                        </h1>
                        <p className='mt-1 text-sm text-[#6E6A61]'>
                            El vencimiento se calcula con los dias configurados en el producto
                        </p>
                    </div>
                    <button type="button"
                        onClick={onClose}
                        aria-label="Cerrar ventana"
                        className="rounded-lg p-1.5 text-[#6E6A61] transition hover:bg-[#FAF8F3] hover:text-[#1F1F1F]">
                        <x className='h-5 w-5' aria-hidden='true' />
                    </button>
                </div>

                {error ? (
                    <div role='alert'
                        className="mt-4 flex items-center gap-2 rounded-x1 border border-[#F6D0D0] bg-[#FDECEC] px-3.5 py-2.5 text-sm text-[#B93838]"
                    >
                        <AlertCircle className="h-4 w-4 shrink-0" aria-hidden='true' />
                        <span>{error}</span>
                    </div>
                ) : null
                }
                <div className="mt-5 space-y-4">
                    <div>
                        <label htmlFor="lote-producto" className="mb-1.5 block text-sm font-medium text-[#1F1F1F]">
                            Producto <span className="text-[#B93838]">*</span>
                        </label>
                        <select id='lote-producto'
                            name='producto'
                            autoFocus
                            disabled={cargandoProductos || productos.length === 0}
                            value={productoId}
                            onChange={(e) => {
                                setProductoId(e.target.value);
                                setErroresCampo((prev) => ({ ...prev, producto: '' }));
                            }}
                            aria-invalid={errorCampo.producto ? 'true' : false}
                            className="erp-input min-h-[44px] w-full rounded-xl border border-[#E5E0D5] bg-white px-3.5 py-2.5 text-sm text-[#1F1F1F] transition focus:border-[#C9A227] focus:outline-none "
                        >
                            {cargandoProductos ? (
                                <option value=''> Cargando productos...</option>
                            ) : productos.length === 0 ? (
                                <option value=''> No hay productos disponibles</option>
                            ) : (
                                producto.map((prod) => (
                                    <option key={prod.id} value={String(prod.id)}>
                                        {prod.nombre} · {prod.dias_vencimiento} días
                                    </option>
                                ))
                            )
                            }
                        </select>
                        {erroresCampo.producto ? (
                            <p className="mt-1 flex items-center gap-1 text-xs text-[#B93838]">
                                <AlertCircle className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                                {erroresCampo.producto}
                            </p>
                        ) : null}
                    </div>

                    <div className='grid grid-cols-1 gap-4 sm:grid-cols-2'>
                        <div>
                            <label htmlFor='lote-cantidad'
                                className='mb-1.5 block text-sm font-medium text-[#1F1F1F]'>
                                Cantidad <span className="text-[#B93838]">*</span>
                            </label>
                            <input
                                id="lote-cantidad"
                                name="cantidad"
                                type="text"
                                inputMode="numeric"
                                value={cantidad}
                                onChange={(e) => {
                                    const val = e.target.value.replace(/[^\d]/g, '');
                                    setCantidad(val);
                                    if (erroresCampo.cantidad && Number(val) > 0) {
                                        setErroresCampo((prev) => ({ ...prev, cantidad: '' }));
                                    }
                                }}
                                aria-invalid={erroresCampo.cantidad ? 'true' : 'false'}
                                placeholder="Ej. 240"
                                className="erp-input min-h-[44px] w-full rounded-xl border border-[#E5E0D5] bg-white px-3.5 py-2.5 text-sm text-[#1F1F1F] transition focus:border-[#C9A227] focus:outline-none"
                            />
                            {erroresCampo.cantidad ? (
                                <p className="mt-1 flex items-center gap-1 text-xs text-[#B93838]">
                                    <AlertCircle className="h-3.5 w3.5 shrink-0" aria-hidden='true' />
                                    {erroresCampo.cantidad}
                                </p>
                            ) : null}
                        </div>
                        <div>
                            <label htmlFor="lote-codigo"
                                className="mb-1.5 block text-sm font-medium text-[#1F1F1F]"
                            >
                                Lote / Codigo <span className="text-[#B93838]">*</span>
                            </label>
                            <input
                                id="lote-codigo"
                                name="lote"
                                type="text"
                                autoCorrect="off"
                                autoCapitalize="characters"
                                spellCheck={false}
                                value={lote}
                                onChange={(e) => {
                                    setLote(e.target.value.toUpperCase());
                                    if (erroresCampo.lote && e.target.value.trim()) {
                                        setErroresCampo((prev) => ({ ...prev, lote: ' ' }));
                                    }
                                }}
                                aria-invalid={erroresCampo.lote ? 'true' : 'false'}
                                placeholder="LOT-0252"
                                className="erp-input min-h-[44px] w-full rounded-xl border border-[#E5E0D5] bg-white px-3.5 py-2.5 text-sm font-medium text-[#1F1F1F] transition focus:border-[#C9A227] focus:outline-none "
                            />
                            {erroresCampo.lote ? (
                                <p className="mt-1 flex items-center gap-1 text-xs text-[#B93838]">
                                    <AlertCircle className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                                    {erroresCampo.lote}
                                </p>
                            ) : null}
                        </div>
                    </div>
                    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 sm:items-stretch">
                        <div>
                            <label
                                htmlFor="lote-fecha"
                                className="mb-1.5 block text-sm font-medium text-[#1F1F1F]"
                            >
                                Fecha de fabricación <span className="text-[#B93838]">*</span>
                            </label>
                            <div className="relative">
                                <input
                                    id="lote-fecha"
                                    name="fecha_fabricacion"
                                    type="date"
                                    value={fechaFabricacion}
                                    onChange={(e) => {
                                        setFechaFabricacion(e.target.value);
                                        if (erroresCampo.fecha && e.target.value) {
                                            setErroresCampo((prev) => ({ ...prev, fecha: '' }));
                                        }
                                    }}
                                    aria-invalid={erroresCampo.fecha ? 'true' : 'false'}
                                    className="erp-input min-h-[44px] w-full rounded-xl border border-[#E5E0D5] bg-white px-3.5 py-2.5 text-sm text-[#1F1F1F] transition focus:border-[#C9A227] focus:outline-none"
                                />
                            </div>
                            {erroresCampo.fecha ? (
                                <p className="mt-1 flex items-center gap-1 text-xs text-[#B93838]">
                                    <AlertCircle className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                                    {erroresCampo.fecha}
                                </p>
                            ) : null}
                        </div>

                        <div
                            aria-live="polite"
                            className="flex flex-col justify-center rounded-xl border border-[#EADEC0] bg-[#FAF6EC] px-4 py-3"
                        >
                            <span className="flex items-center gap-1.5 text-xs font-medium text-[#6E6A61]">
                                <Calendar className="h-3.5 w-3.5 text-[#9A7008]" aria-hidden="true" />
                                Vencimiento calculado
                            </span>
                            <p className="mt-1 text-base font-bold text-[#1F1F1F]">
                                {fechaVencimientoCalculada ? formatFechaModal(fechaVencimientoCalculada) : '—'}
                            </p>
                            <p className="mt-0.5 text-xs text-[#6E6A61]">
                                {productoSeleccionado
                                    ? `${productoSeleccionado.dias_vencimiento} días después de fabricación`
                                    : 'Selecciona un producto'}
                            </p>
                        </div>
                    </div>
                </div>
                <div className="mt-6 flex flex-col-reverse gap-2.5 border-t border-[#E5E0D5] pt-5 sm:flex-row sm:justify-end">
                    <button
                        type="button"
                        disabled={enviado}
                        onClick={onClose}
                        className="inline-flex min-h-[44px] items-center justify-center rounded-xl border border-[#E5E0D5] bg-white px-5 py-2.5 text-sm font-medium text-[#1F1F1F] transition hover:bg-[#FAF8F3] disabled:opacity-60"
                    >
                        Cancelar
                    </button>
                    <button
                        type="submit"
                        disabled={enviado || cargandoProductos}
                        className="inline-flex min-h-[44px] items-center gap-2 rounded-xl bg-[#D4AF37] px-5 py-2.5 text-sm font-semibold text-[#1F1F1F] shadow-xs transition hover:bg-[#C9A227] disabled:opacity-60"
                    >
                        {enviado ? (
                            <Loader2 className="h-4 w-4 animate-spin" aria-hidden='true' />
                        ) : (
                            <Check className="h-4 w-4" aria-hidden='true' />
                        )}
                        Guardar lote
                    </button>
                </div>
            </form>

        </ModalDialog>
    )
}