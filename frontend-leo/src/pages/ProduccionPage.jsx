/**
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */

import { useCallback, useEffect, useMemo, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { AlertCircle, Filter, Pencil, Search } from 'lucide-react';
import Layout from '../components/Layout';
import StatusBadge from '../components/StatusBadge';
import EditarProduccionModal from '../components/EditarProduccionModal';
import { listarProducciones } from '../services/produccionApiService';
import { formatFechaCorta, formatNumero } from '../utils/formatters';

const ESTADOS = ['Todos', 'Listo', 'Vencido'];
const COLS = ['Orden', 'Lote', 'Producto', 'Cantidad', 'Fabricación', 'Vencimiento'];

export default function ProduccionPage() {
  const [searchParams] = useSearchParams();
  const [lotes, setLotes] = useState([]);
  const [cargando, setCargando] = useState(true);
  const queryParam = searchParams.get('q');
  const [busqueda, setBusqueda] = useState(() => queryParam || '');
  const [prevQueryParam, setPrevQueryParam] = useState(queryParam);
  const [filtroEstado, setFiltroEstado] = useState('Todos');
  const [produccionSeleccionada, setProduccionSeleccionada] = useState(null);
  const [error, setError] = useState('');

  if (queryParam !== prevQueryParam) {
    setPrevQueryParam(queryParam);
    if (queryParam !== null) {
      setBusqueda(queryParam);
    }
  }

  const recargar = useCallback(async () => {
    setCargando(true);
    setError('');
    try {
      setLotes(await listarProducciones());
    } catch (cause) {
      setError(cause.message || 'No se pudieron cargar las producciones.');
    } finally {
      setCargando(false);
    }
  }, []);

  useEffect(() => {
    let activo = true;
    (async () => {
      try {
        const lista = await listarProducciones();
        if (activo) setLotes(lista);
      } catch (cause) {
        if (activo) setError(cause.message || 'No se pudieron cargar las producciones.');
      } finally {
        if (activo) setCargando(false);
      }
    })();
    return () => {
      activo = false;
    };
  }, []);

  const lotesFiltrados = useMemo(() => {
    const q = busqueda.trim().toLowerCase();
    return lotes.filter((item) => {
      if (filtroEstado !== 'Todos' && item.estado !== filtroEstado) return false;
      if (!q) return true;
      return [item.orden, item.lote, item.nombre_producto, item.codigo_producto].some((value) =>
        String(value || '').toLowerCase().includes(q)
      );
    });
  }, [lotes, busqueda, filtroEstado]);

  return (
    <Layout>
      <header className="flex flex-col gap-4 border-b border-[#E5E0D5] pb-5 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-xs font-medium text-[#7C766A]">Control de lotes</p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-[#1F1F1F] sm:text-3xl">
            Producción
          </h1>
        </div>

        <p className="max-w-sm text-right text-xs leading-relaxed text-[#6E6A61]">
          Producciones guardadas en MySQL. El registro de nuevas producciones sigue disponible en la consola.
        </p>
      </header>

      <section className="mt-6 space-y-4">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
          <div className="relative flex-1">
            <Search
              className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-[#8A8478]"
              aria-hidden="true"
            />
            <input
              type="search"
              value={busqueda}
              onChange={(e) => setBusqueda(e.target.value)}
              placeholder="Buscar por lote o producto..."
              aria-label="Buscar por lote o producto"
              className="min-h-[44px] w-full rounded-xl border border-[#E5E0D5] bg-white py-2.5 pr-4 pl-10 text-sm focus:border-[#C9A227] focus:outline-none"
            />
          </div>

          <div className="relative sm:w-52">
            <Filter
              className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-[#6E6A61]"
              aria-hidden="true"
            />
            <select
              value={filtroEstado}
              onChange={(e) => setFiltroEstado(e.target.value)}
              aria-label="Filtrar por estado del lote"
              className="min-h-[44px] w-full rounded-xl border border-[#E5E0D5] bg-white py-2.5 pr-8 pl-9 text-sm font-medium focus:border-[#C9A227] focus:outline-none"
            >
              {ESTADOS.map((estado) => (
                <option key={estado} value={estado}>
                  Estado: {estado}
                </option>
              ))}
            </select>
          </div>
        </div>

        {error && (
          <div role="alert" className="flex gap-2 rounded-xl border border-[#F6D0D0] bg-[#FDECEC] p-3 text-sm text-[#B93838]">
            <AlertCircle className="h-4 w-4 shrink-0" aria-hidden="true" />
            <span>{error}</span>
          </div>
        )}

        <div className="overflow-hidden rounded-2xl border border-[#E5E0D5] bg-white">
          {cargando ? (
            <p className="p-8 text-center text-sm text-[#6E6A61]">Cargando lotes...</p>
          ) : lotesFiltrados.length === 0 ? (
            <div className="p-10 text-center">
              <p className="text-sm font-medium text-[#1F1F1F]">
                No hay lotes que coincidan con tu búsqueda.
              </p>
              <p className="mt-1 text-xs text-[#6E6A61]">
                Los registros aparecerán aquí cuando se carguen desde el backend.
              </p>
            </div>
          ) : (
            <>
              <div className="hidden overflow-x-auto md:block">
                <table className="w-full border-collapse text-left">
                  <thead>
                    <tr className="border-b border-[#E5E0D5] bg-[#FAF8F3]/70 text-[11px] font-semibold tracking-wider text-[#7C766A] uppercase">
                      {COLS.map((c, i) => (
                        <th key={c} className={i === 0 ? 'px-6 py-3.5' : 'px-4 py-3.5'}>
                          {c}
                        </th>
                      ))}
                      <th className="px-6 py-3.5 text-center">Estado</th>
                      <th className="px-5 py-3.5 text-right">Acciones</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#F0ECE2]">
                    {lotesFiltrados.map((item) => (
                      <tr key={item.id} className="transition hover:bg-[#FAF8F3]/60">
                        <td className="px-4 py-4 text-sm text-[#6E6A61]">{item.orden || '—'}</td>
                        <th scope="row" className="px-6 py-4 text-sm font-bold text-[#1F1F1F]">
                          {item.lote}
                        </th>
                        <td className="px-4 py-4 text-sm text-[#4F4B43]">{item.nombre_producto}</td>
                        <td className="px-4 py-4 text-sm text-[#4F4B43]">
                          {formatNumero(item.cantidad)} und.
                        </td>
                        <td className="px-4 py-4 text-sm text-[#4F4B43]">
                          {formatFechaCorta(item.fecha_fabricacion)}
                        </td>
                        <td className="px-4 py-4 text-sm text-[#4F4B43]">
                          {formatFechaCorta(item.fecha_vencimiento)}
                        </td>
                        <td className="px-6 py-4 text-center">
                          <StatusBadge status={item.estado} />
                        </td>
                        <td className="px-5 py-4 text-right">
                          <button
                            type="button"
                            onClick={() => setProduccionSeleccionada(item)}
                            aria-label={`Editar producción ${item.id}`}
                            title="Editar producción"
                            className="inline-flex min-h-[36px] items-center gap-1.5 rounded-lg border border-[#E5E0D5] px-2.5 text-xs font-medium text-[#4F4B43] hover:bg-[#FAF8F3]"
                          >
                            <Pencil className="h-3.5 w-3.5" aria-hidden="true" /> Editar
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div className="divide-y divide-[#E5E0D5] md:hidden">
                {lotesFiltrados.map((item) => (
                  <article key={item.id} className="p-4">
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <p className="text-[11px] font-medium text-[#7C766A]">{item.lote}</p>
                        <h2 className="mt-0.5 text-base font-semibold text-[#1F1F1F]">
                          {item.nombre_producto}
                        </h2>
                      </div>
                      <StatusBadge status={item.estado} />
                    </div>
                    <p className="mt-2 text-xs text-[#7C766A]">Orden: {item.orden || 'Sin número'}</p>
                    <div className="mt-3 flex flex-wrap items-center justify-between gap-2 text-xs text-[#6E6A61]">
                      <span>{formatNumero(item.cantidad)} unidades</span>
                      <span>
                        {formatFechaCorta(item.fecha_fabricacion)} →{' '}
                        {formatFechaCorta(item.fecha_vencimiento)}
                      </span>
                    </div>
                    <button
                      type="button"
                      onClick={() => setProduccionSeleccionada(item)}
                      className="mt-3 inline-flex min-h-[36px] items-center gap-1.5 rounded-lg border border-[#E5E0D5] px-2.5 text-xs font-medium text-[#4F4B43]"
                    >
                      <Pencil className="h-3.5 w-3.5" aria-hidden="true" /> Editar
                    </button>
                  </article>
                ))}
              </div>
            </>
          )}
        </div>
      </section>

      {produccionSeleccionada && (
        <EditarProduccionModal
          key={produccionSeleccionada.id}
          produccion={produccionSeleccionada}
          onClose={() => setProduccionSeleccionada(null)}
          onSuccess={recargar}
        />
      )}
    </Layout>
  );
}
