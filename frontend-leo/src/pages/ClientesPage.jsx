/**
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */

import { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { Pencil, Plus, Search, SlidersHorizontal, X } from 'lucide-react';
import Layout from '../components/Layout';
import StatusBadge from '../components/StatusBadge';
import { listarClientes } from '../services/clientesService';

const POR_PAGINA = 5;
const BTN_BASE =
  'inline-flex items-center justify-center gap-2 rounded-xl border border-[#E5E0D5] px-4 py-2.5 text-sm font-medium transition';

export default function ClientesPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  const [state, setState] = useState({ items: [], isDemo: false, loading: true, error: '' });
  const queryParam = searchParams.get('q');
  const [busqueda, setBusqueda] = useState(() => queryParam || '');
  const [prevQueryParam, setPrevQueryParam] = useState(queryParam);
  const [filtrosAbiertos, setFiltrosAbiertos] = useState(false);
  const [filtros, setFiltros] = useState({ estado: 'Todos', ciudad: 'Todas', orden: 'recientes' });
  const [pagina, setPagina] = useState(1);

  if (queryParam !== prevQueryParam) {
    setPrevQueryParam(queryParam);
    if (queryParam !== null) {
      setBusqueda(queryParam);
      setPagina(1);
    }
  }

  useEffect(() => {
    let activo = true;
    (async () => {
      try {
        const { items, isDemoMode } = await listarClientes();
        if (activo) setState({ items, isDemo: isDemoMode, loading: false, error: '' });
      } catch (err) {
        if (activo) {
          setState((s) => ({
            ...s,
            loading: false,
            error: err.message || 'No se pudieron cargar los clientes.',
          }));
        }
      }
    })();
    return () => {
      activo = false;
    };
  }, []);

  const { ciudades, filtrados, totalPaginas, paginaSegura, paginados, activos } = useMemo(() => {
    const { items } = state;
    const ciudadesSet = new Set(items.map((c) => c.ciudad).filter(Boolean));
    const ciudadesList = [
      'Todas',
      ...Array.from(ciudadesSet).sort((a, b) => a.localeCompare(b, 'es')),
    ];

    const q = busqueda.trim().toLowerCase();
    const lista = items
      .filter((c) => {
        if (filtros.estado !== 'Todos' && c.estado !== filtros.estado) return false;
        if (filtros.ciudad !== 'Todas' && c.ciudad !== filtros.ciudad) return false;
        if (!q) return true;
        return [c.razon_social, c.nit, c.nombre_contacto, c.ciudad].some((v) =>
          v?.toLowerCase().includes(q)
        );
      })
      .sort((a, b) => {
        if (filtros.orden === 'nombre') {
          return (a.razon_social || '').localeCompare(b.razon_social || '', 'es');
        }
        if (filtros.orden === 'sedes') {
          return (b.sedes?.length || 0) - (a.sedes?.length || 0);
        }
        return Number(b.id) - Number(a.id);
      });

    const pages = Math.max(1, Math.ceil(lista.length / POR_PAGINA));
    const safePage = Math.min(pagina, pages);
    const start = (safePage - 1) * POR_PAGINA;

    return {
      ciudades: ciudadesList,
      filtrados: lista,
      totalPaginas: pages,
      paginaSegura: safePage,
      paginados: lista.slice(start, start + POR_PAGINA),
      activos: Number(filtros.estado !== 'Todos') + Number(filtros.ciudad !== 'Todas'),
    };
  }, [state, busqueda, filtros, pagina]);

  const limpiarFiltros = () => {
    setFiltros((f) => ({ ...f, estado: 'Todos', ciudad: 'Todas' }));
    setPagina(1);
  };

  return (
    <Layout isDemoMode={state.isDemo}>
      <header className="flex flex-col gap-4 border-b border-[#E5E0D5] pb-5 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-xs font-medium text-[#7C766A]">Gestión comercial</p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-[#1F1F1F] sm:text-3xl">
            Clientes
          </h1>
        </div>
        <Link
          to="/clientes/nuevo"
          className={`${BTN_BASE} min-h-[44px] border-transparent bg-[#D4AF37] font-semibold text-[#1F1F1F] hover:bg-[#C9A227]`}
        >
          <Plus className="h-4 w-4" aria-hidden="true" />
          Nuevo cliente
        </Link>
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
              onChange={(e) => {
                setBusqueda(e.target.value);
                setPagina(1);
              }}
              placeholder="Buscar por nombre, NIT o contacto..."
              aria-label="Buscar cliente por nombre, NIT o contacto"
              className="min-h-[44px] w-full rounded-xl border border-[#E5E0D5] bg-white py-2.5 pr-4 pl-10 text-sm focus:border-[#C9A227] focus:outline-none"
            />
          </div>

          <button
            type="button"
            aria-expanded={filtrosAbiertos}
            onClick={() => setFiltrosAbiertos((v) => !v)}
            className={`${BTN_BASE} min-h-[44px] ${
              filtrosAbiertos || activos > 0
                ? 'border-[#D4AF37] bg-[#FAF6EC]'
                : 'bg-white hover:bg-[#FAF6EC]'
            }`}
          >
            <SlidersHorizontal className="h-4 w-4 text-[#6E6A61]" aria-hidden="true" />
            Filtros
            {activos > 0 && (
              <span className="rounded-full bg-[#F2E6C2] px-1.5 text-xs font-semibold text-[#7D5B0A]">
                {activos}
              </span>
            )}
          </button>
        </div>

        {filtrosAbiertos && (
          <div className="flex flex-col gap-3 rounded-2xl border border-[#E5E0D5] bg-white p-4 sm:flex-row sm:items-end">
            <label className="flex-1 text-xs font-medium text-[#6E6A61]">
              Estado
              <select
                value={filtros.estado}
                onChange={(e) => {
                  setFiltros((f) => ({ ...f, estado: e.target.value }));
                  setPagina(1);
                }}
                className="mt-1 min-h-[40px] w-full rounded-xl border border-[#E5E0D5] bg-[#FAF8F3] px-3 text-sm text-[#1F1F1F]"
              >
                {['Todos', 'Activo', 'Inactivo'].map((op) => (
                  <option key={op} value={op}>
                    {op === 'Todos' ? 'Todos los estados' : op}
                  </option>
                ))}
              </select>
            </label>

            <label className="flex-1 text-xs font-medium text-[#6E6A61]">
              Ciudad
              <select
                value={filtros.ciudad}
                onChange={(e) => {
                  setFiltros((f) => ({ ...f, ciudad: e.target.value }));
                  setPagina(1);
                }}
                className="mt-1 min-h-[40px] w-full rounded-xl border border-[#E5E0D5] bg-[#FAF8F3] px-3 text-sm text-[#1F1F1F]"
              >
                {ciudades.map((c) => (
                  <option key={c} value={c}>
                    {c === 'Todas' ? 'Todas las ciudades' : c}
                  </option>
                ))}
              </select>
            </label>

            {activos > 0 && (
              <button
                type="button"
                onClick={limpiarFiltros}
                className={`${BTN_BASE} min-h-[40px] px-3 text-xs text-[#6E6A61]`}
              >
                <X className="h-3.5 w-3.5" aria-hidden="true" /> Limpiar
              </button>
            )}
          </div>
        )}

        <div className="flex flex-wrap items-center justify-between gap-3 text-xs text-[#6E6A61]">
          <p className="font-medium">
            {filtrados.length} {filtrados.length === 1 ? 'cliente' : 'clientes'}
          </p>
          <label className="flex items-center gap-2">
            Ordenar:
            <select
              value={filtros.orden}
              onChange={(e) => {
                setFiltros((f) => ({ ...f, orden: e.target.value }));
                setPagina(1);
              }}
              className="rounded-lg bg-transparent py-1 font-semibold text-[#1F1F1F] focus:outline-none"
            >
              <option value="recientes">Más recientes</option>
              <option value="nombre">Nombre (A-Z)</option>
              <option value="sedes">Mayor cantidad de sedes</option>
            </select>
          </label>
        </div>

        {state.error && (
          <div
            role="alert"
            className="rounded-2xl border border-[#F6D0D0] bg-[#FDECEC] px-4 py-3 text-sm text-[#B93838]"
          >
            {state.error}
          </div>
        )}

        <div className="erp-table-container overflow-hidden rounded-2xl border border-[#E5E0D5] bg-white">
          {state.loading ? (
            <p className="p-8 text-center text-sm text-[#6E6A61]">Cargando clientes...</p>
          ) : paginados.length === 0 ? (
            <div className="p-10 text-center">
              <p className="text-sm font-medium text-[#1F1F1F]">
                No se encontraron clientes con los criterios actuales.
              </p>
              <p className="mt-1 text-xs text-[#6E6A61]">
                Prueba limpiar los filtros o registra un nuevo cliente.
              </p>
            </div>
          ) : (
            <>
              <div className="hidden overflow-x-auto md:block">
                <table className="w-full border-collapse text-left">
                  <thead>
                    <tr className="border-b border-[#E5E0D5] bg-[#FAF8F3]/70 text-[11px] font-semibold tracking-wider text-[#7C766A] uppercase">
                      <th className="px-6 py-3.5">Cliente</th>
                      <th className="px-4 py-3.5">Contacto</th>
                      <th className="px-4 py-3.5">Ciudad</th>
                      <th className="px-4 py-3.5 text-center">Sedes</th>
                      <th className="px-4 py-3.5 text-center">Estado</th>
                      <th className="px-6 py-3.5 text-right">
                        <span className="visually-hidden">Acciones</span>
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#F0ECE2]">
                    {paginados.map((c) => {
                      const sedes = c.sedes?.length || 0;
                      return (
                        <tr key={c.id} className="transition hover:bg-[#FAF8F3]/70">
                          <th scope="row" className="px-6 py-4 font-normal">
                            <p className="text-sm font-semibold text-[#1F1F1F]">{c.razon_social}</p>
                            <p className="mt-0.5 text-xs text-[#7C766A]">NIT {c.nit}</p>
                          </th>
                          <td className="px-4 py-4 text-sm text-[#4F4B43]">
                            {c.nombre_contacto || '—'}
                          </td>
                          <td className="px-4 py-4 text-sm text-[#4F4B43]">
                            {c.ciudad || 'Medellín'}
                          </td>
                          <td className="px-4 py-4 text-center text-sm font-medium text-[#4F4B43]">
                            {sedes}
                          </td>
                          <td className="px-4 py-4 text-center">
                            <StatusBadge status={c.estado || 'Activo'} />
                          </td>
                          <td className="px-6 py-4 text-right">
                            <button
                              type="button"
                              onClick={() => navigate(`/clientes/editar/${c.id}`)}
                              aria-label={`Editar cliente ${c.razon_social}`}
                              className="inline-flex h-9 w-9 items-center justify-center rounded-lg text-[#7C766A] hover:bg-[#FAF6EC] hover:text-[#1F1F1F]"
                            >
                              <Pencil className="h-4 w-4" aria-hidden="true" />
                            </button>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>

              <div className="divide-y divide-[#EFECE3] md:hidden">
                {paginados.map((c) => {
                  const sedes = c.sedes?.length || 0;
                  return (
                    <article key={c.id} className="p-4">
                      <div className="flex items-start justify-between gap-3">
                        <div>
                          <h2 className="text-sm font-semibold text-[#1F1F1F]">{c.razon_social}</h2>
                          <p className="mt-0.5 text-xs text-[#7C766A]">NIT {c.nit}</p>
                        </div>
                        <StatusBadge status={c.estado || 'Activo'} />
                      </div>
                      <p className="mt-2.5 text-xs text-[#6E6A61]">
                        {c.ciudad || 'Medellín'} · {sedes} {sedes === 1 ? 'sede' : 'sedes'} ·{' '}
                        {c.nombre_contacto || 'Sin contacto'}
                      </p>
                      <Link
                        to={`/clientes/editar/${c.id}`}
                        className="mt-3 flex min-h-[38px] items-center justify-center gap-1.5 rounded-xl border-t border-[#F2EFE7] pt-3 text-xs font-medium text-[#4F4B43] hover:bg-[#FAF8F3]"
                      >
                        <Pencil className="h-3.5 w-3.5" aria-hidden="true" /> Editar cliente
                      </Link>
                    </article>
                  );
                })}
              </div>
            </>
          )}

          {!state.loading && filtrados.length > 0 && (
            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-[#E5E0D5] px-5 py-3.5 sm:px-6">
              <p className="text-xs text-[#6E6A61]">
                Mostrando {paginados.length} de {filtrados.length} clientes
              </p>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  disabled={paginaSegura <= 1}
                  onClick={() => setPagina((p) => Math.max(1, p - 1))}
                  className={`${BTN_BASE} min-h-[36px] bg-white px-3.5 py-1.5 text-xs disabled:opacity-45`}
                >
                  Anterior
                </button>
                <button
                  type="button"
                  disabled={paginaSegura >= totalPaginas}
                  onClick={() => setPagina((p) => Math.min(totalPaginas, p + 1))}
                  className={`${BTN_BASE} min-h-[36px] bg-white px-3.5 py-1.5 text-xs font-semibold disabled:opacity-45`}
                >
                  Siguiente
                </button>
              </div>
            </div>
          )}
        </div>
      </section>
    </Layout>
  );
}
