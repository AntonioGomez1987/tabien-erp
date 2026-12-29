{/*
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */}




import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { Box, ChevronLeft, Pencil, Trash2 } from 'lucide-react';
import Layout from '../components/Layout';
import StatusBadge from '../components/StatusBadge';
import ConfirmModal from '../components/ConfirmModal';
import { eliminarProducto, obtenerProducto } from '../services/productosService';
import { calcularInventarioPorProducto, listarInventarioLotes } from '../services/inventarioService';
import { formatCOP, formatCodigoProducto, formatFechaCorta, formatNumero } from '../utils/formatters';

export default function ProductoDetallePage() {
    const { id } = useParams();
    const navigate = useNavigate();

    const [data, setData] = useState({ producto: null, lotes: [], isDemo: false, loading: true, error: '' });
    const [elim, setElim] = useState({ open: false, loading: false, error: '' });

    const cargar = useCallback(async () => {
        setData((d) => ({ ...d, loading: true, error: '' }));
        try {
            const [resProd, lotes] = await Promise.all([obtenerProducto(id), listarInventarioLotes()]);
            setData({ producto: resProd.item, lotes, isDemo: resProd.isDemoMode, loading: false, error: '' });
        } catch (err) {
            setData((d) => ({ ...d, loading: false, error: err.message || 'No se pudo cargar producto' }));
        }
    }, [id]);

    useEffect(() => { cargar(); }, [cargar]);

    const { producto, lotes, isDemo, loading, error } = data;
    const codigoVisual = producto ? formatCodigoProducto(producto.codigo) : '';

    const inventario = useMemo(
        () => (producto ? calcularInventarioPorProducto(lotes, producto.codigo) : { unidadesDisponibles: 0 }),
        [producto, lotes]
    );

    const handleEliminar = async () => {
        setElim((s) => ({ ...s, loading: true, error: '' }));
        try {
            await eliminarProducto(id);
            navigate('/productos');
        } catch (err) {
            setElim((s) => ({ ...s, loading: false, error: err.message || 'No se pudo eliminar el producto' }))
        }
    };

    const metas = [
        ['Ultimo lote', inventario.ultimoLote ? `#${inventario.ultimoLote.replace(/^LOT-/i, '')}` : 'Sin lotes'],
        ['Proximo vencimiento', inventario.proximoVencimiento ? formatFechaCorta(inventario.proximoVencimiento) : 'Sin vencimiento'],
    ]

    return (
        <Layout isDemoMode={isDemo}>
            <header className='flex flex-wrap items-center justify-between gap-4 border-b border-[#E5E0D5] pb-5'>
                <div>
                    <p className='text-xs font-medium text-[#7C766A]'>
                        <Link
                            to={'/productos'}
                            className='hover:underline'
                        > Productos
                        </Link> / {codigoVisual || '...'}
                    </p>
                    <h1 className='mt-1 text-2xl font-bold tracking-tight text-[#1F1F1F] sm:text-3xl'>
                        {producto ? producto.nombre : 'Detalle de producto'}
                    </h1>
                </div>

                {producto && (
                    <div className='flex items-center gap-2.5'>
                        <button
                            type='button'
                            onClick={() => setElim({ open: true, loading: false, error: '' })}
                            className='inline-flex min-h-[40px] items-center gap-1.5 rounded-xl px-3.5 py-2 text-sm font-medium text-[#6E6A61] transition hover:bg-[#FDECEC] hover:text-[#B93838]'
                        >
                            <Trash2 className='h-4 w-4' aria-hidden='true' /> Eliminar
                        </button>
                        <Link
                            to={`/productos/editar/${producto.id}`}
                            className="inline-flex min-h-[40px] items-center gap-1.5 rounded-xl border border-[#E5E0D5] bg-white px-4 py-2 text-sm font-medium text-[#1F1F1F] hover:bg-[#FAF6EC]"
                        >
                            <Pencil className="h-4 w-4 text-[#6E6A61]" aria-hidden="true" /> Editar
                        </Link>
                    </div>
                )}
            </header>

            <Link to={'/productos'}
                className='mt-5 inline-flex items-center gap-1 text-xs font-medium text-[#6E6A61] hover:text-[#1F1F1F]'
            > <ChevronLeft className='h-3.5 w-3.5' aria-hidden='true' /> Volver a productos
            </Link>

            {loading ? (
                <p className="mt-6 rounded-2xl border border-[#E5E0D5] bg-white p-10 text-center text-sm text-[#6E6A61]">
                    Cargando detalle del producto...
                </p>
            ) : error || !producto ? (
                <div role="alert" className="mt-6 rounded-2xl border border-[#F6D0D0] bg-[#FDECEC] p-6 text-sm text-[#B93838]">
                    {error || 'No se encontró el producto solicitado.'}
                </div>
            ) : (
                <div className="mt-4 grid grid-cols-1 gap-5 lg:grid-cols-12">
                    <section className="rounded-2xl border border-[#E5E0D5] bg-white p-6 lg:col-span-7">
                        <div className="flex items-start justify-between gap-4">
                            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-[#F5ECD7] text-[#9A7008]">
                                <Box className="h-5 w-5" aria-hidden="true" />
                            </div>
                            <StatusBadge status={producto.disponible === false ? 'No disponible' : 'Disponible'} />
                        </div>

                        <div className="mt-6">
                            <p className="text-xs font-medium text-[#7C766A]">{codigoVisual}</p>
                            <h2 className="mt-1 text-2xl font-bold text-[#1F1F1F]">{producto.nombre}</h2>
                            <p className="mt-2 text-sm leading-relaxed text-[#6E6A61]">{producto.descripcion}</p>
                        </div>

                        <dl className="mt-8 grid grid-cols-2 gap-4 border-t border-[#F0ECE2] pt-5">
                            <div>
                                <dt className="text-xs text-[#7C766A]">Precio de venta</dt>
                                <dd className="mt-1 text-xl font-bold text-[#1F1F1F]">{formatCOP(producto.precio)}</dd>
                            </div>
                            <div>
                                <dt className="text-xs text-[#7C766A]">Días de vencimiento</dt>
                                <dd className="mt-1 text-xl font-bold text-[#1F1F1F]">
                                    {producto.dias_vencimiento} {producto.dias_vencimiento === 1 ? 'día' : 'días'}
                                </dd>
                            </div>
                        </dl>
                    </section>

                    <aside className="flex flex-col justify-between rounded-2xl bg-[#2B2418] p-6 text-white shadow-sm lg:col-span-5">
                        <div>
                            <p className="text-[11px] font-semibold tracking-wider text-[#D4AF37] uppercase">Inventario actual</p>
                            <p className="mt-3 text-5xl font-bold tracking-tight">{formatNumero(inventario.unidadesDisponibles)}</p>
                            <p className="mt-1.5 text-sm text-[#CFC7B4]">unidades disponibles</p>
                        </div>

                        <dl className="mt-8 space-y-3 border-t border-white/10 pt-5 text-sm">
                            {metas.map(([label, val]) => (
                                <div key={label} className="flex items-center justify-between gap-4">
                                    <dt className="text-[#CFC7B4]">{label}</dt>
                                    <dd className="font-semibold text-white">{val}</dd>
                                </div>
                            ))}
                        </dl>
                    </aside>
                </div>
            )}

            <ConfirmModal
                open={elim.open}
                onClose={() => setElim((s) => ({ ...s, open: false }))}
                onConfirm={handleEliminar}
                titulo="Eliminar producto"
                mensaje={`¿Deseas eliminar "${producto?.nombre}" (${codigoVisual})? Si el producto tiene movimientos de producción o inventario asociados en el backend, no podrá eliminarse.`}
                textoConfirmar="Sí, eliminar"
                cargando={elim.loading}
                error={elim.error}
            />
        </Layout>
    )
}
